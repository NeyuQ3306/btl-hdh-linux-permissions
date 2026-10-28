"""Read-only root capture. No scenario imports and no fixture writes."""
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pg_capture import capture


def inventory(root):
    result = {}
    pending = [Path(root)]
    while pending:
        path = pending.pop()
        s = path.lstat()
        row = dict(uid=s.st_uid, gid=s.st_gid, mode=oct(stat.S_IMODE(s.st_mode)),
                   inode=s.st_ino, device=s.st_dev, nlink=s.st_nlink)
        if stat.S_ISDIR(s.st_mode):
            pending.extend(sorted(path.iterdir()))
            row['kind'] = 'directory'
        elif stat.S_ISREG(s.st_mode):
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            try:
                actual = os.fstat(fd)
                if (actual.st_ino, actual.st_dev) != (s.st_ino, s.st_dev) or actual.st_nlink != 1:
                    raise ValueError('Snapshot file changed or linked: ' + str(path))
                data = os.read(fd, 8193)
                if len(data) > 8192:
                    raise ValueError('Oversized fixture')
                row.update(kind='file', sha256=hashlib.sha256(data).hexdigest())
            finally:
                os.close(fd)
        else:
            raise ValueError('Symlink or special file in snapshot: ' + str(path))
        result[str(path)] = row
        if len(result) > 100:
            raise ValueError('Unexpected sandbox inventory size')
    return result


def snapshot(sentinel):
    if os.geteuid() != 0:
        raise ValueError('Root read-only capture required')
    return dict(anchor=capture(), sandbox=inventory('/srv/hdh-permissions-demo'),
                account_hashes={str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in map(Path, ('/etc/passwd', '/etc/group', '/etc/shadow', '/etc/gshadow'))},
                sentinel=inventory(sentinel))


if __name__ == '__main__':
    print(json.dumps(snapshot(sys.argv[1]), sort_keys=True))
