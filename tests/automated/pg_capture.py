"""Read-only root snapshot for named actors and fixed P/G/shared environment.

Called by the normal coordinator via sudo; emits JSON only, never changes fixtures.
"""
import grp
import hashlib
import json
import os
from pathlib import Path
import pwd
import stat

BASE = Path('/srv/hdh-permissions-demo')


def capture():
    if os.geteuid() != 0:
        raise ValueError('read-only anchor capture requires root')
    result = {'accounts': {}, 'team': grp.getgrnam('hdperm_team').gr_gid, 'directories': {}, 'shared_files': {}}
    for name in ('hdperm_alice', 'hdperm_bob', 'hdperm_outside'):
        p = pwd.getpwnam(name)
        result['accounts'][name] = dict(uid=p.pw_uid, gid=p.pw_gid,
                                        groups=sorted(os.getgrouplist(name, p.pw_gid)), shell=p.pw_shell)
    for name, path in [('base', BASE), ('private', BASE/'private'), ('project', BASE/'project'),
                       ('shared', BASE/'shared')]:
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            s = os.fstat(fd)
            result['directories'][name] = dict(uid=s.st_uid, gid=s.st_gid, mode=oct(stat.S_IMODE(s.st_mode)),
                                                inode=s.st_ino, device=s.st_dev)
        finally:
            os.close(fd)
    for relative in ('.hdperm-manifest', 'shared/alice.txt', 'shared/alice-renamed.txt',
                     'shared/bob.txt', 'shared/bob-renamed.txt', 'shared/traversal/readme.txt'):
        try:
            fd = os.open(BASE/relative, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except FileNotFoundError:
            result['shared_files'][relative] = None
            continue
        try:
            s = os.fstat(fd)
            if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1:
                raise ValueError('unsafe anchor file: ' + relative)
            data = os.read(fd, 8193)
            if len(data) > 8192:
                raise ValueError('oversized anchor file')
            result['shared_files'][relative] = dict(uid=s.st_uid, gid=s.st_gid, mode=oct(stat.S_IMODE(s.st_mode)),
                                                    inode=s.st_ino, device=s.st_dev, sha256=hashlib.sha256(data).hexdigest())
            if relative == '.hdperm-manifest':
                result['manifest'] = data.decode()
        finally:
            os.close(fd)
    expected = ['hdh-permissions-demo:manual-v1', f"group hdperm_team {result['team']}"]
    for name, p in result['accounts'].items():
        expected.append(f"user {name} {p['uid']} {p['gid']}")
        if p['uid'] <= 0 or p['gid'] <= 0 or p['shell'] != '/usr/sbin/nologin':
            raise ValueError('unsafe named actor')
        if (result['team'] in p['groups']) != (name != 'hdperm_outside'):
            raise ValueError('wrong named team membership')
    if result['manifest'].splitlines() != expected + ['complete']:
        raise ValueError('manifest identity mismatch')
    return result


if __name__ == '__main__':
    print(json.dumps(capture(), sort_keys=True))
