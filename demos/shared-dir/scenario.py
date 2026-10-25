#!/usr/bin/env python3
"""W2-P shared-dir. Privileged preparation; actual operations use fresh sudo users."""
import argparse
import csv
import datetime
import errno
import fcntl
import grp
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import shlex
import stat
import subprocess
import sys

BASE = Path('/srv/hdh-permissions-demo')
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ALICE = b'Alice fixture v1\n'
README = b'D01: readable file\n'
BOB = b'Bob own file\n'
APPEND = b'Bob can write with file permission\n'
CASES = ('D01', 'D02', 'D03', 'D04')
HEADER = ('case_id', 'actor', 'action', 'expected', 'actual', 'exit_code', 'status', 'evidence_path')
FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC

# Small, fixed operation protocol; errno proves the reason for a denial.
# No shell evaluation, arbitrary commands, user names or arbitrary fixture paths.
ACTOR_CODE = r'''
import errno,json,os,sys
base,op,uid=sys.argv[1:]
record={'op':op,'uid':os.geteuid(),'gid':os.getegid(),'groups':os.getgroups()}
if record['uid']!=int(uid) or record['uid']==0:
    raise SystemExit('actor identity mismatch')
fd=os.open(base+'/shared',os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
try:
    if op=='read':
        t=os.open('traversal',os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
        try:
            f=os.open('readme.txt',os.O_RDONLY|os.O_NOFOLLOW,dir_fd=t)
            try: record['content']=os.read(f,4096).decode()
            finally: os.close(f)
        finally: os.close(t)
    elif op in ('unlink','unlink-again'):
        os.unlink('alice.txt',dir_fd=fd)
    elif op=='rename':
        os.rename('alice.txt','alice-renamed.txt',src_dir_fd=fd,dst_dir_fd=fd)
    elif op=='write':
        f=os.open('alice.txt',os.O_WRONLY|os.O_APPEND|os.O_NOFOLLOW,dir_fd=fd)
        try: os.write(f,b'Bob can write with file permission\n')
        finally: os.close(f)
    elif op=='create-own':
        os.umask(0o022)
        f=os.open('bob.txt',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644,dir_fd=fd)
        try: os.write(f,b'Bob own file\n')
        finally: os.close(f)
    elif op=='rename-own':
        os.rename('bob.txt','bob-renamed.txt',src_dir_fd=fd,dst_dir_fd=fd)
    elif op=='delete-own':
        os.unlink('bob-renamed.txt',dir_fd=fd)
    else: raise ValueError('unknown operation')
    record['errno']=0
except OSError as exc:
    record.update(errno=exc.errno,error=str(exc))
finally:
    os.close(fd)
print(json.dumps(record,sort_keys=True))
sys.exit(0 if record['errno']==0 else 1)
'''


def emit(kind, **data):
    print(json.dumps(dict(kind=kind, **data), ensure_ascii=False), flush=True)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def open_chain(path):
    """Anchor directory descriptors at /; never follow a component symlink."""
    fd = os.open('/', FLAGS)
    try:
        for part in path.parts[1:]:
            child = os.open(part, FLAGS, dir_fd=fd)
            os.close(fd)
            fd = child
            s = os.fstat(fd)
            require(s.st_uid == 0 and not s.st_mode & 0o022,
                    'unsafe writable/non-root ancestor: ' + part)
        return fd
    except BaseException:
        os.close(fd)
        raise


