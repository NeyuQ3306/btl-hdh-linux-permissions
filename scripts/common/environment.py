"""W2-Q: fixed sandbox, explicit W1 adoption, conservative fixture reset."""
import argparse
import contextlib
import fcntl
import grp
import json
import os
from pathlib import Path
import pwd
import re
import stat
import subprocess
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from launcher_processes import OwnerScope, hold_on_cleanup_failure, ignore_cancellation

BASE = Path('/srv/hdh-permissions-demo')
REPO = Path(__file__).resolve().parents[2]
USERS = ('hdperm_alice', 'hdperm_bob', 'hdperm_outside')
FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def check_ancestor(fd, label):
    s = os.fstat(fd)
    mode = stat.S_IMODE(s.st_mode)
    require(s.st_uid == 0 and not mode & 0o022, 'Unsafe ancestor: ' + label)
    require(mode & 0o001, 'Ancestor lacks traversal for demo users: ' + label)


def mount_id(fd):
    # Linux mount IDs distinguish same-device bind mounts as well as tmpfs.
    for line in Path(f'/proc/self/fdinfo/{fd}').read_text().splitlines():
        if line.startswith('mnt_id:'):
            return int(line.split()[1])
    raise RuntimeError('Cannot verify mount identity; refusing reset')


def same_mount(fd, parent):
    require(os.fstat(fd).st_dev == os.fstat(parent).st_dev
            and mount_id(fd) == mount_id(parent), 'Mountpoint/different filesystem refused')


def directory(path):
    fd = os.open('/', FLAGS)
    try:
        check_ancestor(fd, '/')
        for part in path.parts[1:]:
            child = os.open(part, FLAGS, dir_fd=fd)
            os.close(fd)
            fd = child
            check_ancestor(fd, part)
        return fd
    except BaseException:
        os.close(fd)
        raise


@contextlib.contextmanager
def lock(path=BASE):
    fd = directory(path)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield fd
    finally:
        os.close(fd)


def regular(fd, name):
    f = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    try:
        same_mount(f, fd)
        s = os.fstat(f)
        require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, 'Unsafe file: ' + name)
        data = os.read(f, 8193)
        require(len(data) <= 8192, 'Oversized file: ' + name)
        return s, data
    finally:
        os.close(f)


def validate(fd):
    s = os.fstat(fd)
    require((s.st_uid, s.st_gid, stat.S_IMODE(s.st_mode)) == (0, 0, 0o755), 'Unsafe base')
    s, data = regular(fd, '.hdperm-manifest')
    require((s.st_uid, s.st_gid, stat.S_IMODE(s.st_mode)) == (0, 0, 0o600), 'Unsafe manifest')
    team = grp.getgrnam('hdperm_team').gr_gid
    require(team != 0, 'Root team refused')
    expected = ['hdh-permissions-demo:manual-v1', f'group hdperm_team {team}']
    accounts = {}
    for name in USERS:
        p = pwd.getpwnam(name)
        groups = os.getgrouplist(name, p.pw_gid)
        require(p.pw_uid > 0 and p.pw_gid > 0 and p.pw_shell == '/usr/sbin/nologin', 'Unsafe actor')
        require((team in groups) == (name != 'hdperm_outside'), 'Wrong team membership')
        forbidden = {grp.getgrnam(g).gr_gid for g in ('root', 'sudo', 'admin', 'wheel')
                     if any(x.gr_name == g for x in grp.getgrall())}
        require(not forbidden.intersection(groups), 'Privileged actor')
        status = subprocess.check_output(['passwd', '-S', name], text=True).split()
        require(status[1] == 'L', 'Unlocked actor')
        pcy = subprocess.run(['sudo', '-n', '-l', '-U', name], capture_output=True, text=True,
                             env={**os.environ, 'LC_ALL': 'C'})
        require(pcy.returncode in (0, 1) and re.fullmatch(
            rf'User {re.escape(name)} is not allowed to run sudo on [^\s]+\.',
            (pcy.stdout + pcy.stderr).strip()), 'Unexpected sudo policy: ' + name)
        expected.append(f'user {name} {p.pw_uid} {p.pw_gid}')
        accounts[name] = (p.pw_uid, p.pw_gid)
    require(len({x[0] for x in accounts.values()}) == 3, 'Duplicate UID')
    expected.append('complete')
    require(data.decode().splitlines() == expected, 'Manifest mismatch or incomplete setup')
    fs = subprocess.check_output(['findmnt', '-n', '-o', 'FSTYPE', '-T', str(BASE)], text=True).strip()
    require(fs in ('ext4', 'xfs', 'btrfs'), 'Use Linux VM filesystem')
    for name, gid, modes in [('private', 0, (0o755,)), ('project', team, (0o2770,)),
                             ('shared', team, (0o770, 0o1770))]:
        d = os.open(name, FLAGS, dir_fd=fd)
        try:
            same_mount(d, fd)
            s = os.fstat(d)
            require(s.st_uid == 0 and s.st_gid == gid and stat.S_IMODE(s.st_mode) in modes
                    and s.st_dev == os.fstat(fd).st_dev, 'Unsafe scenario directory: ' + name)
        finally:
            os.close(d)
    for name in USERS:
        for path in (BASE, BASE / 'private'):
            require(subprocess.run(['sudo', '-n', '-u', name, '--', 'test', '-x', str(path)]).returncode == 0,
                    'Demo actor cannot traverse: ' + name + ' ' + str(path))
    return team, accounts


