"""Isolated reset/lock tests; no /srv, system accounts, sudo or VM scenario."""
import contextlib
import importlib.util
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

spec = importlib.util.spec_from_file_location('environment', Path(__file__).with_name('environment.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


@unittest.skipUnless(os.geteuid() == 0, 'isolated owner checks need UID 0')
class ResetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        for name, mode in [('private', 0o755), ('project', 0o2770), ('shared', 0o1770)]:
            (self.base / name).mkdir()
            (self.base / name).chmod(mode)
        self.accounts = {name: (os.getuid(), os.getgid()) for name in m.USERS}
        self.fd = os.open(self.base, m.FLAGS)

    def tearDown(self):
        os.close(self.fd)
        self.tmp.cleanup()

    def reset(self):
        with contextlib.redirect_stdout(io.StringIO()):
            m.reset(self.fd, os.getgid(), self.accounts)

    def fixture(self):
        p = self.base / 'private/secret.txt'
        p.write_bytes(b'Du lieu bi mat cua Alice\n')
        p.chmod(0o640)
        return p

    def report_fixture(self):
        p = self.base / 'project/report.txt'
        p.write_bytes(b'Bao cao cua nhom\n')
        p.chmod(0o660)
        return p

    def test_foreign_device_rejected_before_any_unlink(self):
        secret = self.fixture()
        report = self.report_fixture()
        original = os.fstat
        def foreign(fd):
            value = original(fd)
            if os.readlink(f'/proc/self/fd/{fd}') == str(report):
                fields = list(value)
                fields[2] += 1
                return os.stat_result(fields)
            return value
        with mock.patch.object(m.os, 'fstat', side_effect=foreign), mock.patch.object(m.os, 'unlink') as unlink:
            with self.assertRaisesRegex(RuntimeError, 'Mountpoint'):
                self.reset()
            unlink.assert_not_called()
        self.assertEqual(secret.read_bytes(), b'Du lieu bi mat cua Alice\n')
        self.assertEqual(report.read_bytes(), b'Bao cao cua nhom\n')

    def test_same_device_bind_mount_rejected_before_any_unlink(self):
        secret = self.fixture()
        report = self.report_fixture()
        original = m.mount_id
        def bound(fd):
            value = original(fd)
            return value + 100000 if os.readlink(f'/proc/self/fd/{fd}') == str(report) else value
        with mock.patch.object(m, 'mount_id', side_effect=bound), mock.patch.object(m.os, 'unlink') as unlink:
            with self.assertRaisesRegex(RuntimeError, 'Mountpoint'):
                self.reset()
            unlink.assert_not_called()
        self.assertTrue(secret.exists())
        self.assertTrue(report.exists())

    def test_unavailable_mount_identity_fails_closed(self):
        self.fixture()
        with mock.patch.object(m, 'mount_id', side_effect=RuntimeError('Cannot verify mount identity')):
            with self.assertRaises(RuntimeError):
                self.reset()
        self.assertTrue((self.base / 'private/secret.txt').exists())

    def test_ancestor_0700_refused_without_chmod(self):
        self.base.chmod(0o700)
        with self.assertRaisesRegex(RuntimeError, 'traversal'):
            m.check_ancestor(self.fd, 'test ancestor')
        self.assertEqual(self.base.stat().st_mode & 0o7777, 0o700)

    def test_ancestor_0755_allowed(self):
        self.base.chmod(0o755)
        m.check_ancestor(self.fd, 'test ancestor')

    def test_reset_twice_keeps_logs_and_baseline(self):
        self.fixture()
        log = self.base / 'keep-log.txt'
        log.write_text('evidence')
        self.reset()
        self.reset()
        self.assertEqual(log.read_text(), 'evidence')
        self.assertFalse((self.base / 'private/secret.txt').exists())
        self.assertEqual((self.base / 'shared').stat().st_mode & 0o7777, 0o770)
        self.assertEqual((self.base / 'project').stat().st_mode & 0o7777, 0o2770)

    def test_unknown_data_prevents_all_deletion(self):
        known = self.fixture()
        (self.base / 'project/foreign').write_text('keep')
        with self.assertRaisesRegex(RuntimeError, 'Unknown data'):
            self.reset()
        self.assertEqual(known.read_bytes(), b'Du lieu bi mat cua Alice\n')
        self.assertEqual((self.base / 'shared').stat().st_mode & 0o7777, 0o1770)

    def test_changed_content_preserved(self):
        p = self.fixture()
        p.write_text('new data')
        with self.assertRaises(RuntimeError):
            self.reset()
        self.assertEqual(p.read_text(), 'new data')

    def test_symlink_refused(self):
        outside = self.base / 'outside'
        outside.write_text('keep')
        (self.base / 'private/secret.txt').symlink_to(outside)
        with self.assertRaises(OSError):
            self.reset()
        self.assertEqual(outside.read_text(), 'keep')

    def test_hardlink_refused(self):
        p = self.fixture()
        os.link(p, self.base / 'outside')
        with self.assertRaises(RuntimeError):
            self.reset()
        self.assertTrue(p.exists())

    def test_shared_lock_prevents_reset(self):
        fd = os.open(self.base / 'shared', m.FLAGS)
        try:
            m.fcntl.flock(fd, m.fcntl.LOCK_EX | m.fcntl.LOCK_NB)
            with self.assertRaises(BlockingIOError):
                self.reset()
            self.assertEqual((self.base / 'private').stat().st_mode & 0o7777, 0o755)
        finally:
            os.close(fd)

    def test_traversal_symlink_refused(self):
        (self.base / 'shared/traversal').symlink_to(self.base / 'private', target_is_directory=True)
        p = self.fixture()
        with self.assertRaises(OSError):
            self.reset()
        self.assertTrue(p.exists())


if __name__ == '__main__':
    unittest.main()
