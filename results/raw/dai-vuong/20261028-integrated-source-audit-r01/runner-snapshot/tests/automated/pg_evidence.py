"""W2-W independent adapter for Viet's P/G JSON events at PR22 93c0865.

Evidence is checked against pinned source, syscall identities and state transitions.
This module never imports or executes the scenario under review.
"""
import ast
import csv
import hashlib
import io
import re
import shlex

from evidence import Archive, BASE, FIELDS, events, require, sha

PG_HEAD = '93c086542e4dbf161b3ce0374dabd395a41d7482'
PG_PINS = {
    'demos/private/scenario.py': '0700e2deb29ab03575b5cd1eda1dca18f8bdadc8b317664fc0cbd49e3183091a',
    'demos/private/run.sh': 'c75725e65e41b829fc4139694546803b9dbfeedb912fcaea2dfd207b5a82c6a1',
    'demos/group-share/run.sh': 'fc39f6611e82696a085f24567d1947526ec75c0df909fca7884a4ff07f7b33c8',
    'scripts/common/environment.py': '8dda666e83f5e7cc9a5fb4ad7f75d0265f71539007280b0c1ddf69e5c7ac7839',
}
ALICE, BOB, OUTSIDE = ('hdperm_alice', 'hdperm_bob', 'hdperm_outside')
SECRET = 'Du lieu bi mat cua Alice\n'
REPORT = 'Bao cao cua nhom\n'
UPDATE = 'Bob da cap nhat\n'
NEW, COMPARE = 'Tep moi cua Bob\n', 'Tep doi chieu\n'
OPS = {
    'P01': [(ALICE, 'secret-read', 0), (ALICE, 'secret-write', 0)],
    'P02': [(BOB, 'private-enter', 0), (ALICE, 'secret-read', 0),
            (BOB, 'secret-read', 13), (BOB, 'secret-denied-write', 13)],
    'P03': [(BOB, 'secret-read', 0)],
    'P04': [(BOB, 'secret-read', 0), (BOB, 'secret-denied-write', 13)],
    'G01': [(BOB, 'report-read', 0), (BOB, 'report-write', 0)],
    'G02': [(BOB, 'report-read', 0), (OUTSIDE, 'project-list', 13),
            (OUTSIDE, 'project-enter', 13), (OUTSIDE, 'report-read', 13)],
    'G03': [(BOB, 'create-0002', 0), (BOB, 'create-0022', 0)],
}
CASES = {'private': tuple(OPS)[:4], 'group-share': tuple(OPS)[4:]}


def validate_pg_source(read, provenance):
    seen = {}
    for row in provenance:
        path = row['path']
        require(path in PG_PINS, 'unexpected P/G source path')
        require(path not in seen, 'duplicate P/G provenance')
        data = read(path)
        blob = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        require(blob == row['git_blob'] and sha(data) == row['sha256'], 'P/G source blob mismatch')
        seen[path] = sha(data)
    require(all(seen.get(p) == digest for p, digest in PG_PINS.items()),
            'P/G source changed or missing: delta review required')
    return provenance


def actor_code(source):
    # Parse a literal only; never import or exec untrusted evidence code.
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'ACTOR_CODE'
                                               for t in node.targets):
            code = ast.literal_eval(node.value)
            require(isinstance(code, str), 'actor code must be a literal string')
            return code
    raise ValueError('missing pinned actor code')