def specs(team, accounts):
    a, ag = accounts['hdperm_alice']
    b, bg = accounts['hdperm_bob']
    # Exact inventories only; scenario owners must extend this contract before new fixtures.
    return {
        'private/secret.txt': (a, (ag, team), (0o600, 0o640),
                               (b'', b'Du lieu bi mat cua Alice\n')),
        'project/report.txt': (a, (team,), (0o660,),
                               (b'Bao cao cua nhom\n', b'Bao cao cua nhom\nBob da cap nhat\n')),
        'project/bob-new.txt': (b, (team,), (0o664,), (b'Tep moi cua Bob\n',)),
        'project/bob-umask0022.txt': (b, (team,), (0o644,), (b'Tep doi chieu\n',)),
        'shared/alice.txt': (a, (ag, team), (0o644, 0o664),
                             (b'Alice fixture v1\n', b'Alice fixture v1\nBob can write with file permission\n')),
        'shared/alice-renamed.txt': (a, (ag, team), (0o644, 0o664), (b'Alice fixture v1\n',)),
        'shared/bob.txt': (b, (bg, team), (0o644,), (b'Bob own file\n',)),
        'shared/bob-renamed.txt': (b, (bg, team), (0o644,), (b'Bob own file\n',)),
        'shared/traversal/readme.txt': (a, (ag, team), (0o644,), (b'D01: readable file\n',)),
    }


def reset(fd, team, accounts):
    """Validate ALL inventories before writes. Preserve logs; never remove accounts."""
    handles = {}
    original_modes = {}
    try:
        for name in ('private', 'project', 'shared'):
            handles[name] = os.open(name, FLAGS, dir_fd=fd)
            same_mount(handles[name], fd)
        fcntl.flock(handles['shared'], fcntl.LOCK_EX | fcntl.LOCK_NB)
        # Block ordinary demo actors while checking and restoring fixtures.
        for name, d in handles.items():
            original_modes[name] = stat.S_IMODE(os.fstat(d).st_mode)
            os.fchmod(d, 0o700)
        if 'traversal' in os.listdir(handles['shared']):
            d = os.open('traversal', FLAGS, dir_fd=handles['shared'])
            handles['shared/traversal'] = d
            same_mount(d, handles['shared'])
            s = os.fstat(d)
            require((s.st_uid, s.st_gid) == (0, team) and stat.S_IMODE(s.st_mode) in (0o760, 0o770)
                    and s.st_dev == os.fstat(fd).st_dev, 'Unsafe traversal')
        catalog = specs(team, accounts)
        found = []
        for folder, d in handles.items():
            for name in os.listdir(d):
                if folder == 'shared' and name == 'traversal':
                    continue
                path = folder + '/' + name
                require(path in catalog, 'Unknown data; preserved: ' + path)
                s, content = regular(d, name)
                uid, gids, modes, contents = catalog[path]
                require(s.st_uid == uid and s.st_gid in gids and stat.S_IMODE(s.st_mode) in modes
                        and content in contents, 'Unrecognized data; preserved: ' + path)
                found.append((d, name))
        # All checks passed. No recursive deletion and no writes outside these descriptors.
        for d, name in found:
            os.unlink(name, dir_fd=d)
        os.fchmod(handles['project'], 0o2770)
        os.fchmod(handles['shared'], 0o770)
        if 'shared/traversal' in handles:
            os.fchmod(handles['shared/traversal'], 0o770)
        original_modes = {}  # Successful baseline: fixture names absent for manual/run preparation.
        os.fchmod(handles['private'], 0o755)
        print('Baseline restored; fixture names absent; logs/accounts unchanged')
    finally:
        for name, mode in original_modes.items():
            os.fchmod(handles[name], mode)
        for d in handles.values():
            os.close(d)


