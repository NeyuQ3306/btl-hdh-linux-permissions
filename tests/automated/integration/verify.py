"""Independent verification of the integrated launcher capture; no execution."""
import csv
import io
import json
import shlex
import hashlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evidence import Archive, BASE, events, require, sha, validate_d_run
from pg_evidence import validate_pg_run

MAIN = '9bf372426aa0d9455bad01308d2e48f2c3cdbca6'
TREE = 'fd96a32b471fd51f1da2b9fb09c974f059c8b22f'
PLAN = [('private', ['private']), ('group-share', ['group-share']),
        ('all-r01', ['private', 'group-share', 'shared-dir']),
        ('reset-1', []), ('reset-2', []),
        ('all-r02', ['private', 'group-share', 'shared-dir']), ('verify-final', [])]
CASES = {'private': ('P01', 'P02', 'P03', 'P04'),
         'group-share': ('G01', 'G02', 'G03'), 'shared-dir': ('D01', 'D02', 'D03', 'D04')}


def manifest_tree(rows, prefix=''):
    entries = {}
    for row in rows:
        if not row['path'].startswith(prefix):
            continue
        name = row['path'][len(prefix):]
        if '/' in name:
            entries[name.split('/')[0]] = ('40000', None)
        else:
            entries[name] = (row['git_mode'], row['git_blob'])
    body = b''
    for name, (mode, blob) in sorted(entries.items(), key=lambda x: (x[0] +
                                   ('/' if x[1][0] == '40000' else '')).encode()):
        blob = blob or manifest_tree(rows, prefix + name + '/')
        body += mode.encode() + b' ' + name.encode() + b'\0' + bytes.fromhex(blob)
    return hashlib.sha1(b'tree ' + str(len(body)).encode() + b'\0' + body).hexdigest()


def stable(snapshot):
    a = snapshot['anchor']
    return dict(accounts=a['accounts'], team=a['team'], manifest=a['manifest'],
                account_hashes=snapshot['account_hashes'], sentinel=snapshot['sentinel'],
                directories={n: {k: v for k, v in row.items() if k != 'mode'}
                             for n, row in a['directories'].items()})


def reset_baseline(snapshot):
    inv = snapshot['sandbox']
    required = {BASE, BASE + '/.hdperm-manifest'} | {BASE + '/' + n for n in ('private', 'project', 'shared')}
    require(required <= set(inv) <= required | {BASE + '/shared/traversal'}, 'wrong reset inventory')
    require(not any(row['kind'] == 'file' and p != BASE + '/.hdperm-manifest'
                    for p, row in inv.items()), 'reset left fixture files')
    expected = {'private': '0o755', 'project': '0o2770', 'shared': '0o770'}
    for name, mode in expected.items():
        require(inv[BASE + '/' + name]['mode'] == mode, 'wrong reset directory mode')
    traversal = inv.get(BASE + '/shared/traversal')
    require(traversal is None or traversal['mode'] == '0o770', 'wrong traversal reset mode')


def actor_checks(archive, folder, anchor, coordinator_uid):
    metadata = archive.json(folder + '/metadata.txt')
    require(metadata['coordinator_uid'] == coordinator_uid > 0, 'wrong child coordinator')
    require(metadata['git_sha']['exit_code'] == 0 and
            metadata['git_sha']['stdout'].strip() == MAIN, 'child source SHA mismatch')
    require(metadata['git_status']['exit_code'] == 0, 'missing child dirty-state')
    if 'coordinator' in metadata:
        require(metadata['coordinator']['exit_code'] == 0 and
                metadata['coordinator']['stdout'].startswith('uid=' + str(coordinator_uid) + '('),
                'child coordinator id output mismatch')
    for e in events(archive.read(folder + '/terminal.log')):
        if e.get('kind') != 'command':
            continue
        argv = shlex.split(e['argv'])
        who = argv[3]
        identity = anchor['accounts'][who]
        record = json.loads(e['stdout'])
        require((record['uid'], record['gid'], sorted(record['groups'])) ==
                (identity['uid'], identity['gid'], sorted(identity['groups'])),
                'named actor identity mismatch')


