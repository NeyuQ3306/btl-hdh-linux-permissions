"""Read-only evidence verification; archive members are never extracted."""
import csv
import hashlib
import io
import json
from pathlib import PurePosixPath
import shlex
import tarfile

FIELDS = 'case_id,actor,action,expected,actual,exit_code,status,evidence_path'.split(',')
BASE = '/srv/hdh-permissions-demo'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Archive:
    """Bounded regular-file inventory, with strict paths and checked manifests."""
    def __init__(self, path):
        self.files = {}
        size = 0
        with tarfile.open(path, 'r:gz') as archive:
            for member in archive:
                name = member.name.removeprefix('./')
                p = PurePosixPath(name)
                require(not p.is_absolute() and '..' not in p.parts, 'unsafe archive path')
                if member.isdir():
                    continue
                require(member.isfile(), 'archive contains a link or special file')
                size += member.size
                require(member.size <= 16 * 1024 * 1024 and size <= 128 * 1024 * 1024,
                        'archive size limit exceeded')
                require(name not in self.files, 'duplicate archive member')
                self.files[name] = archive.extractfile(member).read()
        require('SHA256SUMS' in self.files, 'missing outer SHA256SUMS')
        covered = self.check_manifest('SHA256SUMS')
        require(covered == set(self.files) - {'SHA256SUMS'}, 'outer manifest must cover every file')
        for name in self.files:
            if name != 'SHA256SUMS' and name.endswith('SHA256SUMS'):
                self.check_manifest(name)

    def read(self, name):
        require(name in self.files, 'missing evidence: ' + name)
        return self.files[name]

    def json(self, name):
        return json.loads(self.read(name))

    def check_manifest(self, name):
        covered = set()
        for line in self.read(name).decode().splitlines():
            digest, relative = line.split('  ', 1)
            p = PurePosixPath(relative)
            require(not p.is_absolute() and '..' not in p.parts, 'unsafe checksum path')
            candidates = [str(PurePosixPath(name).parent / p), str(PurePosixPath('source') / p)]
            # Evidence/source-SHA256SUMS is explicitly relative to the source root.
            target = next((n for n in candidates if n in self.files), None)
            require(target is not None, 'checksum target missing: ' + relative)
            require(target not in covered, 'duplicate checksum entry')
            require(sha(self.read(target)) == digest, 'checksum mismatch: ' + target)
            covered.add(target)
        return covered


def validate_source(archive):
    """Pin the source already reviewed; a changed source needs a delta review."""
    pins = {'demos/shared-dir/scenario.py': '6020b91807bf0d329fc6dc05900c45ed764d5070',
            'demos/shared-dir/run.sh': '152920390a794b85f521cc1048897ebd54057a82'}
    provenance = archive.json('evidence/SOURCE-PROVENANCE.json')
    seen = {}
    for row in provenance:
        data = archive.read('source/' + row['path'])
        blob = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        require(blob == row['git_blob'] and sha(data) == row['sha256'], 'source blob mismatch')
        require(row['path'] not in seen, 'duplicate provenance entry')
        seen[row['path']] = blob
    require(all(seen.get(p) == blob for p, blob in pins.items()),
            'shared-dir source changed or missing: delta review required')
    return provenance


def events(data):
    return [json.loads(line) for line in data.decode().splitlines() if line.startswith('{')]


def file_ok(file):
    require(isinstance(file, dict), 'file snapshot missing')
    require(file['uid'] > 0 and file['gid'] > 0, 'root-owned actor fixture')
    require(file['sha256'] == sha(file['data'].encode()), 'snapshot content/hash mismatch')


