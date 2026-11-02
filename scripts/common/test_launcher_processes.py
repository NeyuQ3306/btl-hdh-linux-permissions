"""Real process-tree cleanup in temporary scopes, with current UID only."""
import io
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import launcher_processes as life


class TreeTests(unittest.TestCase):
    def real_coordinator_cancellation(self, cancel_signal):
        import shlex
        helper_code = r'''
import fcntl,json,os,sys,pathlib
from launcher_processes import OwnerScope,ignore_cancellation
fd=os.open('lease',os.O_CREAT|os.O_RDWR,0o600)
fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
scope=OwnerScope(int(sys.argv[1]),int(sys.argv[2]),os.getuid())
pathlib.Path('helper-pid').write_text(str(os.getpid()))
with ignore_cancellation():
 print(json.dumps(dict(kind='launcher-ready',uid=os.getuid(),scenario='all')),flush=True)
 try:
  for line in sys.stdin:
   count=scope.cleanup()
   if line=='release\n': break
   assert line=='clean\n'
   print(json.dumps(dict(kind='launcher-clean',leftovers=count)),flush=True)
 finally: scope.cleanup()
'''
        actor = ('import pathlib,os,signal,time; '
                 'signal.signal(signal.SIGINT,signal.SIG_IGN); '
                 'signal.signal(signal.SIGTERM,signal.SIG_IGN); '
                 'pathlib.Path("actor-pid").write_text(str(os.getpid())); time.sleep(30)')
        worker = ('import pathlib,os,signal,time,subprocess,sys; '
                  'signal.signal(signal.SIGINT,signal.SIG_IGN); '
                  'signal.signal(signal.SIGTERM,signal.SIG_IGN); '
                  'pathlib.Path("worker-pid").write_text(str(os.getpid())); '
                  'subprocess.Popen([sys.executable,"-c",' + repr(actor) + '],start_new_session=True); '
                  'time.sleep(30)')
        runner = r'''
import pathlib,subprocess,sys,types
import launcher
launcher.REPO=pathlib.Path(sys.argv[1])
real_popen=subprocess.Popen
def spawn(argv,**kwargs):
 if argv[0]=='sudo':
  return real_popen([sys.executable,'-c',sys.argv[2],str(__import__('os').getpid()),
                    str(launcher.process(__import__('os').getpid())['start'])],**kwargs)
 return real_popen(argv,**kwargs)
subprocess.Popen=spawn
subprocess.run=lambda *a,**kw: types.SimpleNamespace(returncode=0)
try: launcher.coordinate('all')
except KeyboardInterrupt: raise SystemExit(130)
'''
        env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parent),
                   PYTHONDONTWRITEBYTECODE='1')
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            path = base / 'demos/private/run.sh'
            path.parent.mkdir(parents=True)
            path.write_text('exec ' + shlex.quote(sys.executable) + ' -c ' + shlex.quote(worker))
            for name in ('group-share', 'shared-dir'):
                path = base / 'demos' / name / 'run.sh'
                path.parent.mkdir(parents=True)
                path.write_text('touch unexpected-next-scenario\n')
            with subprocess.Popen([sys.executable, '-c', runner, td, helper_code], cwd=td,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True, env=env) as coordinator:
                try:
                    deadline = time.monotonic() + 5
                    while not (base / 'actor-pid').exists() and time.monotonic() < deadline:
                        time.sleep(0.01)
                    self.assertTrue((base / 'actor-pid').exists())
                    coordinator.send_signal(cancel_signal)
                    time.sleep(0.2)
                    fd = os.open(base / 'lease', os.O_RDONLY)
                    try:
                        with self.assertRaises(BlockingIOError):
                            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        stdout, stderr = coordinator.communicate(timeout=15)
                        self.assertEqual(coordinator.returncode, 130, stdout + stderr)
                        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    finally:
                        os.close(fd)
                    self.assertFalse((base / 'unexpected-next-scenario').exists())
                    for name in ('worker-pid', 'actor-pid'):
                        pid = int((base / name).read_text())
                        try: self.assertIn(life.process(pid)['state'], ('Z', 'X'))
                        except FileNotFoundError: pass
                finally:
                    for name in ('worker-pid', 'actor-pid', 'helper-pid'):
                        if (base / name).exists():
                            try: os.kill(int((base / name).read_text()), signal.SIGKILL)
                            except ProcessLookupError: pass
                    if coordinator.poll() is None:
                        coordinator.kill(); coordinator.communicate()

    def test_real_coordinator_sigint_cleans_tree_before_unlocking(self):
        self.real_coordinator_cancellation(signal.SIGINT)

    def test_real_coordinator_sigterm_cleans_tree_before_unlocking(self):
        self.real_coordinator_cancellation(signal.SIGTERM)

    def test_cleanup_ignores_repeated_interrupt_and_restores_handler(self):
        previous = signal.getsignal(signal.SIGINT)
        with life.ignore_cancellation():
            os.kill(os.getpid(), signal.SIGINT)
            self.assertEqual(signal.getsignal(signal.SIGINT), signal.SIG_IGN)
        self.assertEqual(signal.getsignal(signal.SIGINT), previous)

    def test_orphan_worker_is_killed_before_real_lock_release(self):
        helper_code = r'''
import fcntl,json,os,sys
from launcher_processes import OwnerScope
fd=os.open('lease',os.O_CREAT|os.O_RDWR,0o600)
fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
scope=OwnerScope(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
print('ready',flush=True)
assert sys.stdin.readline()=='clean\n'
count=scope.cleanup()
print(json.dumps(dict(cleaned=count)),flush=True)
assert sys.stdin.readline()=='release\n'
'''
        actor_code = ('import signal,time,pathlib; '
                      'signal.signal(signal.SIGINT,signal.SIG_IGN); '
                      'signal.signal(signal.SIGTERM,signal.SIG_IGN); '
                      'pathlib.Path("actor-ready").touch(); time.sleep(30)')
        worker_code = ('import signal,time,pathlib,subprocess,sys; '
                       'signal.signal(signal.SIGINT,signal.SIG_IGN); '
                       'signal.signal(signal.SIGTERM,signal.SIG_IGN); '
                       'p=subprocess.Popen([sys.executable,"-c",' + repr(actor_code) + '],'
                       'start_new_session=True); '
                       'pathlib.Path("actor-pid").write_text(str(p.pid)); '
                       'pathlib.Path("worker-ready").touch(); time.sleep(30)')
        spawn = ('import subprocess,sys; p=subprocess.Popen([sys.executable,"-c",sys.argv[1]],'
                 'stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); '
                 'print(p.pid,flush=True)')
        env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parent),
                   PYTHONDONTWRITEBYTECODE='1')
        with tempfile.TemporaryDirectory() as td, life.descendant_reaper():
            helper = subprocess.Popen([sys.executable, '-c', helper_code, str(os.getpid()),
                str(life.process(os.getpid())['start']), str(os.getuid())],
                cwd=td, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
            worker = None
            actor = None
            try:
                self.assertEqual(helper.stdout.readline(), 'ready\n')
                output = subprocess.check_output([sys.executable, '-c', spawn, worker_code],
                                                 cwd=td, text=True, env=env)
                worker = int(output)
                deadline = time.monotonic() + 5
                while not (Path(td) / 'actor-ready').exists() and time.monotonic() < deadline:
                    time.sleep(0.01)
                self.assertTrue((Path(td) / 'actor-ready').exists())
                actor = int((Path(td) / 'actor-pid').read_text())
                self.assertEqual(life.process(worker)['ppid'], os.getpid())
                helper.stdin.write('clean\n'); helper.stdin.flush()
                result = json.loads(helper.stdout.readline())
                self.assertGreaterEqual(result['cleaned'], 2)
                for pid in (worker, actor):
                    try:
                        self.assertIn(life.process(pid)['state'], ('Z', 'X'))
                    except FileNotFoundError:
                        pass
                import fcntl
                fd = os.open(Path(td) / 'lease', os.O_RDONLY)
                try:
                    with self.assertRaises(BlockingIOError):
                        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    helper.stdin.write('release\n'); helper.stdin.flush()
                    self.assertEqual(helper.wait(timeout=5), 0)
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                finally:
                    os.close(fd)
            finally:
                for pid in (worker, actor):
                    if pid:
                        try: os.kill(pid, signal.SIGKILL)
                        except ProcessLookupError: pass
                if helper.poll() is None:
                    helper.kill(); helper.wait()
                helper.stdin.close(); helper.stdout.close()
                life.reap_finished()

    def test_reused_pid_is_not_signaled(self):
        scope = object.__new__(life.OwnerScope)
        fd = os.open('/dev/null', os.O_RDONLY)
        with patch.object(life.os, 'pidfd_open', return_value=fd), \
                patch.object(life, 'process', return_value=dict(start=200)), \
                patch.object(life.signal, 'pidfd_send_signal') as send:
            scope.send(dict(pid=123, start=100), signal.SIGTERM)
        send.assert_not_called()

    def test_changed_owner_is_refused_before_tree_scan(self):
        scope = object.__new__(life.OwnerScope)
        scope.owner, scope.start = os.getpid(), -1
        with self.assertRaisesRegex(RuntimeError, 'identity changed'):
            scope.targets()

    def test_uncertain_cleanup_retains_lock_instead_of_returning(self):
        scope = object.__new__(life.OwnerScope)
        with patch.object(scope, 'cleanup', side_effect=RuntimeError('fixture')), \
                patch.object(life.time, 'sleep', side_effect=KeyboardInterrupt), \
                patch('sys.stderr', new_callable=io.StringIO) as stderr:
            with self.assertRaises(KeyboardInterrupt):
                life.hold_on_cleanup_failure(scope)
        self.assertIn('retaining launcher lock', stderr.getvalue())


if __name__ == '__main__':
    unittest.main()
