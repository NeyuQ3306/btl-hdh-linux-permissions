"""Real mount regression in a private user/mount namespace and temporary files only."""
from pathlib import Path
import subprocess
import sys
import unittest

WORKER = r'''
import importlib.util,os,pathlib,subprocess,sys,tempfile
spec=importlib.util.spec_from_file_location('e',sys.argv[1]);e=importlib.util.module_from_spec(spec);spec.loader.exec_module(e)
with tempfile.TemporaryDirectory() as tmp:
    p=pathlib.Path(tmp)
    for n,mode in [('private',0o755),('project',0o2770),('shared',0o1770)]:
        (p/n).mkdir();(p/n).chmod(mode)
    secret=p/'private/secret.txt';secret.write_bytes(b'Du lieu bi mat cua Alice\n');secret.chmod(0o640)
    report=p/'project/report.txt';report.write_bytes(b'Bao cao cua nhom\n');report.chmod(0o660)
    foreign=p/'foreign';foreign.mkdir()
    tmpfs=sys.argv[2]=='other-device'
    mounted=False;bound=False
    try:
        if tmpfs:
            subprocess.run(['mount','-t','tmpfs','none',str(foreign)],check=True);mounted=True
        source=foreign/'report.txt';source.write_bytes(b'Bao cao cua nhom\n');source.chmod(0o660)
        subprocess.run(['mount','--bind',str(source),str(report)],check=True);bound=True
        before={q:q.read_bytes() for q in (secret,report)}
        fd=os.open(p,e.FLAGS)
        try:
            try:e.reset(fd,0,{n:(0,0) for n in e.USERS})
            except RuntimeError as exc:assert 'Mountpoint' in str(exc),str(exc)
            else:raise AssertionError('Reset accepted a mounted fixture')
        finally:os.close(fd)
        assert all(q.exists() and q.read_bytes()==data for q,data in before.items())
        assert (p/'shared').stat().st_mode & 0o7777 == 0o1770
    finally:
        if bound:subprocess.run(['umount',str(report)],check=True)
        if mounted:subprocess.run(['umount',str(foreign)],check=True)
'''


class MountTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            p = subprocess.run(['unshare', '--user', '--map-root-user', '--mount', 'true'],
                               capture_output=True, text=True)
        except FileNotFoundError:
            raise unittest.SkipTest('unshare unavailable')
        if p.returncode:
            raise unittest.SkipTest('user/mount namespace unavailable: ' + p.stderr.strip())

    def run_mount(self, kind):
        p = subprocess.run(['unshare', '--user', '--map-root-user', '--mount',
                            sys.executable, '-c', WORKER,
                            str(Path(__file__).with_name('environment.py').resolve()), kind],
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_same_device_bind(self):
        self.run_mount('same-device')

    def test_other_device_bind(self):
        self.run_mount('other-device')


if __name__ == '__main__':
    unittest.main()
