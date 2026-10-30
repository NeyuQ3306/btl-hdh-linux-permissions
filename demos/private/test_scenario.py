"""Isolated regression tests, never VM evidence. No users or /srv are created.

Root is needed only for temporary UID/GID ownership and child credential drops.
These tests do not call sudo, setup/reset or the launcher.
"""
import contextlib
import errno
import fcntl
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

spec = importlib.util.spec_from_file_location('viet_scenario', Path(__file__).with_name('scenario.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


@unittest.skipUnless(os.geteuid() == 0, 'temporary UID/GID tests require root')
class ScenarioTests(unittest.TestCase):
    def setUp(self):
        for kind in ('uid', 'gid'):
            ranges = [list(map(int, line.split())) for line in Path('/proc/self/' + kind + '_map').read_text().splitlines()]
            if not all(any(start <= value < start + length for start, _, length in ranges)
                       for value in (24001, 24002, 24003, 24010)):
                self.skipTest('host user namespace does not map temporary test UIDs/GIDs')
        self.tmp = tempfile.TemporaryDirectory(prefix='w2-viet-isolated-')
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.base.chmod(0o755)
        self.team = 24010
        self.accounts = {'hdperm_alice': (24001, 24001), 'hdperm_bob': (24002, 24002),
                         'hdperm_outside': (24003, 24003)}
        self.identities = {k: (*v, [v[1]] + ([self.team] if k != 'hdperm_outside' else []))
                           for k, v in self.accounts.items()}
        for name, mode, gid in [('private', 0o755, 0), ('project', 0o2770, self.team),
                                ('shared', 0o770, self.team)]:
            p = self.base / name
            p.mkdir(); os.chown(p, 0, gid); p.chmod(mode)
        self.env = m.environment()
        patch = mock.patch.object(m, 'BASE', self.base)
        patch.start(); self.addCleanup(patch.stop)

    def scenario(self, name):
        s = m.Scenario(name)
        s.env, s.team, s.accounts, s.identities = self.env, self.team, self.accounts, self.identities
        s.fd = os.open(self.base / s.folder, self.env.FLAGS)
        self.addCleanup(lambda: os.close(s.fd) if s.fd is not None else None)

        def actor(who, operation):
            uid, gid, groups = self.identities[who]

            def drop():
                os.setgroups(groups); os.setgid(gid); os.setuid(uid)

            p = subprocess.run([sys.executable, '-c', m.ACTOR_CODE, str(self.base), operation],
                               capture_output=True, text=True, preexec_fn=drop, cwd='/tmp')
            return s.decode_actor(who, operation, p)

        s.actor = actor
        return s

    def run_cases(self, name):
        s = self.scenario(name)
        with contextlib.redirect_stdout(io.StringIO()):
            s.prepare()
            for case in m.CASES[name]:
                getattr(s, case.lower())()
        return s

    def test_private_all_four_cases_and_repeat(self):
        self.run_cases('private')
        s = self.run_cases('private')
        s.assert_file('secret.txt', 'hdperm_alice', self.team, 0o640, m.SECRET)

    def test_group_all_three_cases_umasks_and_repeat(self):
        self.run_cases('group-share')
        s = self.run_cases('group-share')
        s.assert_file('report.txt', 'hdperm_alice', self.team, 0o660, m.REPORT + m.UPDATE)
        s.assert_file('bob-new.txt', 'hdperm_bob', self.team, 0o664, m.NEW)
        s.assert_file('bob-umask0022.txt', 'hdperm_bob', self.team, 0o644, m.COMPARE)

    def test_completed_fixtures_match_reset_catalog(self):
        catalog = self.env.specs(self.team, self.accounts)
        for name in ('private', 'group-share'):
            s = self.run_cases(name)
            for path in (self.base / s.folder).iterdir():
                r = s.read(path.name)
                uid, gids, modes, contents = catalog[s.folder + '/' + path.name]
                self.assertEqual(r['uid'], uid)
                self.assertIn(r['gid'], gids)
                self.assertIn(int(r['mode'], 8), modes)
                self.assertIn(r['content'].encode(), contents)

    def test_unknown_entry_preserves_all_existing_files(self):
        s = self.run_cases('group-share')
        target = self.base / 'project/report.txt'
        before = target.read_bytes(), target.stat()
        (self.base / 'project/unknown.txt').write_text('preserve me')
        with self.assertRaisesRegex(RuntimeError, 'Unknown fixture'):
            s.prepare()
        self.assertEqual(target.read_bytes(), before[0])
        self.assertEqual(target.stat().st_ino, before[1].st_ino)
        self.assertEqual((self.base / 'project').stat().st_mode & 0o7777, 0o2770)

    def test_wrong_content_preserved(self):
        s = self.run_cases('private')
        target = self.base / 'private/secret.txt'
        target.write_bytes(b'not in catalog')
        with self.assertRaisesRegex(RuntimeError, 'Unrecognized fixture'):
            s.prepare()
        self.assertEqual(target.read_bytes(), b'not in catalog')

    def test_symlink_refused_without_touching_target(self):
        s = self.scenario('private')
        outside = self.base / 'outside'
        outside.write_bytes(b'preserve')
        (self.base / 'private/secret.txt').symlink_to(outside)
        with self.assertRaises(OSError):
            s.prepare()
        self.assertEqual(outside.read_bytes(), b'preserve')
        self.assertTrue((self.base / 'private/secret.txt').is_symlink())
        self.assertEqual((self.base / 'private').stat().st_mode & 0o7777, 0o755)

    def test_hardlink_refused_without_touching_target(self):
        s = self.scenario('private')
        outside = self.base / 'outside'
        outside.write_bytes(b'preserve')
        os.link(outside, self.base / 'private/secret.txt')
        with self.assertRaisesRegex(RuntimeError, 'Unsafe fixture'):
            s.prepare()
        self.assertEqual(outside.read_bytes(), b'preserve')
        self.assertEqual(outside.stat().st_nlink, 2)

    def test_enoent_is_not_permission_denial(self):
        s = self.scenario('private')
        with self.assertRaisesRegex(RuntimeError, 'expected errno 13'):
            s.expect('hdperm_bob', 'secret-read', errno.EACCES)

    def test_wrong_identity_is_rejected(self):
        s = self.scenario('private')
        r = dict(op='secret-read', uid=0, gid=0, groups=[0], errno=0)
        with self.assertRaisesRegex(RuntimeError, 'identity mismatch'):
            s.decode_actor('hdperm_bob', 'secret-read', subprocess.CompletedProcess([], 0, json.dumps(r)))

    def test_preflight_failure_never_emits_pass(self):
        s = self.scenario('private')
        s.preflight = mock.Mock(side_effect=RuntimeError('busy or invalid environment'))
        # run closes its descriptors; the normal cleanup must not close twice.
        fd = s.fd; s.fd = None; os.close(fd)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(s.run(), 1)
        events = [json.loads(line) for line in out.getvalue().splitlines()]
        self.assertFalse(any(e['kind'] == 'result' for e in events))

    def test_reset_lock_conflict_is_nonblocking(self):
        first = os.open(self.base / 'shared', self.env.FLAGS)
        second = os.open(self.base / 'shared', self.env.FLAGS)
        try:
            fcntl.flock(first, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaises(BlockingIOError):
                fcntl.flock(second, fcntl.LOCK_EX | fcntl.LOCK_NB)
        finally:
            os.close(first); os.close(second)


class CaptureTests(unittest.TestCase):
    def setUp(self):
        self.s = m.Scenario('private')
        self.s.identities = {'hdperm_bob': (1002, 1003, [1003, 1001])}

    def response(self, **changes):
        value = dict(op='secret-read', uid=1002, gid=1003, groups=[1003, 1001], errno=0)
        value.update(changes)
        return subprocess.CompletedProcess([], 0 if value['errno'] == 0 else 1, json.dumps(value))

    def test_denial_errno_and_exit_are_preserved(self):
        r = self.s.decode_actor('hdperm_bob', 'secret-read', self.response(errno=errno.EACCES))
        self.assertEqual(r['errno'], errno.EACCES)
        self.assertIn('errno:13', self.s.codes[0])

    def test_sudo_failure_cannot_be_valid_actor_result(self):
        with self.assertRaises((ValueError, RuntimeError)):
            self.s.decode_actor('hdperm_bob', 'secret-read', subprocess.CompletedProcess([], 1, ''))

    def test_groups_mismatch_blocks_result(self):
        with self.assertRaisesRegex(RuntimeError, 'identity mismatch'):
            self.s.decode_actor('hdperm_bob', 'secret-read', self.response(groups=[1003]))

    def test_success_exit_with_denial_record_is_rejected(self):
        p = self.response(errno=errno.EACCES); p.returncode = 0
        with self.assertRaisesRegex(RuntimeError, 'Inconsistent actor exit'):
            self.s.decode_actor('hdperm_bob', 'secret-read', p)

    def test_failed_case_stops_later_cases(self):
        self.s.preflight = mock.Mock()
        self.s.snapshot = mock.Mock()
        self.s.p01 = mock.Mock(side_effect=RuntimeError('behavior mismatch'))
        self.s.p02 = mock.Mock()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(self.s.run(), 1)
        rows = [json.loads(line) for line in out.getvalue().splitlines()]
        self.assertEqual([(r['case_id'], r['status']) for r in rows if r['kind'] == 'result'], [('P01', 'FAIL')])
        self.s.p02.assert_not_called()


class FileGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='w2-viet-file-guard-')
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name) / 'private'
        self.folder.mkdir(mode=0o755)
        self.s = m.Scenario('private')
        self.s.env = m.environment()
        self.s.team = os.getgid()
        self.s.accounts = {a: (os.getuid(), os.getgid()) for a in self.s.env.USERS}
        self.s.fd = os.open(self.folder, self.s.env.FLAGS)
        self.addCleanup(os.close, self.s.fd)

    def test_symlink_is_preserved_and_directory_mode_restored(self):
        target = Path(self.tmp.name) / 'target'; target.write_text('keep')
        link = self.folder / 'secret.txt'; link.symlink_to(target)
        with self.assertRaises(OSError):
            self.s.prepare()
        self.assertTrue(link.is_symlink())
        self.assertEqual(target.read_text(), 'keep')
        self.assertEqual(self.folder.stat().st_mode & 0o7777, 0o755)

    def test_hardlink_is_preserved(self):
        target = Path(self.tmp.name) / 'target'; target.write_text('keep')
        os.link(target, self.folder / 'secret.txt')
        with self.assertRaisesRegex(RuntimeError, 'Unsafe fixture'):
            self.s.prepare()
        self.assertEqual(target.stat().st_nlink, 2)
        self.assertEqual(target.read_text(), 'keep')

    def test_unknown_data_is_not_deleted(self):
        (self.folder / 'unknown').write_text('keep')
        with self.assertRaisesRegex(RuntimeError, 'Unknown fixture'):
            self.s.prepare()
        self.assertEqual((self.folder / 'unknown').read_text(), 'keep')


if __name__ == '__main__':
    unittest.main()
