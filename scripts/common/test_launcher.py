"""Offline launcher tests: temporary directories/processes, no sudo or demo calls."""
import contextlib
import fcntl
import io
import json
import os
from pathlib import Path
import pty
import subprocess
import sys
import tempfile
import shutil
import unittest
from unittest.mock import Mock, patch

import environment as env
import launcher


class BrokerTests(unittest.TestCase):
    def execute(self, stdin, validate_error=None, missing=False):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            for name in launcher.NAMES:
                path = base / 'demos' / name / 'run.sh'
                path.parent.mkdir(parents=True)
                if not missing:
                    path.write_text('# fixture, never executed\n')
            events = []
            def locked():
                fd = os.open(base, os.O_RDONLY | os.O_DIRECTORY)
                try:
                    with self.assertRaises(BlockingIOError):
                        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                finally:
                    os.close(fd)
            def read(_):
                locked()
                self.assertIn('launcher-ready', output.getvalue())
                events.append('waiting-with-lock')
                return stdin
            def reset(*_):
                locked()
                events.append('reset-with-lock')
            output = io.StringIO()
            with patch.object(env, 'REPO', base), \
                    patch.object(env, 'directory', side_effect=lambda _: os.open(base, os.O_RDONLY)), \
                    patch.object(env.os, 'geteuid', return_value=0), \
                    patch.dict(os.environ, SUDO_UID=str(os.getuid())), \
                    patch.object(env, 'validate', side_effect=validate_error,
                                 return_value=(1, {})) as validate, \
                    patch.object(env, 'reset', side_effect=reset) as reset_mock, \
                    patch.object(env, 'OwnerScope'), \
                    patch.object(env, 'hold_on_cleanup_failure', return_value=0), \
                    patch.object(env.sys, 'stdin', Mock(readline=read)), \
                    patch('sys.argv', ['environment.py', 'launch', 'all', '--coordinator-pid', str(os.getpid()), '--coordinator-start', '1']), \
                    contextlib.redirect_stdout(output):
                try:
                    env.main()
                finally:
                    fd = os.open(base, os.O_RDONLY)
                    try:
                        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    finally:
                        os.close(fd)
                    if validate_error or missing:
                        reset_mock.assert_not_called()
                        self.assertNotIn('launcher-ready', output.getvalue())
                    validate.assert_called_once()
            return events

    def test_real_lock_held_from_reset_until_release(self):
        self.assertEqual(self.execute('release\n'), ['reset-with-lock', 'waiting-with-lock'])

    def test_disconnect_releases_real_lock_and_fails(self):
        with self.assertRaisesRegex(RuntimeError, 'disconnected'):
            self.execute('')

    def test_guard_failure_prevents_reset_and_readiness(self):
        with self.assertRaisesRegex(RuntimeError, 'guard failed'):
            self.execute('release\n', RuntimeError('guard failed'))

    def test_missing_scenario_prevents_reset(self):
        with self.assertRaisesRegex(RuntimeError, 'not delivered'):
            self.execute('release\n', missing=True)