class Scenario:
    def __init__(self):
        self.base_fd = self.shared_fd = self.traversal_fd = None
        self.codes = []
        self.actor_info = {}

    def preflight(self):
        require(os.geteuid() == 0, 'worker requires root preparation')
        self.base_fd = open_chain(BASE)
        root = os.fstat(self.base_fd)
        require(stat.S_IMODE(root.st_mode) == 0o755 and root.st_gid == 0,
                'sandbox must be root:root 0755')
        f = os.open('.hdperm-manifest', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                    dir_fd=self.base_fd)
        try:
            s = os.fstat(f)
            require(stat.S_ISREG(s.st_mode) and s.st_uid == s.st_gid == 0
                    and stat.S_IMODE(s.st_mode) == 0o600 and s.st_nlink == 1,
                    'unsafe W1-Q manifest')
            lines = os.read(f, 8192).decode().splitlines()
        finally:
            os.close(f)
        self.team = grp.getgrnam('hdperm_team').gr_gid
        require(self.team != 0, 'team must not be root group')
        expected = ['hdh-permissions-demo:manual-v1', f'group hdperm_team {self.team}']
        for name in ('hdperm_alice', 'hdperm_bob', 'hdperm_outside'):
            p = pwd.getpwnam(name)
            groups = os.getgrouplist(name, p.pw_gid)
            require(p.pw_uid != 0 and p.pw_shell == '/usr/sbin/nologin', 'unsafe actor ' + name)
            require((self.team in groups) == (name != 'hdperm_outside'), 'wrong team ' + name)
            privileged = [grp.getgrnam(g).gr_gid for g in ('root', 'sudo', 'admin', 'wheel')
                          if self.group_exists(g)]
            require(not set(groups).intersection(privileged), 'privileged actor ' + name)
            lock = subprocess.run(['passwd', '-S', name], capture_output=True, text=True, check=True)
            require(lock.stdout.split()[1] == 'L', 'actor password must be locked')
            policy = subprocess.run(['sudo', '-n', '-l', '-U', name], capture_output=True, text=True)
            text = (policy.stdout + policy.stderr).strip()
            emit('preflight', actor=name, policy=text, exit_code=policy.returncode)
            require(policy.returncode in (0, 1) and re.fullmatch(
                rf'User {re.escape(name)} is not allowed to run sudo on [^\s]+\.', text),
                'sudo policy is not an explicit denial for ' + name)
            self.actor_info[name] = (p.pw_uid, p.pw_gid, groups)
            expected.append(f'user {name} {p.pw_uid} {p.pw_gid}')
        require(len({v[0] for v in self.actor_info.values()}) == 3, 'actors must have distinct UIDs')
        expected.append('complete')
        require(lines == expected, 'manifest/account mismatch; wait for W2-Q adapter if format changed')
        fs = subprocess.check_output(['findmnt', '-n', '-o', 'FSTYPE', '-T', str(BASE)], text=True).strip()
        require(fs in ('ext4', 'xfs', 'btrfs'), 'use Linux VM filesystem, got ' + fs)
        self.shared_fd = os.open('shared', FLAGS, dir_fd=self.base_fd)
        s = os.fstat(self.shared_fd)
        require(s.st_uid == 0 and s.st_gid == self.team
                and stat.S_IMODE(s.st_mode) in (0o770, 0o1770), 'unsafe shared directory')
        fcntl.flock(self.shared_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(os.fstat(self.shared_fd).st_dev == root.st_dev, 'shared must be on sandbox filesystem')
        self.prepare()

    @staticmethod
    def group_exists(name):
        try:
            grp.getgrnam(name)
            return True
        except KeyError:
            return False

    def inspect_file(self, directory, name):
        try:
            s = os.stat(name, dir_fd=directory, follow_symlinks=False)
        except FileNotFoundError:
            return None
        require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, 'unsafe fixture: ' + name)
        f = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        try:
            opened = os.fstat(f)
            require((s.st_dev, s.st_ino) == (opened.st_dev, opened.st_ino), 'fixture changed: ' + name)
            data = os.read(f, 4097)
            require(len(data) <= 4096, 'oversized fixture: ' + name)
            return dict(uid=s.st_uid, gid=s.st_gid, mode=stat.S_IMODE(s.st_mode),
                        inode=s.st_ino, data=data.decode(), sha256=hashlib.sha256(data).hexdigest())
        finally:
            os.close(f)

    def prepare(self):
        """Adopt only exact W1/P fixtures. Refuse unknown data, links and subdirectories."""
        before_mode = stat.S_IMODE(os.fstat(self.shared_fd).st_mode)
        os.fchmod(self.shared_fd, 0o700)
        try:
            names = set(os.listdir(self.shared_fd))
            require(names <= {'traversal', 'alice.txt', 'alice-renamed.txt', 'bob.txt', 'bob-renamed.txt'},
                    'unknown data in shared; refusing reset')
            if 'traversal' in names:
                self.traversal_fd = os.open('traversal', FLAGS, dir_fd=self.shared_fd)
                s = os.fstat(self.traversal_fd)
                require(s.st_dev == os.fstat(self.shared_fd).st_dev, 'traversal mount refused')
                require(s.st_uid == 0 and s.st_gid == self.team
                        and stat.S_IMODE(s.st_mode) in (0o760, 0o770), 'unsafe traversal directory')
                require(set(os.listdir(self.traversal_fd)) <= {'readme.txt'}, 'unknown traversal data')
                self.validate_known(self.traversal_fd, 'readme.txt', 'hdperm_alice', (README,))
            for name in ('alice.txt', 'alice-renamed.txt'):
                self.validate_known(self.shared_fd, name, 'hdperm_alice', (ALICE, ALICE + APPEND))
            for name in ('bob.txt', 'bob-renamed.txt'):
                self.validate_known(self.shared_fd, name, 'hdperm_bob', (BOB,))
            # All validation completed before any fixture deletion/write.
            for name in names - {'traversal'}:
                os.unlink(name, dir_fd=self.shared_fd)
            if self.traversal_fd is None:
                os.mkdir('traversal', 0o770, dir_fd=self.shared_fd)
                self.traversal_fd = os.open('traversal', FLAGS, dir_fd=self.shared_fd)
                os.fchown(self.traversal_fd, 0, self.team)
            os.fchmod(self.traversal_fd, 0o770)
            self.put(self.traversal_fd, 'readme.txt', README)
        finally:
            os.fchmod(self.shared_fd, before_mode)
        os.fchmod(self.shared_fd, 0o770)
        self.snapshot('prepared')

    def validate_known(self, directory, name, actor, contents):
        data = self.inspect_file(directory, name)
        if data is None:
            return
        uid, gid, _ = self.actor_info[actor]
        require(data['uid'] == uid and data['gid'] in (gid, self.team) and data['mode'] in (0o644, 0o664)
                and data['data'].encode() in contents, 'unrecognized fixture: ' + name)

    def put(self, directory, name, data):
        # O_CREAT on an existing Alice file in root's sticky directory can be
        # refused by fs.protected_regular=2, even for root. Never use it to reopen.
        flags = os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        created = False
        try:
            f = os.open(name, flags, dir_fd=directory)
        except FileNotFoundError:
            # A racing entry must fail with EEXIST, never be followed/overwritten.
            f = os.open(name, flags | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=directory)
            created = True
        try:
            s = os.fstat(f)
            require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, 'unsafe write target')
            entry = os.stat(name, dir_fd=directory, follow_symlinks=False)
            require((s.st_dev, s.st_ino) == (entry.st_dev, entry.st_ino), 'write target replaced')
            uid, gid, _ = self.actor_info['hdperm_alice']
            if created:
                require(s.st_uid == 0 and stat.S_IMODE(s.st_mode) == 0o600, 'unsafe created fixture')
            else:
                require(s.st_uid == uid and s.st_gid in (gid, self.team)
                        and stat.S_IMODE(s.st_mode) in (0o644, 0o664), 'unrecognized existing fixture')
            os.ftruncate(f, 0)
            os.write(f, data)
            os.fchown(f, uid, gid)
            os.fchmod(f, 0o644)
        finally:
            os.close(f)

    def actor(self, operation):
        name = 'hdperm_bob'
        uid, gid, groups = self.actor_info[name]
        argv = ['sudo', '-n', '-u', name, '--', 'python3', '-c', ACTOR_CODE,
                str(BASE), operation, str(uid)]
        p = subprocess.run(argv, capture_output=True, text=True, timeout=15)
        emit('command', argv=shlex.join(argv), stdout=p.stdout, stderr=p.stderr, exit_code=p.returncode)
        require(p.returncode in (0, 1), 'actor launch failed')
        record = json.loads(p.stdout)
        require(record['uid'] == uid and record['gid'] == gid and set(record['groups']) == set(groups),
                'fresh process identity/groups mismatch')
        require(p.returncode == (0 if record['errno'] == 0 else 1), 'inconsistent actor return')
        self.codes.append(f'{operation}={p.returncode}/errno:{record["errno"]}')
        return record

    def expect(self, operation, expected_errno=0):
        record = self.actor(operation)
        require(record['errno'] == expected_errno,
                f'{operation}: expected errno {expected_errno}, got {record}')
        return record

    def snapshot(self, label):
        emit('state', label=label, shared_mode=oct(stat.S_IMODE(os.fstat(self.shared_fd).st_mode)),
             traversal_mode=oct(stat.S_IMODE(os.fstat(self.traversal_fd).st_mode)),
             files={n: self.inspect_file(self.shared_fd, n) for n in
                    ('alice.txt', 'alice-renamed.txt', 'bob.txt', 'bob-renamed.txt')},
             readme=self.inspect_file(self.traversal_fd, 'readme.txt'))

    def d01(self):
        self.snapshot('D01-before')
        os.fchmod(self.traversal_fd, 0o760)
        self.snapshot('D01-without-x')
        self.expect('read', errno.EACCES)
        os.fchmod(self.traversal_fd, 0o770)
        r = self.expect('read')
        require(r['content'].encode() == README, 'wrong readme contents')

    def d02(self):
        os.fchmod(self.shared_fd, 0o770)
        self.put(self.shared_fd, 'alice.txt', ALICE)
        self.snapshot('D02-before')
        self.expect('unlink')
        require(self.inspect_file(self.shared_fd, 'alice.txt') is None, 'Alice was not deleted')

    def d03(self):
        self.put(self.shared_fd, 'alice.txt', ALICE)
        os.fchmod(self.shared_fd, 0o1770)
        self.snapshot('D03-before')
        original = self.inspect_file(self.shared_fd, 'alice.txt')
        self.expect('unlink', errno.EPERM)
        self.expect('rename', errno.EPERM)
        require(self.inspect_file(self.shared_fd, 'alice.txt') == original, 'Alice changed on denial')
        require(self.inspect_file(self.shared_fd, 'alice-renamed.txt') is None, 'unexpected rename')
        self.expect('write', errno.EACCES)
        require(self.inspect_file(self.shared_fd, 'alice.txt') == original, 'denied write changed Alice')
        self.snapshot('D03-denied-644')
        f = os.open('alice.txt', os.O_RDONLY | os.O_NOFOLLOW, dir_fd=self.shared_fd)
        try:
            os.fchown(f, self.actor_info['hdperm_alice'][0], self.team)
            os.fchmod(f, 0o664)
            self.expect('write')
            changed = self.inspect_file(self.shared_fd, 'alice.txt')
            require(changed['data'].encode() == ALICE + APPEND, 'allowed append incorrect')
            self.expect('unlink-again', errno.EPERM)
            require(self.inspect_file(self.shared_fd, 'alice.txt') == changed, 'sticky did not preserve written file')
            self.snapshot('D03-write-allowed-664-sticky-still-on')
        finally:
            os.fchmod(f, 0o644)
            os.close(f)
        self.put(self.shared_fd, 'alice.txt', ALICE)
        require(self.inspect_file(self.shared_fd, 'alice.txt')['sha256'] == original['sha256'],
                'failed to restore Alice')

    def d04(self):
        original = self.inspect_file(self.shared_fd, 'alice.txt')
        self.snapshot('D04-before')
        self.expect('create-own')
        data = self.inspect_file(self.shared_fd, 'bob.txt')
        require(data['uid'] == self.actor_info['hdperm_bob'][0] and data['data'].encode() == BOB,
                'wrong Bob owner/content')
        self.snapshot('D04-created')
        self.expect('rename-own')
        require(self.inspect_file(self.shared_fd, 'bob.txt') is None, 'old Bob name exists')
        renamed = self.inspect_file(self.shared_fd, 'bob-renamed.txt')
        require(renamed == data, 'Bob metadata/content changed on rename')
        self.snapshot('D04-renamed-before-delete')
        self.expect('delete-own')
        require(self.inspect_file(self.shared_fd, 'bob-renamed.txt') is None, 'Bob new name exists')
        require(self.inspect_file(self.shared_fd, 'alice.txt') == original, 'D04 changed Alice')

    def run(self):
        try:
            self.preflight()
            for case in CASES:
                self.codes = []
                try:
                    getattr(self, case.lower())()
                    self.snapshot(case + '-after')
                except Exception as exc:
                    emit('result', case_id=case, status='FAIL', actual=str(exc), exit_code=';'.join(self.codes))
                    raise
                emit('result', case_id=case, status='PASS', actual='all errno, identity and file-state assertions passed',
                     exit_code=';'.join(self.codes))
            return 0
        except Exception as exc:
            emit('error', message=str(exc))
            return 1
        finally:
            # Leave visible final sticky state. No rollback of unrecognized data.
            for fd in (self.traversal_fd, self.shared_fd, self.base_fd):
                if fd is not None:
                    os.close(fd)


