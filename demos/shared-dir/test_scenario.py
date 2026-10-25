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