def validate_pg_run(archive, folder, anchor=None):
    metadata = archive.json(folder + '/metadata.txt')
    scenario = metadata['scenario']
    require(scenario in CASES and metadata['kind'] == 'W2-V automated VM execution', 'wrong P/G metadata kind')
    cases = CASES[scenario]
    require(metadata['coordinator_uid'] > 0, 'root P/G coordinator')
    require(metadata['coordinator']['exit_code'] == 0 and re.search(
        rf"\buid={metadata['coordinator_uid']}\(", metadata['coordinator']['stdout']), 'coordinator identity mismatch')
    for key in ('git_sha', 'git_status', 'os', 'kernel', 'virtualization', 'filesystem'):
        require(metadata[key]['exit_code'] == 0, 'missing P/G metadata: ' + key)
    require(re.fullmatch(r'[0-9a-f]{40}\n?', metadata['git_sha']['stdout']), 'missing source SHA')
    require('Ubuntu' in metadata['os']['stdout'] and '24.04' in metadata['os']['stdout'], 'wrong VM OS')
    require(metadata['virtualization']['stdout'].strip() in ('oracle', 'kvm', 'vmware', 'qemu', 'microsoft'),
            'missing supported VM metadata')
    require(any(fs in metadata['filesystem']['stdout'].split() for fs in ('ext4', 'xfs', 'btrfs')),
            'unsupported P/G evidence filesystem')
    normalized = {}
    for path, digest in metadata['source_sha256'].items():
        # This alias is emitted by the group-share wrapper in the handed-off CLI.
        path = path.replace('demos/group-share/../private/', 'demos/private/')
        require(path not in normalized, 'duplicate normalized source hash')
        normalized[path] = digest
    require(normalized == PG_PINS, 'executed P/G code hash mismatch')
    for path, digest in PG_PINS.items():
        require(sha(archive.read(folder + '/execution-source/' + path)) == digest,
                'P/G execution-source mismatch: ' + path)
    code = actor_code(archive.read(folder + '/execution-source/demos/private/scenario.py'))
    transcript = archive.read(folder + '/terminal.log').decode()
    require(transcript.splitlines()[-1:] == ['worker_exit=0'] and transcript.count('worker_exit=') == 1,
            'P/G worker did not finish successfully')
    log = events(transcript.encode())
    state_events = events(archive.read(folder + '/states.txt'))
    require([e for e in log if e.get('kind') == 'state'] == state_events, 'P/G states/transcript differ')
    states = {e['label']: e for e in state_events}
    require(len(states) == len(state_events), 'duplicate P/G state label')
    expected_labels = ['prepared']
    signature = [('state', 'prepared')]
    for case in cases:
        expected_labels.append(case + '-before')
        signature.append(('state', case + '-before'))
        if case == 'P03':
            expected_labels.append('P03-mode-0640')
            signature.append(('state', 'P03-mode-0640'))
        for i, (who, op, _) in enumerate(OPS[case]):
            signature.append(('command', who, op))
            if case == 'G03' and i == 0:
                expected_labels.append('G03-umask0002')
                signature.append(('state', 'G03-umask0002'))
        expected_labels.append(case + '-after')
        signature.extend([('state', case + '-after'), ('result', case)])
    require(list(states) == expected_labels, 'missing or reordered P/G snapshots')
    actual_signature, identities, grouped = [], {}, {case: [] for case in cases}
    active = iter(cases)
    current = next(active)
    results = {}
    for e in log:
        kind = e['kind']
        if kind == 'state':
            actual_signature.append(('state', e['label']))
        elif kind == 'command':
            who = e['actor']
            argv = shlex.split(e['argv'])
            require(argv[:7] == ['sudo', '-n', '-u', who, '--', 'python3', '-c']
                    and len(argv) == 10 and argv[7] == code and argv[8] == BASE, 'wrong P/G actor command')
            import json
            r = json.loads(e['stdout'])
            require(e['stderr'] == '' and r['op'] == argv[9], 'P/G actor stdout/operation mismatch')
            require(r['uid'] > 0 and r['gid'] > 0 and r['gid'] in r['groups']
                    and all(g > 0 for g in r['groups']) and len(r['groups']) == len(set(r['groups'])),
                    'unsafe P/G actor identity/groups')
            identity = (r['uid'], r['gid'], tuple(sorted(r['groups'])))
            require(who not in identities or identities[who] == identity, 'P/G actor identity changed')
            identities[who] = identity
            require(e['exit_code'] == (0 if r['errno'] == 0 else 1), 'P/G errno/exit mismatch')
            grouped[current].append((who, r, e['exit_code']))
            actual_signature.append(('command', who, r['op']))
        elif kind == 'result':
            require(e['case_id'] == current, 'unexpected P/G result')
            results[current] = e
            actual_signature.append(('result', current))
            current = next(active, None)
        else:
            raise ValueError('unexpected P/G event: ' + kind)
    require(actual_signature == signature, 'wrong P/G event order')
    reader = csv.DictReader(io.StringIO(archive.read(folder + '/result.csv').decode()))
    require(reader.fieldnames == FIELDS, 'wrong P/G CSV header')
    rows = list(reader)
    require([r['case_id'] for r in rows] == list(cases), 'wrong P/G CSV cases')
    checked = {}
    for row in rows:
        case = row['case_id']
        records = grouped[case]
        require([(who, r['op'], r['errno']) for who, r, _ in records] == OPS[case],
                case + ': wrong P/G syscall sequence')
        codes = ';'.join(f"{who}/{r['op']}={rc}/errno:{r['errno']}" for who, r, rc in records)
        result = results[case]
        require(row['status'] == result['status'] == 'PASS' and row['exit_code'] == result['exit_code'] == codes
                and row['actual'] == result['actual'] and row['actual'] and row['actor'] == 'see terminal.log'
                and row['evidence_path'] == 'terminal.log', 'P/G CSV/result mismatch')
        checked[case] = codes
    require(len({v[0] for v in identities.values()}) == len(identities), 'duplicate P/G actor UID')
    directory, mode = ('private', '0o755') if scenario == 'private' else ('project', '0o2770')
    names = {'secret.txt'} if scenario == 'private' else {'report.txt', 'bob-new.txt', 'bob-umask0022.txt'}
    for s in states.values():
        require(s['directory'] == directory and s['directory_mode'] == mode and set(s['files']) == names,
                'P/G directory state mismatch')
        for f in s['files'].values():
            if f is not None:
                require(f['uid'] > 0 and f['gid'] > 0 and f['inode'] > 0 and f['device'] > 0
                        and f['nlink'] == 1 and sha(f['content'].encode()) == f['sha256'], 'invalid P/G file snapshot')

    def file(label, name):
        return states[label]['files'][name]

    def content_transition(before, after, content, **changes):
        expected = dict(before, content=content, sha256=sha(content.encode()), **changes)
        require(after == expected, 'P/G content/metadata transition mismatch')

    def records(case):
        return [r for _, r, _ in grouped[case]]

    bob_uid, bob_gid, bob_groups = identities[BOB]
    if anchor is not None:
        for who, (uid, gid, groups) in identities.items():
            expected = anchor['accounts'][who]
            require((uid, gid, list(groups)) == (expected['uid'], expected['gid'], sorted(expected['groups'])),
                    'P/G named actor anchor mismatch')
        require(all(anchor['directories'][p]['uid'] == 0 for p in ('base', 'private', 'project', 'shared')),
                'P/G directory owner anchor mismatch')
        require(anchor['directories']['base']['gid'] == anchor['directories']['private']['gid'] == 0
                and anchor['directories']['base']['mode'] == anchor['directories']['private']['mode'] == '0o755'
                and anchor['directories']['project']['gid'] == anchor['team']
                and anchor['directories']['project']['mode'] == '0o2770'
                and anchor['directories']['shared']['gid'] == anchor['team']
                and anchor['directories']['shared']['mode'] in ('0o770', '0o1770'), 'P/G directory anchor mismatch')
    if scenario == 'private':
        baseline = file('P01-before', 'secret.txt')
        alice_uid, alice_gid, alice_groups = identities[ALICE]
        require(baseline['uid'] == alice_uid and baseline['gid'] == alice_gid
                and baseline['mode'] == '0o600' and baseline['content'] == '', 'P01 wrong baseline')
        require(states['prepared']['files'] == states['P01-before']['files'], 'P01 preparation mismatch')
        written = file('P01-after', 'secret.txt')
        content_transition(baseline, written, SECRET)
        require(records('P01')[0]['content'] == '' and records('P01')[1]['written'] == len(SECRET.encode()),
                'P01 read/write mismatch')
        for label in ('P02-before', 'P02-after', 'P03-before'):
            require(file(label, 'secret.txt') == written, 'P02 fixture changed')
        require(records('P02')[0]['cwd'] == BASE + '/private' and records('P02')[1]['content'] == SECRET,
                'P02 traversal/control mismatch')
        shared = file('P03-mode-0640', 'secret.txt')
        team = shared['gid']
        if anchor is not None:
            require(team == anchor['team'], 'P/G named team anchor mismatch')
        require(team not in (alice_gid, bob_gid) and team in alice_groups and team in bob_groups,
                'P03 wrong team membership')
        content_transition(written, shared, SECRET, mode='0o640', gid=team)
        for label in ('P03-after', 'P04-before', 'P04-after'):
            require(file(label, 'secret.txt') == shared, 'P03/P04 fixture changed')
        require(records('P03')[0]['content'] == records('P04')[0]['content'] == SECRET,
                'P03/P04 read content mismatch')
    else:
        baseline = file('G01-before', 'report.txt')
        team = baseline['gid']
        if anchor is not None:
            require(team == anchor['team'] and baseline['uid'] == anchor['accounts'][ALICE]['uid'],
                    'P/G Alice/team anchor mismatch')
        require(baseline['uid'] != bob_uid and team != bob_gid and team in bob_groups
                and baseline['mode'] == '0o660' and baseline['content'] == REPORT, 'G01 wrong baseline/team')
        require(states['prepared']['files'] == states['G01-before']['files'], 'G01 preparation mismatch')
        written = file('G01-after', 'report.txt')
        content_transition(baseline, written, REPORT + UPDATE)
        require(records('G01')[0]['content'] == REPORT
                and records('G01')[1]['written'] == len(UPDATE.encode()), 'G01 read/write mismatch')
        outside_uid, outside_gid, outside_groups = identities[OUTSIDE]
        require(team not in outside_groups and outside_gid != team and outside_uid != baseline['uid'],
                'G02 Outside identity/team mismatch')
        require(records('G02')[0]['content'] == REPORT + UPDATE, 'G02 control content mismatch')
        for label in expected_labels:
            if label not in ('prepared', 'G01-before'):
                require(file(label, 'report.txt') == written, 'G02/G03 report changed')
            if label not in ('G03-umask0002', 'G03-after'):
                require(file(label, 'bob-new.txt') is None and file(label, 'bob-umask0022.txt') is None,
                        'G03 create target already exists')
        new = file('G03-umask0002', 'bob-new.txt')
        require(file('G03-umask0002', 'bob-umask0022.txt') is None
                and file('G03-after', 'bob-new.txt') == new, 'G03 intermediate state mismatch')
        compare = file('G03-after', 'bob-umask0022.txt')
        for f, data, expected_mode, record, mask in (
            (new, NEW, '0o664', records('G03')[0], '0o2'),
            (compare, COMPARE, '0o644', records('G03')[1], '0o22')):
            require(f['uid'] == bob_uid and f['gid'] == team and f['mode'] == expected_mode
                    and f['content'] == data and f['device'] == baseline['device']
                    and record['written'] == len(data.encode()) and record['umask'] == mask,
                    'G03 owner/group/mode/umask mismatch')
        require(len({baseline['inode'], new['inode'], compare['inode']}) == 3, 'G03 inode collision')
    return checked