def verify(path):
    archive = Archive(path)
    execution = archive.json('evidence/integration.json')
    require(execution['main_sha'] == MAIN and execution['snapshot_confirmed'] is True,
            'wrong source or missing VM snapshot acknowledgement')
    require(execution['completed'] is True and 'error' not in execution, 'incomplete integration execution')
    for key in ('coordinator', 'os', 'kernel', 'vm', 'filesystem', 'verify-initial'):
        require(execution[key]['exit_code'] == 0, 'failed preflight: ' + key)
    require('Ubuntu' in execution['os']['stdout'] and '24.04' in execution['os']['stdout'], 'wrong Ubuntu version')
    require(execution['coordinator']['stdout'].startswith('uid=' + str(execution['uid']) + '('), 'wrong top-level coordinator')
    require(execution['vm']['stdout'].strip() in ('oracle', 'kvm', 'vmware', 'qemu', 'microsoft'), 'unsupported VM')
    require(any(fs in execution['filesystem']['stdout'].split() for fs in ('ext4', 'xfs', 'btrfs')), 'unsupported filesystem')
    manifest = archive.json('evidence/source-manifest.json')
    require(len(manifest) == 376 and len({r['path'] for r in manifest}) == 376, 'wrong source inventory')
    require(manifest_tree(manifest) == TREE, 'source manifest root tree mismatch')
    for row in manifest:
        if row['path'].startswith(('scripts/', 'demos/')):
            data = archive.read('source/' + row['path'])
            blob = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
            require(sha(data) == row['sha256'] and blob == row['git_blob'], 'integrated source bytes changed')
    require(len(execution['source_checks']) == len(PLAN) + 2, 'missing source checks')
    for check in execution['source_checks']:
        require(check['ok'] and check['head']['exit_code'] == check['tree']['exit_code'] == 0 and
                check['head']['stdout'].strip() == MAIN and check['tree']['stdout'].strip() == TREE,
                'source check failed')
        require(check['status']['exit_code'] == 0 and all(
            line.startswith('?? results/raw/van-viet/') or line.startswith('?? results/raw/the-phong/')
            for line in check['status']['stdout'].splitlines()), 'unexpected source dirty-state')
    require(execution['source_checks'][0]['status']['stdout'] == '', 'initial source checkout not clean')
    snapshots = execution['snapshots']
    before = snapshots['initial']
    for label, snapshot in snapshots.items():
        require(stable(snapshot) == stable(before), 'accounts/directories/history anchor changed: ' + label)
    require(execution['history_before'] == execution['history_after'], 'historical logs changed')
    require([s['label'] for s in execution['steps']] == [p[0] for p in PLAN], 'incomplete step sequence')
    require(set(snapshots) == {'initial'} | {label + suffix for label, _ in PLAN
                                            for suffix in ('-before', '-after')}, 'missing snapshots')
    reports = {}
    seen_children = set()
    for step, (label, expected) in zip(execution['steps'], PLAN):
        require(step['exit_code'] == 0, 'launcher/reset command failed')
        if label.startswith('reset-'):
            require(step['argv'] == ['sudo', '-n', '--', 'bash', step['cwd'] + '/scripts/reset.sh'], 'wrong reset command')
        elif label == 'verify-final':
            require(step['argv'] == ['sudo', '-n', '--', 'bash', step['cwd'] + '/scripts/verify.sh'], 'wrong verify command')
        else:
            require(step['argv'] == ['bash', step['cwd'] + '/scripts/run_demo.sh', label.split('-r')[0]], 'wrong launcher command')
        require([r['scenario'] for r in step['children']] == expected, 'wrong new child evidence inventory')
        found = {}
        for child in step['children']:
            folder = 'source/' + child['path']
            require(folder not in seen_children, 'child evidence reused between fresh launcher steps')
            seen_children.add(folder)
            covered = archive.check_manifest(folder + '/SHA256SUMS')
            require(covered == {n for n in archive.files if n.startswith(folder + '/') and
                               n != folder + '/SHA256SUMS'}, 'incomplete child checksum manifest')
            actor_checks(archive, folder, snapshots[label + '-before']['anchor'], execution['uid'])
            checked = (validate_d_run(archive, folder) if child['scenario'] == 'shared-dir'
                       else validate_pg_run(archive, folder, snapshots[label + '-before']['anchor']))
            require(set(checked) == set(CASES[child['scenario']]), 'missing case results')
            for case, codes in checked.items():
                found[case] = dict(status='PASS', exit_code=codes, evidence_path=folder + '/terminal.log')
        reports[label] = found
    reset_baseline(snapshots['reset-1-after'])
    reset_baseline(snapshots['reset-2-after'])
    require(snapshots['reset-1-after'] == snapshots['reset-2-after'], 'reset not idempotent')
    require(len(reports['all-r01']) == len(reports['all-r02']) == 11, 'all needs eleven fresh cases twice')
    return reports


if __name__ == '__main__':
    import sys
    print(json.dumps(verify(Path(sys.argv[1])), indent=2))
