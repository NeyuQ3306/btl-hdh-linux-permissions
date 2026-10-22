#!/usr/bin/env python3
"""Prepare only fixed W1 test fixtures in an existing, marked demo sandbox."""
import grp
import hashlib
import json
import os
import pwd
import stat
import sys

BASE = '/srv/hdh-permissions-demo'
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
FILE_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
FILES = {
    'private': ('secret.txt',),
    'project': ('report.txt', 'w1-created.txt'),
    'shared': ('w1-alice.txt', 'w1-renamed.txt', 'w1-bob.txt'),
    'traversal': ('probe.txt',),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_dir(fd, uid, gid=None, modes=None):
    info = os.fstat(fd)
    require(info.st_uid == uid, 'Unexpected directory owner')
    if gid is not None:
        require(info.st_gid == gid, 'Unexpected directory group')
    if modes:
        require(stat.S_IMODE(info.st_mode) in modes, 'Unexpected directory mode')
    return info


def read_file(fd, name):
    item = os.open(name, FILE_FLAGS, dir_fd=fd)
    try:
        info = os.fstat(item)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, 'Unsafe fixture file')
        require(info.st_size <= 4096, 'Unexpectedly large fixture')
        data = os.read(item, 4097)
        return info, data
    finally:
        os.close(item)


def remove(fd, name, uid):
    try:
        info, _ = read_file(fd, name)
    except FileNotFoundError:
        return
    require(info.st_uid == uid, 'Unexpected fixture owner')
    os.unlink(name, dir_fd=fd)  # Fixed entry only; never recursive or a followed link.


def seed(fd, name, uid, gid, mode, data):
    remove(fd, name, uid)
    item = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=fd)
    try:
        os.fchown(item, uid, gid)
        os.fchmod(item, mode)
        os.write(item, data.encode())
    finally:
        os.close(item)


def describe(fd, name=None):
    if name is None:
        info, data = os.fstat(fd), None
    else:
        try:
            info, data = read_file(fd, name)
        except FileNotFoundError:
            return {'exists': False}
    result = dict(exists=True, uid=info.st_uid, gid=info.st_gid,
                  mode=f'{stat.S_IMODE(info.st_mode):04o}', inode=info.st_ino,
                  nlink=info.st_nlink)
    if data is not None:
        result.update(sha256=hashlib.sha256(data).hexdigest(), content=data.decode('utf-8', 'replace'))
    return result


def main():
    require(os.geteuid() == 0, 'Use sudo for fixture preparation/state only')
    require(sys.argv[1] in ('prepare', 'state'), 'Unknown operation')
    choice = sys.argv[2] if len(sys.argv) == 3 else None
    choices = ('private600', 'private640', 'group', 'traversal', 'traverse-on',
               'shared770', 'shared1770', 'own')
    require((sys.argv[1] == 'state' and choice is None) or choice in choices, 'Unknown fixture')
    # No user/group creation. Validate the existing W1-Q manifest and identities.
    srv = os.open('/srv', DIR_FLAGS)
    info = check_dir(srv, 0)
    require(stat.S_IMODE(info.st_mode) & 0o022 == 0, 'Writable /srv')
    require(info.st_mode & 0o001, '/srv traversal missing')
    base = os.open('hdh-permissions-demo', DIR_FLAGS, dir_fd=srv)
    check_dir(base, 0, 0, (0o755,))
    marker, data = read_file(base, '.hdperm-manifest')
    require((marker.st_uid, marker.st_gid, stat.S_IMODE(marker.st_mode)) == (0, 0, 0o600), 'Unsafe fixture/environment')
    team = grp.getgrnam('hdperm_team').gr_gid
    users = {name: pwd.getpwnam('hdperm_' + name) for name in ('alice', 'bob', 'outside')}
    expected = ['hdh-permissions-demo:manual-v1', f'group hdperm_team {team}']
    for name, user in users.items():
        require(user.pw_uid != 0 and user.pw_shell == '/usr/sbin/nologin', 'Unsafe fixture/environment')
        membership = os.getgrouplist(user.pw_name, user.pw_gid)
        require((team in membership) == (name != 'outside'), 'Wrong team membership')
        expected.append(f'user {user.pw_name} {user.pw_uid} {user.pw_gid}')
    require(data.decode().splitlines() == expected + ['complete'], 'Manifest mismatch')
    dirs = {}
    for name, gid, modes in (('private', 0, (0o755,)), ('project', team, (0o2770,)),
                              ('shared', team, (0o770, 0o1770))):
        fd = os.open(name, DIR_FLAGS, dir_fd=base)
        check_dir(fd, 0, gid, modes)
        dirs[name] = fd
    alice, bob = users['alice'].pw_uid, users['bob'].pw_uid
    if choice in ('private600', 'private640'):
        seed(dirs['private'], 'secret.txt', alice, team,
             0o600 if choice == 'private600' else 0o640, 'w1-secret\n')
    elif choice == 'group':
        seed(dirs['project'], 'report.txt', alice, team, 0o660, 'w1-report\n')
        remove(dirs['project'], 'w1-created.txt', bob)
    elif choice in ('shared770', 'shared1770', 'own'):
        os.fchmod(dirs['shared'], 0o770 if choice == 'shared770' else 0o1770)
        for name, uid in (('w1-alice.txt', alice), ('w1-renamed.txt', alice), ('w1-bob.txt', bob)):
            remove(dirs['shared'], name, uid)
        if choice != 'own':
            seed(dirs['shared'], 'w1-alice.txt', alice, team, 0o644, 'w1-alice\n')
    traversal = None
    try:
        traversal = os.open('w1-traversal', DIR_FLAGS, dir_fd=dirs['private'])
    except FileNotFoundError:
        if choice in ('traversal', 'traverse-on'):
            os.mkdir('w1-traversal', 0o755, dir_fd=dirs['private'])
            traversal = os.open('w1-traversal', DIR_FLAGS, dir_fd=dirs['private'])
            os.fchmod(traversal, 0o755)
    if traversal is not None:
        check_dir(traversal, 0, 0, (0o744, 0o755))
        dirs['traversal'] = traversal
    if choice == 'traversal':
        seed(traversal, 'probe.txt', 0, 0, 0o644, 'w1-probe\n')
        os.fchmod(traversal, 0o744)
    elif choice == 'traverse-on':
        os.fchmod(traversal, 0o755)
    states = {BASE: describe(base)}
    states['manifest'] = data.decode()
    for name, fd in dirs.items():
        states[name] = describe(fd)
        for filename in FILES[name]:
            states[f'{name}/{filename}'] = describe(fd, filename)
    print(json.dumps(states, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (AssertionError, KeyError, OSError, ValueError) as exc:
        print(f'Fixture/environment error: {exc}', file=sys.stderr)
        sys.exit(2)