def verify_pg_archive(path):
    archive = Archive(path)
    provenance = archive.json('evidence/SOURCE-PROVENANCE.json')
    validate_pg_source(lambda p: archive.read('source/' + p), provenance)
    folders = sorted({n.removesuffix('/result.csv') for n in archive.files
                      if n.startswith('source/results/raw/van-viet/') and n.endswith('/result.csv')})
    require(folders, 'no automated P/G evidence')
    execution = archive.json('evidence/PG-EXECUTION.json') if 'evidence/PG-EXECUTION.json' in archive.files else None
    if execution is not None:
        require(isinstance(execution['before'], dict) and isinstance(execution['after'], dict),
                'missing P/G named anchors')
        require('error' not in execution and [r['scenario'] for r in execution['commands']] == ['private', 'group-share']
                and all(r['exit_code'] == 0 for r in execution['commands']), 'P/G CLI execution incomplete')
        require(execution['before'] == execution['after'], 'P/G anchors/shared fixture changed')
    runs = {}
    for folder in folders:
        covered = archive.check_manifest(folder + '/SHA256SUMS')
        require(covered == {n for n in archive.files if n.startswith(folder + '/')
                            and n != folder + '/SHA256SUMS'}, 'incomplete P/G run manifest')
        runs[folder] = validate_pg_run(archive, folder, execution['before'] if execution else None)
    return archive, provenance, runs
