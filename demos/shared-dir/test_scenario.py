"""Isolated Linux syscall checks; numeric test UIDs, never account creation or VM evidence."""
import contextlib
import csv
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('scenario', Path(__file__).with_name('scenario.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


SINGLE_ID_MAP = Path('/proc/self/uid_map').read_text().split()[-1] == '1'


class IsolatedScenario(module.Scenario):
    def preflight(self):
        # Test-only environment adapter; production preflight is never bypassed by CLI.
        self.team = os.getgid() if SINGLE_ID_MAP else 62000
        self.actor_info = {'hdperm_alice': (61001, 62001, [62000, 62001]),
                           'hdperm_bob': (61002, 62002, [62000, 62002])}
        self.base_fd = os.open(module.BASE, module.FLAGS)
        self.shared_fd = os.open('shared', module.FLAGS, dir_fd=self.base_fd)
        self.prepare()

    def actor(self, operation):
        uid, gid, groups = self.actor_info['hdperm_bob']
        def drop():
            os.setgroups(groups)
            os.setgid(gid)
            os.setuid(uid)
        p = subprocess.run([sys.executable, '-c', module.ACTOR_CODE, str(module.BASE), operation, str(uid)],
                           capture_output=True, text=True, preexec_fn=drop, timeout=10)
        record = json.loads(p.stdout)
        self.codes.append(f'{operation}={p.returncode}/errno:{record["errno"]}')
        module.emit('test-command', **record)
        return record


@unittest.skipUnless(os.geteuid() == 0, 'needs root solely for isolated numeric UID checks')
class ScenarioTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='phong-w2-isolated-')
        self.root = Path(self.temp.name)
        self.root.chmod(0o755)
        self.old_base = module.BASE
        module.BASE = self.root / 'demo'
        module.BASE.mkdir(mode=0o755)
        shared = module.BASE / 'shared'
        shared.mkdir(mode=0o770)
        os.chown(shared, 0, os.getgid() if SINGLE_ID_MAP else 62000)
        shared.chmod(0o770)

    def tearDown(self):
        module.BASE = self.old_base
        self.temp.cleanup()

    def run_scenario(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = IsolatedScenario().run()
        events = [json.loads(x) for x in output.getvalue().splitlines()]
        return code, events

    @unittest.skipIf(SINGLE_ID_MAP, 'host maps only UID/GID 0; run on Ubuntu VM for real actor tests')
    def test_real_permissions_and_two_runs(self):
        for attempt in range(2):
            code, events = self.run_scenario()
            self.assertEqual(code, 0, events)
            self.assertEqual([(e['case_id'], e['status']) for e in events if e['kind'] == 'result'],
                             [(x, 'PASS') for x in module.CASES])
            ops = [e for e in events if e['kind'] == 'test-command']
            self.assertTrue(all(x['uid'] == 61002 for x in ops))
            self.assertEqual([e['errno'] for e in ops if e['op'] == 'write'], [13, 0])
            self.assertEqual([e['errno'] for e in ops if e['op'] == 'unlink-again'], [1])
            self.assertEqual((module.BASE / 'shared/alice.txt').read_bytes(), module.ALICE)
            self.assertEqual((module.BASE / 'shared').stat().st_mode & 0o7777, 0o1770)
            self.assertFalse((module.BASE / 'shared/bob-renamed.txt').exists())

    def test_unknown_file_refused_and_preserved(self):
        foreign = module.BASE / 'shared/foreign.txt'
        foreign.write_text('do not touch')
        code, events = self.run_scenario()
        self.assertEqual(code, 1)
        self.assertEqual(foreign.read_text(), 'do not touch')
        self.assertFalse(any(e['kind'] == 'result' and e['status'] == 'PASS' for e in events))
        self.assertEqual((module.BASE / 'shared').stat().st_mode & 0o7777, 0o770)

    def test_symlink_and_hardlink_do_not_modify_outside_file(self):
        outside = self.root / 'outside.txt'
        outside.write_text('untouched')
        target = module.BASE / 'shared/alice.txt'
        for kind in ('symlink', 'hardlink'):
            if kind == 'symlink':
                target.symlink_to(outside)
            else:
                os.link(outside, target)
            code, events = self.run_scenario()
            self.assertEqual(code, 1, events)
            self.assertEqual(outside.read_text(), 'untouched')
            target.unlink()

    def test_foreign_known_name_is_preserved(self):
        target = module.BASE / 'shared/alice.txt'
        target.write_text('Alice fixture v1\n')  # root-owned: must not be adopted.
        code, events = self.run_scenario()
        self.assertEqual(code, 1, events)
        self.assertEqual(target.stat().st_uid, 0)
        self.assertEqual(target.read_text(), 'Alice fixture v1\n')

    def test_symlink_traversal_is_refused(self):
        outside = self.root / 'outside'
        outside.mkdir()
        (outside / 'readme.txt').write_text('untouched')
        (module.BASE / 'shared/traversal').symlink_to(outside, target_is_directory=True)
        code, events = self.run_scenario()
        self.assertEqual(code, 1, events)
        self.assertEqual((outside / 'readme.txt').read_text(), 'untouched')

    def test_missing_file_denial_is_not_pass(self):
        target = module.BASE / 'shared/missing.txt'
        class MissingAlice(module.Scenario):
            def actor(self, operation):
                try:
                    target.unlink()
                    return {'errno': 0}
                except OSError as exc:
                    return {'errno': exc.errno}
        with self.assertRaisesRegex(RuntimeError, 'expected errno 1'):
            MissingAlice().expect('unlink', 1)

    def test_fifo_manifest_refused_without_waiting_for_writer(self):
        marker = module.BASE / '.hdperm-manifest'
        os.mkfifo(marker, 0o600)
        sentinel = module.BASE / 'shared/keep.txt'
        sentinel.write_text('untouched')
        child = '''import importlib.util,os,sys
from pathlib import Path
spec=importlib.util.spec_from_file_location('s',sys.argv[1]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.BASE=Path(sys.argv[2]);m.open_chain=lambda p:os.open(p,m.FLAGS)
raise SystemExit(m.Scenario().run())
'''
        result = subprocess.run([sys.executable, '-c', child, module.__file__, str(module.BASE)],
                                capture_output=True, text=True, timeout=2)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('unsafe W1-Q manifest', result.stdout)
        self.assertEqual(sentinel.read_text(), 'untouched')


@unittest.skipUnless(os.geteuid() == 0, 'isolated ownership checks require UID 0')
class PutTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='phong-put-regression-')
        self.base = Path(self.temp.name)
        self.base.chmod(0o1770)
        self.fd = os.open(self.base, module.FLAGS)
        self.scenario = module.Scenario()
        # Test-only identity mapping. Does not claim to exercise real Alice/Bob.
        self.scenario.team = 0
        self.scenario.actor_info = {'hdperm_alice': (0, 0, [0])}

    def tearDown(self):
        os.close(self.fd)
        self.temp.cleanup()

    def test_restore_existing_avoids_creat_under_emulated_protected_regular(self):
        target = self.base / 'alice.txt'
        target.write_bytes(module.ALICE + module.APPEND)
        target.chmod(0o644)
        inode = target.stat().st_ino
        real_open = os.open
        seen = []
        def protected_open(name, flags, *args, **kwargs):
            if name == 'alice.txt' and kwargs.get('dir_fd') == self.fd:
                seen.append(flags)
                if flags & os.O_CREAT and target.exists():
                    raise PermissionError(13, 'emulated protected_regular=2', name)
            return real_open(name, flags, *args, **kwargs)
        with patch.object(module.os, 'open', side_effect=protected_open):
            self.scenario.put(self.fd, 'alice.txt', module.ALICE)
        self.assertTrue(seen)
        self.assertTrue(all(not flags & (os.O_CREAT | os.O_TRUNC) for flags in seen))
        self.assertEqual(target.read_bytes(), module.ALICE)
        self.assertEqual(target.stat().st_ino, inode)
        self.assertEqual(target.stat().st_mode & 0o7777, 0o644)
        self.assertEqual((target.stat().st_uid, target.stat().st_gid), (0, 0))
        self.assertEqual(self.base.stat().st_mode & 0o7777, 0o1770)

    def test_new_fixture_uses_exclusive_creation(self):
        real_open = os.open
        flags_seen = []
        def trace(name, flags, *args, **kwargs):
            flags_seen.append(flags)
            return real_open(name, flags, *args, **kwargs)
        with patch.object(module.os, 'open', side_effect=trace):
            self.scenario.put(self.fd, 'alice.txt', module.ALICE)
        create_flags = [f for f in flags_seen if f & os.O_CREAT]
        self.assertEqual(len(create_flags), 1)
        self.assertTrue(create_flags[0] & os.O_EXCL)
        self.assertEqual((self.base / 'alice.txt').read_bytes(), module.ALICE)

    def test_racing_creation_preserves_other_entry(self):
        target = self.base / 'alice.txt'
        real_open = os.open
        def race(name, flags, *args, **kwargs):
            if flags & os.O_CREAT:
                target.write_bytes(b'foreign data')
            return real_open(name, flags, *args, **kwargs)
        with patch.object(module.os, 'open', side_effect=race):
            with self.assertRaises(FileExistsError):
                self.scenario.put(self.fd, 'alice.txt', module.ALICE)
        self.assertEqual(target.read_bytes(), b'foreign data')

    def test_existing_wrong_owner_preserved(self):
        target = self.base / 'alice.txt'
        target.write_bytes(b'foreign data')
        target.chmod(0o644)
        self.scenario.actor_info['hdperm_alice'] = (61001, 0, [0])
        with self.assertRaisesRegex(RuntimeError, 'unrecognized existing fixture'):
            self.scenario.put(self.fd, 'alice.txt', module.ALICE)
        self.assertEqual(target.read_bytes(), b'foreign data')

    def test_links_cannot_overwrite_outside_file(self):
        outside = self.base / 'outside'
        outside.write_bytes(b'foreign data')
        target = self.base / 'alice.txt'
        for kind in ('symlink', 'hardlink'):
            with self.subTest(kind=kind):
                if kind == 'symlink':
                    target.symlink_to(outside)
                else:
                    os.link(outside, target)
                with self.assertRaises((OSError, RuntimeError)):
                    self.scenario.put(self.fd, 'alice.txt', module.ALICE)
                self.assertEqual(outside.read_bytes(), b'foreign data')
                target.unlink()


class EvidenceTests(unittest.TestCase):
    def capture(self, events):
        worker = SimpleNamespace(stdout=io.StringIO(''.join(json.dumps(e) + '\n' for e in events)),
                                 wait=lambda: 1, poll=lambda: 1)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with patch.object(module, 'ROOT', root), patch.object(module.os, 'geteuid', return_value=1000), \
                 patch.object(module.subprocess, 'run', return_value=SimpleNamespace(returncode=0, stdout='', stderr='')), \
                 patch.object(module.subprocess, 'Popen', return_value=worker), \
                 contextlib.redirect_stdout(io.StringIO()):
                result = module.coordinate()
            run = next((root / 'results/raw/the-phong').iterdir())
            with (run / 'result.csv').open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertTrue((run / 'terminal.log').is_file())
            self.assertEqual(result, 1)
            return rows

    def assert_not_run(self, rows):
        for row in rows:
            self.assertEqual(row['status'], 'NOT_RUN')
            for key in ('actual', 'exit_code', 'evidence_path'):
                self.assertEqual(row[key], '')

    def test_preflight_error_keeps_evidence_fields_empty(self):
        rows = self.capture([dict(kind='error', message='missing marker')])
        self.assert_not_run(rows)

    def test_executed_failure_has_log_but_later_cases_do_not(self):
        rows = self.capture([dict(kind='result', case_id='D01', status='FAIL',
                                  actual='wrong errno', exit_code='read=1/errno:2')])
        self.assertEqual(rows[0]['status'], 'FAIL')
        self.assertEqual(rows[0]['evidence_path'], 'terminal.log')
        self.assert_not_run(rows[1:])


if __name__ == '__main__':
    unittest.main()