def setup(adopt):
    with lock(Path('/srv')):
        if os.path.lexists(BASE):
            require(adopt, 'Existing sandbox: use setup.sh --adopt-w1 after reading contract')
            with lock() as fd:
                validate(fd)
            print('Existing manual-v1 environment validated; no account or fixture changed')
        else:
            # Reuse reviewed W1 collision checks and creation, preserving marker format.
            text = (REPO / 'scripts/common/week1-setup.md').read_text()
            block = re.search(r"sudo bash <<'ROOT'\n(.*?)\nROOT", text, re.S).group(1)
            subprocess.run(['bash', '-c', block], check=True)
            with lock() as fd:
                validate(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['setup', 'reset', 'verify', 'launch', 'cleanup-launch'])
    parser.add_argument('--adopt-w1', action='store_true')
    parser.add_argument('--coordinator-pid', type=int)
    parser.add_argument('--coordinator-start', type=int)
    parser.add_argument('scenario', nargs='?', choices=['private', 'group-share', 'shared-dir', 'all'])
    args = parser.parse_args()
    require(os.geteuid() == 0, 'Use sudo bash scripts/' + args.command + '.sh')
    if args.command == 'setup':
        setup(args.adopt_w1)
    elif args.command == 'cleanup-launch':
        # Recovery after a lock helper has died: only this coordinator's process
        # subtree is touched, never sandbox files or another launcher's workers.
        require(not args.adopt_w1 and args.coordinator_pid is not None
                and args.coordinator_start is not None, 'Coordinator identity required')
        uid = int(os.environ.get('SUDO_UID', '0'))
        require(uid > 0, 'Normal coordinator required')
        with ignore_cancellation():
            OwnerScope(args.coordinator_pid, args.coordinator_start, uid).cleanup()
    else:
        require(not args.adopt_w1, '--adopt-w1 is only for setup')
        with lock() as fd:
            team, accounts = validate(fd)
            if args.command == 'reset':
                reset(fd, team, accounts)
            elif args.command == 'launch':
                require(args.scenario is not None, 'Scenario required')
                uid = int(os.environ.get('SUDO_UID', '0'))
                require(uid > 0, 'Launch from a normal coordinator using sudo')
                user = pwd.getpwuid(uid).pw_name
                require(user not in USERS, 'Demo account cannot coordinate')
                require(args.coordinator_pid is not None and args.coordinator_start is not None,
                        'Coordinator process identity required')
                scope = OwnerScope(args.coordinator_pid, args.coordinator_start, uid)
                names = ['private', 'group-share', 'shared-dir'] if args.scenario == 'all' else [args.scenario]
                paths = [REPO / 'demos' / name / 'run.sh' for name in names]
                require(all(p.is_file() and not p.is_symlink() for p in paths),
                        'Scenario run.sh not delivered yet; no reset performed')
                with ignore_cancellation():
                    with contextlib.redirect_stdout(sys.stderr):
                        reset(fd, team, accounts)
                    # The original coordinator runs scenarios on its own TTY.
                    # Keep this root-owned lock until it explicitly releases us.
                    print(json.dumps(dict(kind='launcher-ready', uid=uid,
                                          scenario=args.scenario)), flush=True)
                    try:
                        while True:
                            request = sys.stdin.readline(32)
                            require(request in ('clean\n', 'release\n'),
                                    'Coordinator disconnected or sent invalid request')
                            found = hold_on_cleanup_failure(scope)
                            if request == 'release\n':
                                break
                            print(json.dumps(dict(kind='launcher-clean', leftovers=found)), flush=True)
                    finally:
                        hold_on_cleanup_failure(scope)
            else:
                print('Environment verified (not scenario PASS)')


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, KeyError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