def coordinate():
    require(os.geteuid() != 0, 'Run bash demos/shared-dir/run.sh as the normal user (no sudo prefix)')
    subprocess.run(['sudo', '-v'], check=True)  # Password prompt before capture.
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    run = ROOT / 'results/raw/the-phong' / (stamp + '-shared-dir-auto-r01')
    run.mkdir(parents=True, exist_ok=False)
    rows = {c: dict(zip(HEADER, (c, 'hdperm_bob', 'shared-dir ' + c,
                  'see demos/shared-dir/W2-HANDOFF.md', '', '', 'NOT_RUN', ''))) for c in CASES}
    metadata = dict(recorded_at=datetime.datetime.now().astimezone().isoformat(),
                    kind='shared-dir-automated-execution', platform=os.uname(), coordinator_uid=os.getuid(),
                    source_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in (Path(__file__), HERE / 'run.sh')})
    try:
        metadata['fs.protected_regular'] = Path('/proc/sys/fs/protected_regular').read_text().strip()
    except OSError as exc:
        metadata['fs.protected_regular'] = dict(read_error=str(exc))
    for key, args in [('git_sha', ['git', 'rev-parse', 'HEAD']),
                      ('git_status', ['git', 'status', '--short']),
                      ('virtualization', ['systemd-detect-virt']),
                      ('filesystem', ['findmnt', '-T', str(BASE)]),
                      ('coordinator', ['id']), ('os_release', ['cat', '/etc/os-release'])]:
        try:
            p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
            metadata[key] = dict(exit_code=p.returncode, stdout=p.stdout, stderr=p.stderr)
        except OSError as exc:
            metadata[key] = dict(exit_code=127, stdout='', stderr=str(exc))
    (run / 'metadata.txt').write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n')
    argv = ['sudo', '-n', '--', 'env', 'PATH=/usr/sbin:/usr/bin:/sbin:/bin', 'LC_ALL=C',
            'python3', str(Path(__file__).resolve()), '--worker']
    outcome = 1
    try:
        with (run / 'terminal.log').open('w') as transcript, (run / 'states.txt').open('w') as states:
            p = subprocess.Popen(argv, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            try:
                for line in p.stdout:
                    print(line, end='')
                    transcript.write(line); transcript.flush()
                    try:
                        event = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if event.get('kind') == 'state':
                        states.write(line); states.flush()
                    if event.get('kind') == 'result' and event.get('case_id') in rows:
                        rows[event['case_id']].update({k: event[k] for k in ('status', 'actual', 'exit_code')})
                        rows[event['case_id']]['evidence_path'] = 'terminal.log'
                outcome = p.wait()
            finally:
                if p.poll() is None:
                    p.terminate(); p.wait()
    finally:
        with (run / 'result.csv').open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=HEADER)
            writer.writeheader(); writer.writerows(rows.values())
        (run / 'notes.md').write_text('W2-P local run; see metadata and transcript.\n'
                                    'Preflight errors leave cases NOT_RUN; a failed executed case is FAIL.\n'
                                    'No week-1 PASS is copied. Preserve this run on failure.\n')
        files = sorted(p for p in run.iterdir() if p.is_file())
        (run / 'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest() + '  ' + p.name + '\n'
                                               for p in files))
    print('Evidence: ' + str(run))
    return 0 if outcome == 0 and all(r['status'] == 'PASS' for r in rows.values()) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        return Scenario().run() if args.worker else coordinate()
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