class CoordinatorTests(unittest.TestCase):
    def test_cli_imports_do_not_create_source_cache(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            for name in ('launcher.py', 'environment.py', 'launcher_processes.py'):
                shutil.copyfile(Path(__file__).with_name(name), base / name)
            clean_env = dict(os.environ)
            clean_env.pop('PYTHONDONTWRITEBYTECODE', None)
            for script in ('launcher.py', 'environment.py'):
                result = subprocess.run([sys.executable, str(base / script), '--help'],
                                        capture_output=True, text=True, env=clean_env)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((base / '__pycache__').exists())

    def test_leaked_worker_ack_prevents_next_scenario(self):
        helper = Mock()
        with patch.object(launcher, 'read_record', return_value=dict(kind='launcher-clean', leftovers=1)):
            with self.assertRaisesRegex(RuntimeError, 'left worker processes'):
                launcher.clean_workers(helper)

    def test_dead_helper_recovery_failure_keeps_original_error(self):
        helper = Mock()
        helper.poll.return_value = 1
        helper.returncode = 1
        with patch.object(launcher.subprocess, 'run', side_effect=[None,
                subprocess.CalledProcessError(1, 'fixture')]) as run, \
                patch.object(launcher.subprocess, 'Popen', return_value=helper), \
                patch.object(launcher, 'await_ready'), \
                patch.object(launcher, 'run_scenarios', side_effect=RuntimeError('original error')), \
                contextlib.redirect_stderr(io.StringIO()) as stderr:
            with self.assertRaisesRegex(RuntimeError, 'original error'):
                launcher.coordinate('all')
        self.assertIn('cleanup-launch', run.call_args.args[0])
        self.assertIn('worker recovery failed', stderr.getvalue())

    def real_protocol(self, fail_private=False):
        # Substitute only sudo/auth with a harmless lock holder. Run the real
        # coordinator, readiness protocol and fixture children across processes.
        import shlex
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            for name in launcher.NAMES:
                p = base / 'demos' / name / 'run.sh'
                p.parent.mkdir(parents=True)
                code = ('import os,fcntl,pathlib; '
                        'p=pathlib.Path("order"); '
                        'p.open("a").write("' + name + '\\n"); '
                        'fd=os.open("lease",os.O_RDONLY); '
                        '\ntry: fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)'
                        '\nexcept BlockingIOError: pass'
                        '\nelse: raise AssertionError("lock released during scenario")'
                        '\nraise SystemExit(' + ('7' if fail_private and name == 'private' else '0') + ')')
                p.write_text('exec ' + shlex.quote(sys.executable) + ' -c ' + shlex.quote(code) + '\n')
            holder = ('import fcntl,os,sys,json; '
                      'fd=os.open("lease",os.O_CREAT|os.O_RDWR,0o600); '
                      'fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB); '
                      'print(json.dumps(dict(kind="launcher-ready",uid=os.getuid(),scenario="all")),flush=True); '
                      '\nfor line in sys.stdin:\n if line=="clean\\n": print(json.dumps(dict(kind="launcher-clean",leftovers=0)),flush=True)\n else: assert line=="release\\n"; break')
            popen = subprocess.Popen
            def spawn(argv, **kwargs):
                if argv[0] == 'sudo':
                    self.assertEqual(argv[:3], ['sudo', '-n', '--'])
                    return popen([sys.executable, '-c', holder], **kwargs)
                return popen(argv, **kwargs)
            with patch.object(launcher, 'REPO', base), \
                    patch.object(launcher.subprocess, 'run') as auth, \
                    patch.object(launcher.subprocess, 'Popen', side_effect=spawn):
                if fail_private:
                    with self.assertRaisesRegex(RuntimeError, 'private; exit 7'):
                        launcher.coordinate('all')
                else:
                    self.assertEqual(launcher.coordinate('all'), 0)
                auth.assert_called_once_with(['sudo', '-n', '-v'], check=True)
            fd = os.open(base / 'lease', os.O_RDONLY)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            finally:
                os.close(fd)
            self.assertEqual((base / 'order').read_text().splitlines(),
                             ['private'] if fail_private else list(launcher.NAMES))

    def test_real_protocol_holds_lock_through_all_children(self):
        self.real_protocol()

    def test_real_protocol_releases_lock_after_failed_child_and_stops_all(self):
        self.real_protocol(fail_private=True)

    def test_failed_scenario_stops_all_and_inherits_original_stdio(self):
        helper = Mock()
        helper.poll.return_value = None
        child = Mock()
        child.wait.return_value = 7
        child.poll.return_value = 7
        with patch.object(launcher.subprocess, 'Popen', return_value=child) as popen:
            with self.assertRaisesRegex(RuntimeError, 'private; exit 7'):
                launcher.run_scenarios(launcher.NAMES, helper)
        popen.assert_called_once_with(['bash', str(launcher.REPO / 'demos/private/run.sh')],
                                     cwd=launcher.REPO)

    def test_loss_of_lock_holder_aborts_before_next_scenario(self):
        helper = Mock()
        helper.poll.side_effect = [None, 1]
        child = Mock()
        child.poll.return_value = None
        with patch.object(launcher.subprocess, 'Popen', return_value=child) as popen:
            with self.assertRaisesRegex(RuntimeError, 'during scenario'):
                launcher.run_scenarios(launcher.NAMES, helper)
        child.terminate.assert_not_called()
        child.wait.assert_not_called()
        popen.assert_called_once()

    def test_interrupt_defers_tree_cleanup_to_privileged_holder(self):
        helper = Mock()
        helper.poll.return_value = None
        child = Mock()
        child.poll.return_value = None
        child.wait.side_effect = [KeyboardInterrupt, 0]
        with patch.object(launcher.subprocess, 'Popen', return_value=child):
            with self.assertRaises(KeyboardInterrupt):
                launcher.run_scenarios(launcher.NAMES, helper)
        child.terminate.assert_not_called()
        self.assertEqual(child.wait.call_count, 1)

    def test_auth_failure_never_starts_root_helper(self):
        with patch.object(launcher.os, 'geteuid', return_value=1000), \
                patch.object(launcher.subprocess, 'run',
                    side_effect=subprocess.CalledProcessError(1, ['sudo', '-n', '-v'])), \
                patch.object(launcher.subprocess, 'Popen') as popen:
            with self.assertRaises(subprocess.CalledProcessError):
                launcher.coordinate('all')
        popen.assert_not_called()

    def test_readiness_failure_never_starts_scenarios_and_closes_helper(self):
        helper = Mock()
        helper.returncode = 1
        with patch.object(launcher.os, 'geteuid', return_value=1000), \
                patch.object(launcher.subprocess, 'run'), \
                patch.object(launcher.subprocess, 'Popen') as popen, \
                patch.object(launcher, 'await_ready', side_effect=RuntimeError('not ready')), \
                patch.object(launcher, 'run_scenarios') as scenarios:
            popen.return_value = helper
            with self.assertRaisesRegex(RuntimeError, 'not ready'):
                launcher.coordinate('all')
        scenarios.assert_not_called()
        helper.stdin.close.assert_called_once()

    def test_release_timeout_does_not_replace_original_scenario_failure(self):
        helper = Mock()
        helper.poll.return_value = None
        helper.wait.side_effect = [subprocess.TimeoutExpired('fixture', 10), 0]
        with patch.object(launcher.os, 'geteuid', return_value=1000), \
                patch.object(launcher.subprocess, 'run'), \
                patch.object(launcher.subprocess, 'Popen') as popen, \
                patch.object(launcher, 'await_ready'), \
                patch.object(launcher, 'run_scenarios', side_effect=RuntimeError('original scenario failure')), \
                contextlib.redirect_stderr(io.StringIO()) as errors:
            popen.return_value = helper
            with self.assertRaisesRegex(RuntimeError, 'original scenario failure'):
                launcher.coordinate('all')
        self.assertIn('not killed', errors.getvalue())
        helper.terminate.assert_not_called()
        helper.kill.assert_not_called()

    def test_wrong_uid_in_real_readiness_pipe_is_rejected(self):
        code = 'import json; print(json.dumps(dict(kind="launcher-ready",uid=0,scenario="all")))'
        with subprocess.Popen([sys.executable, '-c', code], stdout=subprocess.PIPE) as helper:
            with self.assertRaisesRegex(RuntimeError, 'Unexpected launcher readiness'):
                launcher.await_ready(helper, 'all', 1000)

    def test_broken_release_pipe_does_not_hide_scenario_error(self):
        helper = Mock()
        helper.stdin.flush.side_effect = BrokenPipeError
        helper.stdin.close.side_effect = BrokenPipeError
        with patch.object(launcher.os, 'geteuid', return_value=1000), \
                patch.object(launcher.subprocess, 'run'), \
                patch.object(launcher.subprocess, 'Popen') as popen, \
                patch.object(launcher, 'await_ready'), \
                patch.object(launcher, 'run_scenarios', side_effect=RuntimeError('scenario error')):
            popen.return_value = helper
            with self.assertRaisesRegex(RuntimeError, 'scenario error'):
                launcher.coordinate('all')

    def test_real_pty_child_keeps_coordinator_identity_and_terminal(self):
        # Harmless fixture shell records identity only; no project scenario runs.
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            path = base / 'demos/private/run.sh'
            path.parent.mkdir(parents=True)
            code = ('import os,json,pathlib; '
                    'pathlib.Path("child.json").write_text(json.dumps('
                    'dict(uid=os.getuid(),gid=os.getgid(),groups=os.getgroups(),'
                    'sid=os.getsid(0),tty=os.ttyname(0))))')
            import shlex
            path.write_text('exec ' + shlex.quote(sys.executable) + ' -c ' + shlex.quote(code) + '\n')
            pid, fd = pty.fork()
            if pid == 0:
                try:
                    os.chdir(base)
                    parent = dict(uid=os.getuid(), gid=os.getgid(), groups=os.getgroups(),
                                  sid=os.getsid(0), tty=os.ttyname(0))
                    launcher.REPO = base
                    helper = Mock()
                    helper.poll.return_value = None
                    with patch.object(launcher, 'clean_workers'):
                        launcher.run_scenarios(('private',), helper)
                    assert json.loads((base / 'child.json').read_text()) == parent
                    os._exit(0)
                except BaseException:
                    os._exit(1)
            try:
                _, status = os.waitpid(pid, 0)
                self.assertEqual(os.waitstatus_to_exitcode(status), 0)
            finally:
                os.close(fd)


if __name__ == '__main__':
    unittest.main()
