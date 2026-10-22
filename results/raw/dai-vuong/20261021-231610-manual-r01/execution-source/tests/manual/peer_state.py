#!/usr/bin/env python3
"""Read-only snapshots of fixed paths used by the handed-off W1 manuals."""
import hashlib
import json
import os
import stat
import sys

PATHS = ('', 'private', 'private/secret.txt', 'project', 'project/report.txt',
         'project/bob-new.txt', 'project/bob-umask0022.txt', 'shared',
         'shared/traversal', 'shared/traversal/readme.txt', 'shared/alice.txt',
         'shared/alice-renamed.txt', 'shared/bob.txt', 'shared/bob-renamed.txt')


def inspect(relative):
    parts = ('srv/hdh-permissions-demo/' + relative).rstrip('/').split('/')
    fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY)
    try:
        for index, part in enumerate(parts):
            flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            if index < len(parts) - 1:
                flags |= os.O_DIRECTORY
            child = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        info = os.fstat(fd)
        result = dict(exists=True, uid=info.st_uid, gid=info.st_gid,
                      mode=f'{stat.S_IMODE(info.st_mode):04o}', inode=info.st_ino,
                      nlink=info.st_nlink)
        if stat.S_ISREG(info.st_mode):
            if info.st_nlink != 1 or info.st_size > 4096:
                raise ValueError('Unsafe/large fixture: ' + relative)
            data = os.read(fd, 4097)
            result.update(sha256=hashlib.sha256(data).hexdigest(),
                          content=data.decode('utf-8', 'replace'))
        elif not stat.S_ISDIR(info.st_mode):
            raise ValueError('Unexpected fixture type: ' + relative)
        return result
    except FileNotFoundError:
        return dict(exists=False)
    finally:
        os.close(fd)


if __name__ == '__main__':
    try:
        if os.geteuid() != 0:
            raise ValueError('Snapshot requires sudo; test operations must use demo users')
        print(json.dumps({name: inspect(name) for name in PATHS}, ensure_ascii=False, indent=2))
    except (OSError, ValueError) as exc:
        print('Snapshot error: ' + str(exc), file=sys.stderr)
        sys.exit(2)
