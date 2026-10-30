"""Isolated rejection tests using saved P/G logs; no sudo or scenarios."""
import io
import json
import os
from pathlib import Path
import tarfile
import tempfile
import unittest

from evidence import Archive
from pg_evidence import validate_pg_run, verify_pg_archive


@unittest.skipUnless(os.environ.get('W2_TEST_PG_EVIDENCE'), 'set W2_TEST_PG_EVIDENCE to reviewed P/G archive')
class PGEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.archive, _, self.runs = verify_pg_archive(Path(os.environ['W2_TEST_PG_EVIDENCE']))
        self.private = next(f for f in self.runs if '-private-' in f)
        self.group = next(f for f in self.runs if '-group-share-' in f)

    def change_events(self, folder, mutate, both=False):
        for name in ('terminal.log', 'states.txt') if both else ('terminal.log',):
            path = folder + '/' + name
            lines = []
            for line in self.archive.read(path).decode().splitlines():
                if line.startswith('{'):
                    value = json.loads(line)
                    mutate(value)
                    line = json.dumps(value)
                lines.append(line)
            self.archive.files[path] = ('\n'.join(lines) + '\n').encode()

    def change_actor(self, folder, who, op, field, value):
        def mutate(e):
            if e.get('kind') == 'command' and e['actor'] == who:
                r = json.loads(e['stdout'])
                if r['op'] == op:
                    r[field] = value
                    e['stdout'] = json.dumps(r)
        self.change_events(folder, mutate)

    def test_all_six_original_runs_pass_independent_checks(self):
        self.assertEqual(len(self.runs), 6)
        self.assertEqual(sum(len(cases) for cases in self.runs.values()), 21)

    def test_enoent_does_not_count_as_permission_denial(self):
        self.change_actor(self.private, 'hdperm_bob', 'secret-denied-write', 'errno', 2)
        with self.assertRaisesRegex(ValueError, 'syscall sequence'):
            validate_pg_run(self.archive, self.private)

    def test_sudo_error_does_not_count_as_permission_denial(self):
        def mutate(e):
            if e.get('kind') == 'command':
                e['exit_code'] = 125
        self.change_events(self.group, mutate)
        with self.assertRaisesRegex(ValueError, 'errno/exit'):
            validate_pg_run(self.archive, self.group)

    def test_root_actor_rejected(self):
        self.change_actor(self.private, 'hdperm_bob', 'secret-read', 'uid', 0)
        with self.assertRaisesRegex(ValueError, 'identity/groups'):
            validate_pg_run(self.archive, self.private)

    def test_changed_groups_rejected(self):
        self.change_actor(self.private, 'hdperm_bob', 'secret-read', 'groups', [1003])
        with self.assertRaises(ValueError):
            validate_pg_run(self.archive, self.private)

    def test_wrong_actor_command_rejected(self):
        def mutate(e):
            if e.get('kind') == 'command':
                e['argv'] = e['argv'].replace('-u hdperm_bob', '-u root')
        self.change_events(self.group, mutate)
        with self.assertRaisesRegex(ValueError, 'actor command'):
            validate_pg_run(self.archive, self.group)

    def test_denial_cannot_change_content_even_with_recomputed_hash(self):
        def mutate(e):
            if e.get('label') == 'P02-after':
                from evidence import sha
                f = e['files']['secret.txt']
                f['content'] = 'changed'
                f['sha256'] = sha(b'changed')
        self.change_events(self.private, mutate, both=True)
        with self.assertRaisesRegex(ValueError, 'fixture changed'):
            validate_pg_run(self.archive, self.private)

    def test_wrong_setgid_group_rejected(self):
        def mutate(e):
            if e.get('label') in ('G03-umask0002', 'G03-after'):
                e['files']['bob-new.txt']['gid'] += 10
        self.change_events(self.group, mutate, both=True)
        with self.assertRaisesRegex(ValueError, 'owner/group/mode/umask'):
            validate_pg_run(self.archive, self.group)

    def test_wrong_umask_rejected(self):
        self.change_actor(self.group, 'hdperm_bob', 'create-0002', 'umask', '0o22')
        with self.assertRaisesRegex(ValueError, 'umask'):
            validate_pg_run(self.archive, self.group)

    def test_missing_intermediate_snapshot_rejected(self):
        for name in ('terminal.log', 'states.txt'):
            p = self.group + '/' + name
            self.archive.files[p] = b'\n'.join(line for line in self.archive.read(p).splitlines()
                                              if b'"label": "G03-umask0002"' not in line) + b'\n'
        with self.assertRaisesRegex(ValueError, 'snapshots'):
            validate_pg_run(self.archive, self.group)

    def test_wrong_execution_source_rejected(self):
        p = self.private + '/execution-source/demos/private/scenario.py'
        self.archive.files[p] += b'\n# changed\n'
        with self.assertRaisesRegex(ValueError, 'execution-source mismatch'):
            validate_pg_run(self.archive, self.private)

    def test_wrong_metadata_source_hash_rejected(self):
        p = self.group + '/metadata.txt'
        value = self.archive.json(p)
        value['source_sha256']['scripts/common/environment.py'] = '0' * 64
        self.archive.files[p] = json.dumps(value).encode()
        with self.assertRaisesRegex(ValueError, 'code hash mismatch'):
            validate_pg_run(self.archive, self.group)

    def test_csv_lf_normalization_rejected_by_original_checksum(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'normalized.tar.gz'
            with tarfile.open(path, 'w:gz') as archive:
                for name, data in self.archive.files.items():
                    if name.endswith('/result.csv'):
                        data = data.replace(b'\r\n', b'\n')
                    member = tarfile.TarInfo(name)
                    member.size = len(data)
                    archive.addfile(member, io.BytesIO(data))
            with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
                Archive(path)

    def test_named_identity_anchor_rejects_consistent_wrong_uid(self):
        # Synthetic anchor only tests the verifier, never claims VM measurement.
        from pg_evidence import ALICE, BOB
        anchor = {'accounts': {ALICE: dict(uid=999, gid=1002, groups=[1001, 1002]),
                               BOB: dict(uid=1002, gid=1003, groups=[1001, 1003])}}
        with self.assertRaisesRegex(ValueError, 'named actor anchor'):
            validate_pg_run(self.archive, self.private, anchor)

    def test_csv_pass_label_cannot_override_wrong_syscall(self):
        self.change_actor(self.group, 'hdperm_outside', 'project-enter', 'errno', 0)
        with self.assertRaises(ValueError):
            validate_pg_run(self.archive, self.group)

    def test_outside_team_membership_rejected_even_when_consistent(self):
        def mutate(e):
            if e.get('kind') == 'command' and e['actor'] == 'hdperm_outside':
                r = json.loads(e['stdout'])
                r['groups'].append(1001)
                e['stdout'] = json.dumps(r)
        self.change_events(self.group, mutate)
        with self.assertRaisesRegex(ValueError, 'Outside identity/team'):
            validate_pg_run(self.archive, self.group)

    def test_wrong_directory_mode_rejected(self):
        def mutate(e):
            if e.get('kind') == 'state':
                e['directory_mode'] = '0o770'
        self.change_events(self.group, mutate, both=True)
        with self.assertRaisesRegex(ValueError, 'directory state'):
            validate_pg_run(self.archive, self.group)

    def test_p01_short_write_rejected(self):
        self.change_actor(self.private, 'hdperm_alice', 'secret-write', 'written', 1)
        with self.assertRaisesRegex(ValueError, 'read/write mismatch'):
            validate_pg_run(self.archive, self.private)

    def test_missing_vm_metadata_rejected(self):
        p = self.private + '/metadata.txt'
        m = self.archive.json(p)
        m['virtualization']['stdout'] = 'docker\n'
        self.archive.files[p] = json.dumps(m).encode()
        with self.assertRaisesRegex(ValueError, 'VM metadata'):
            validate_pg_run(self.archive, self.private)

    def test_valid_synthetic_named_anchors_accept_both_schemas(self):
        # Derived from saved logs to exercise the new anchor interface only.
        # This is an isolated test, not a new root capture or VM result.
        from evidence import events
        from pg_evidence import ALICE
        for folder in (self.private, self.group):
            accounts = {}
            for event in events(self.archive.read(folder + '/terminal.log')):
                if event['kind'] == 'command':
                    r = json.loads(event['stdout'])
                    accounts[event['actor']] = {k: r[k] for k in ('uid', 'gid', 'groups')}
            states = events(self.archive.read(folder + '/states.txt'))
            if '-private-' in folder:
                team = next(e for e in states if e['label'] == 'P03-mode-0640')['files']['secret.txt']['gid']
            else:
                report = states[0]['files']['report.txt']
                team = report['gid']
                accounts[ALICE] = dict(uid=report['uid'])
            anchor = {'accounts': accounts, 'team': team, 'directories': {
                'base': dict(uid=0, gid=0, mode='0o755'),
                'private': dict(uid=0, gid=0, mode='0o755'),
                'project': dict(uid=0, gid=team, mode='0o2770'),
                'shared': dict(uid=0, gid=team, mode='0o1770')}}
            self.assertEqual(validate_pg_run(self.archive, folder, anchor), self.runs[folder])
            anchor['directories']['private']['uid'] = 123
            with self.assertRaisesRegex(ValueError, 'directory owner anchor'):
                validate_pg_run(self.archive, folder, anchor)


if __name__ == '__main__':
    unittest.main()
