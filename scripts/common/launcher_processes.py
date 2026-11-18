"""Linux process ownership and cleanup for the launcher lock protocol."""
import contextlib
import ctypes
import os
from pathlib import Path
import signal
import sys
import time


def process(pid):
    # comm may contain spaces or parentheses; fields begin after its last ')'.
    fields = Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()
    return dict(pid=pid, ppid=int(fields[1]), state=fields[0], start=int(fields[19]))


@contextlib.contextmanager
def descendant_reaper():
    # Orphaned sudo/worker descendants must remain children of the coordinator,
    # so the root helper can still identify them after a scenario has exited.
    if not hasattr(os, 'pidfd_open') or not hasattr(signal, 'pidfd_send_signal'):
        raise RuntimeError('Launcher requires Linux pidfd signal support')
    probe = os.pidfd_open(os.getpid())
    os.close(probe)
    libc = ctypes.CDLL(None, use_errno=True)
    old = ctypes.c_int()
    if libc.prctl(37, ctypes.byref(old), 0, 0, 0) or libc.prctl(36, 1, 0, 0, 0):
        raise OSError(ctypes.get_errno(), 'Cannot enable launcher descendant reaper')
    term = signal.getsignal(signal.SIGTERM)
    def interrupt(signum, frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, interrupt)
    try:
        yield
    finally:
        signal.signal(signal.SIGTERM, term)
        libc.prctl(36, old.value, 0, 0, 0)


@contextlib.contextmanager
def ignore_cancellation():
    old = {s: signal.signal(s, signal.SIG_IGN) for s in (signal.SIGINT, signal.SIGTERM)}
    try:
        yield
    finally:
        for sig, handler in old.items():
            signal.signal(sig, handler)


def reap_finished():
    while True:
        try:
            pid, _ = os.waitpid(-1, os.WNOHANG)
        except ChildProcessError:
            return
        if pid == 0:
            return


class OwnerScope:
    def __init__(self, owner, start, uid, helper=None):
        self.owner, self.start = owner, start
        self.helper = os.getpid() if helper is None else helper
        if process(owner)['start'] != start or Path(f'/proc/{owner}').stat().st_uid != uid:
            raise RuntimeError('Coordinator identity changed')
        # Only the actual coordinator ancestor can authorize this helper.
        pid = self.helper
        while pid != owner:
            parent = process(pid)['ppid']
            if parent <= 1:
                raise RuntimeError('Coordinator is not a helper ancestor')
            self.helper_branch = pid
            pid = parent

    def targets(self, attempt=0):
        if process(self.owner)['start'] != self.start:
            raise RuntimeError('Coordinator identity changed during cleanup')
        table = {}
        for path in Path('/proc').iterdir():
            if path.name.isdigit():
                try:
                    row = process(int(path.name))
                except (FileNotFoundError, ProcessLookupError):
                    continue
                table[row['pid']] = row
        children = {int(p) for p in Path(
            f'/proc/{self.owner}/task/{self.owner}/children').read_text().split()}
        scanned = {p for p, r in table.items() if r['ppid'] == self.owner}
        if children != scanned:
            # An orphan may have been adopted during /proc enumeration. Do not
            # mistake a missing intermediate parent for an empty worker tree.
            if attempt >= 10:
                raise RuntimeError('Coordinator children changed during cleanup scan')
            time.sleep(0.01)
            return self.targets(attempt + 1)
        descendants = {self.owner}
        # Recompute the helper branch: sudo monitors may themselves have exited
        # and been reparented to the coordinator subreaper.
        excluded = {self.helper}
        pid = self.helper
        while pid in table and table[pid]['ppid'] != self.owner:
            pid = table[pid]['ppid']
            if pid <= 1:
                raise RuntimeError('Helper is no longer owned by coordinator')
            excluded.add(pid)
        while True:
            new = {p for p, r in table.items() if r['ppid'] in descendants}
            skip = {p for p, r in table.items() if r['ppid'] in excluded}
            if new <= descendants and skip <= excluded:
                break
            descendants |= new
            excluded |= skip
        return [r for p, r in table.items() if p in descendants - excluded - {self.owner}
                and r['state'] not in ('Z', 'X')]

    def send(self, row, sig):
        try:
            fd = os.pidfd_open(row['pid'])
        except ProcessLookupError:
            return
        try:
            # Pin identity before sending a privileged signal; never hit a reused PID.
            if process(row['pid'])['start'] == row['start']:
                signal.pidfd_send_signal(fd, sig)
        except (FileNotFoundError, ProcessLookupError):
            pass
        finally:
            os.close(fd)

    def cleanup(self):
        found = len(self.targets())
        for sig, grace in ((signal.SIGINT, 1), (signal.SIGTERM, 2), (signal.SIGKILL, 2)):
            rows = self.targets()
            if not rows:
                return found
            for row in rows:
                self.send(row, sig)
            deadline = time.monotonic() + grace
            while self.targets() and time.monotonic() < deadline:
                time.sleep(0.02)
        # Fail closed: caller must not exit its lock context if workers remain.
        if self.targets():
            raise RuntimeError('Workers remain after SIGKILL; launcher lock must stay held')
        return found


def hold_on_cleanup_failure(scope):
    try:
        return scope.cleanup()
    except Exception as exc:
        print('MANUAL ACTION REQUIRED: retaining launcher lock:', exc,
              file=sys.stderr, flush=True)
        # Do not unlock against an uncertain process tree. Explicit root recovery
        # is required after inspecting workers; coordinator never kills this holder.
        while True:
            time.sleep(60)