def validate_d_run(archive, folder):
    """Derive each case from syscall records and states, not a PASS string."""
    log = events(archive.read(folder + '/terminal.log'))
    states = {e['label']: e for e in events(archive.read(folder + '/states.txt'))}
    logstates = [e for e in log if e.get('kind') == 'state']
    require(logstates == events(archive.read(folder + '/states.txt')), 'states/transcript differ')
    csvrows = list(csv.DictReader(io.StringIO(archive.read(folder + '/result.csv').decode())))
    require(len(csvrows) == 4 and {r['case_id'] for r in csvrows} == {'D01','D02','D03','D04'},
            'expected exactly four D CSV rows')
    metadata = archive.json(folder + '/metadata.txt')
    for file in ('scenario.py', 'run.sh'):
        require(metadata['source_sha256'][file] == sha(archive.read('source/demos/shared-dir/' + file)),
                'executed code hash mismatch')
    require(metadata['kind'] == 'shared-dir-automated-execution', 'not automated W2 evidence')
    require(metadata['coordinator_uid'] > 0, 'root coordinator')
    require(metadata.get('fs.protected_regular') == '2', 'missing actual protected_regular=2 evidence')
    require(metadata['virtualization']['exit_code'] == 0, 'missing VM metadata')
    require('ext4' in metadata['filesystem']['stdout'] or 'xfs' in metadata['filesystem']['stdout']
            or 'btrfs' in metadata['filesystem']['stdout'], 'unsupported evidence filesystem')
    groups = {}
    commands = []
    for e in log:
        if e.get('kind') == 'command':
            argv = shlex.split(e['argv'])
            require(argv[:6] == ['sudo','-n','-u','hdperm_bob','--','python3'], 'wrong actor command')
            require(argv[-3] == BASE, 'wrong sandbox')
            record = json.loads(e['stdout'])
            require(record['uid'] == int(argv[-1]) > 0, 'actor UID mismatch')
            require(record['gid'] > 0 and record['gid'] in record['groups']
                    and all(g > 0 for g in record['groups']), 'unsafe actor groups')
            require(record['op'] == argv[-2], 'operation/record mismatch')
            require(e['exit_code'] == (0 if record['errno'] == 0 else 1), 'errno/exit mismatch')
            commands.append((record, e['exit_code']))
        elif e.get('kind') == 'result':
            require(e['case_id'] not in groups, 'duplicate case result')
            groups[e['case_id']] = (commands, e)
            commands = []
    require(not commands, 'commands without case result')
    expected = {'D01': [('read',13),('read',0)], 'D02': [('unlink',0)],
                'D03': [('unlink',1),('rename',1),('write',13),('write',0),('unlink-again',1)],
                'D04': [('create-own',0),('rename-own',0),('delete-own',0)]}
    results = {}
    for case, operations in expected.items():
        require(case in groups, 'case did not execute: ' + case)
        ops, result = groups[case]
        require([(r['op'], r['errno']) for r, _ in ops] == operations, case + ': wrong syscall sequence')
        codes = ';'.join(f"{r['op']}={rc}/errno:{r['errno']}" for r, rc in ops)
        row = next(r for r in csvrows if r['case_id'] == case)
        require(row['actor'] == 'hdperm_bob' and row['status'] == result['status'] == 'PASS'
                and row['exit_code'] == result['exit_code'] == codes
                and row['evidence_path'] == 'terminal.log' and row['actual'], case + ': inconsistent CSV/result')
        results[case] = codes
    identities = {(r['uid'], r['gid'], tuple(sorted(r['groups']))) for ops, _ in groups.values() for r, _ in ops}
    require(len(identities) == 1, 'identity/groups changed between commands')
    uid, gid, membergroups = next(iter(identities))
    # Owner names were checked by the pinned production preflight against pwd/grp.
    alice = states['D03-before']['files']['alice.txt']
    file_ok(alice)
    require(alice['uid'] != uid and alice['mode'] == 0o644, 'Alice fixture identity/mode mismatch')
    require(states['D01-without-x']['traversal_mode'] == '0o760', 'D01 lacks traversal denial state')
    require(states['D01-after']['traversal_mode'] == '0o770', 'D01 lacks restored traversal')
    readme = states['D01-before']['readme']
    file_ok(readme)
    require(readme['uid'] == alice['uid'] and readme['mode'] == 0o644
            and all(states[label]['shared_mode'] == '0o770' for label in ('D01-before','D01-without-x','D01-after'))
            and states['D01-without-x']['readme'] == readme
            and states['D01-after']['readme'] == readme, 'D01 changed file rather than directory')
    require(groups['D01'][0][1][0]['content'] == readme['data'], 'D01 read content mismatch')
    require(states['D02-before']['shared_mode'] == '0o770', 'D02 sticky unexpectedly enabled')
    require(states['D02-before']['files']['alice.txt']['uid'] == alice['uid']
            and states['D02-before']['files']['alice.txt']['mode'] == 0o644
            and states['D02-after']['files']['alice.txt'] is None, 'D02 deletion state mismatch')
    require(states['D03-denied-644']['files']['alice.txt'] == alice, 'D03 denial changed Alice')
    written = states['D03-write-allowed-664-sticky-still-on']['files']['alice.txt']
    file_ok(written)
    require(written['mode'] == 0o664 and written['uid'] == alice['uid']
            and written['gid'] in membergroups and written['gid'] not in (gid, alice['gid'])
            and written['inode'] == alice['inode']
            and written['data'] == alice['data'] + 'Bob can write with file permission\n', 'D03 append state mismatch')
    for label in ('D03-before','D03-denied-644','D03-write-allowed-664-sticky-still-on','D03-after'):
        require(states[label]['shared_mode'] == '0o1770'
                and states[label]['files']['alice-renamed.txt'] is None, 'D03 sticky/rename state mismatch')
    require(states['D03-after']['files']['alice.txt'] == alice, 'D03 failed restoration')
    bob = states['D04-created']['files']['bob.txt']
    file_ok(bob)
    require((bob['uid'], bob['gid']) == (uid, gid) and bob['mode'] == 0o644
            and bob['data'] == 'Bob own file\n', 'D04 Bob ownership/content mismatch')
    require(states['D04-before']['files']['bob.txt'] is None
            and states['D04-before']['files']['bob-renamed.txt'] is None, 'D04 initial names present')
    require(states['D04-renamed-before-delete']['files']['bob-renamed.txt'] == bob
            and states['D04-renamed-before-delete']['files']['bob.txt'] is None, 'D04 rename/owner before delete mismatch')
    for label in ('D04-before','D04-created','D04-renamed-before-delete','D04-after'):
        require(states[label]['shared_mode'] == '0o1770'
                and states[label]['files']['alice.txt'] == alice, 'D04 sticky/Alice changed')
    require(states['D04-after']['files']['bob.txt'] is None
            and states['D04-after']['files']['bob-renamed.txt'] is None, 'D04 delete incomplete')
    return results


def verify_archive(path):
    archive = Archive(path)
    provenance = validate_source(archive)
    folders = sorted({str(PurePosixPath(n).parent) for n in archive.files
                      if n.startswith('source/results/raw/the-phong/') and n.endswith('/result.csv')})
    require(folders, 'no automated D scenario evidence')
    runs = {folder: validate_d_run(archive, folder) for folder in folders}
    return archive, provenance, runs
