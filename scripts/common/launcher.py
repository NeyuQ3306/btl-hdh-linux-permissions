"""Run scenarios as the original coordinator while a root helper holds the lock."""
import argparse
import json
import os
from pathlib import Path
import selectors
import subprocess
import sys
import time
sys.dont_write_bytecode = True
from launcher_processes import descendant_reaper, ignore_cancellation, process, reap_finished

REPO = Path(__file__).resolve().parents[2]
NAMES = ('private', 'group-share', 'shared-dir')


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def read_record(helper, phase='readiness'):
    data = b''
    deadline = time.monotonic() + 30
    with selectors.DefaultSelector() as selector:
        selector.register(helper.stdout, selectors.EVENT_READ)
        while not data.endswith(b'\n'):
            remaining = deadline - time.monotonic()
            require(remaining > 0 and selector.select(remaining), 'Launcher ' + phase + ' timed out')
            chunk = os.read(helper.stdout.fileno(), 1)
            require(chunk, 'Launcher helper disconnected during ' + phase)
            data += chunk
            require(len(data) <= 4096, 'Oversized launcher readiness')
    return json.loads(data)


def await_ready(helper, scenario, uid):
    require(read_record(helper) == dict(kind='launcher-ready', uid=uid, scenario=scenario),
            'Unexpected launcher readiness')
    require(helper.poll() is None, 'Launcher lock helper exited')


def clean_workers(helper):
    helper.stdin.write(b'clean\n')
    helper.stdin.flush()
    record = read_record(helper, 'worker cleanup')
    require(record == dict(kind='launcher-clean', leftovers=0),
            'Scenario left worker processes; stopped before next scenario')


def run_scenarios(names, helper):
    for name in names:
        require(helper.poll() is None, 'Launcher lock helper exited')
        # Inherit UID/groups/session/TTY/stdio. No sudo-to-coordinator hop.
        child = subprocess.Popen(['bash', str(REPO / 'demos' / name / 'run.sh')], cwd=REPO)
        while True:
            require(helper.poll() is None, 'Launcher lock helper exited during scenario')
            try:
                code = child.wait(timeout=0.1)
                break
            except subprocess.TimeoutExpired:
                pass
        require(code == 0, 'Scenario failed: ' + name + '; exit ' + str(code))
        clean_workers(helper)


def coordinate(scenario):
    require(os.geteuid() != 0, 'Run as the normal coordinator, without sudo')
    # Authentication must already exist in this Terminal; never prompt in pipes.
    subprocess.run(['sudo', '-n', '-v'], check=True)
    argv = ['sudo', '-n', '--', 'env', 'PATH=/usr/sbin:/usr/bin:/sbin:/bin',
            'LC_ALL=C', sys.executable, str(REPO / 'scripts/common/environment.py'),
            'launch', scenario, '--coordinator-pid', str(os.getpid()),
            '--coordinator-start', str(process(os.getpid())['start'])]
    with descendant_reaper():
        helper = subprocess.Popen(argv, cwd=REPO, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        failure = None
        started = False
        try:
            await_ready(helper, scenario, os.getuid())
            started = True
            run_scenarios(NAMES if scenario == 'all' else (scenario,), helper)
        except BaseException as exc:
            failure = exc
            raise
        finally:
            with ignore_cancellation():
                # Root helper cleans the complete owned tree before unlocking.
                try:
                    helper.stdin.write(b'release\n')
                    helper.stdin.flush()
                except BrokenPipeError:
                    pass
                finally:
                    try:
                        helper.stdin.close()
                    except BrokenPipeError:
                        pass
                try:
                    helper.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    # Never kill a holder which may be protecting live workers.
                    print('MANUAL ACTION REQUIRED: lock helper still alive; not killed',
                          file=sys.stderr)
                    if failure is None:
                        raise RuntimeError('Launcher lock helper did not release')
                finally:
                    helper.stdout.close()
                    if started and helper.poll() is not None and helper.returncode != 0:
                        recovery = argv[:]
                        recovery[recovery.index('launch')] = 'cleanup-launch'
                        try:
                            subprocess.run(recovery, cwd=REPO, check=True, timeout=15)
                        except (OSError, subprocess.SubprocessError) as exc:
                            print('MANUAL ACTION REQUIRED: worker recovery failed:', exc,
                                  file=sys.stderr)
                    reap_finished()
        require(helper.returncode == 0, 'Launcher lock helper failed')
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenario', choices=(*NAMES, 'all'))
    return coordinate(parser.parse_args().scenario)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print('Launcher interrupted; no further scenario started', file=sys.stderr)
        sys.exit(130)
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
