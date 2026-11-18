"""W2-V private/group-share: fixed fixtures, fresh actors, real errno/state checks.

Depends on W2-Q scripts/common/environment.py (PR #21). Never creates accounts
or invokes reset. The shared directory flock coordinates with Q reset/P worker,
including when the launcher already holds the base-directory flock.
"""
import argparse
import csv
import datetime as dt
import errno
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shlex
import stat
import subprocess
import sys
# Disable writes before importlib loads environment.py; its own flag is too late.
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[2]
BASE = Path('/srv/hdh-permissions-demo')
CASES = {'private': ('P01', 'P02', 'P03', 'P04'), 'group-share': ('G01', 'G02', 'G03')}
HEADER = 'case_id,actor,action,expected,actual,exit_code,status,evidence_path'.split(',')
SECRET = b'Du lieu bi mat cua Alice\n'
REPORT = b'Bao cao cua nhom\n'
UPDATE = b'Bob da cap nhat\n'
NEW = b'Tep moi cua Bob\n'
COMPARE = b'Tep doi chieu\n'
EXPECTED = {
    'P01': 'Alice read/write 0600; exact content and metadata',
    'P02': 'Bob read/write EACCES; Alice control succeeds; file unchanged',
    'P03': 'Bob reads 0640 via team; file unchanged',
    'P04': 'Bob write EACCES; read control succeeds; file unchanged',
    'G01': 'Bob reads/appends 0660; exact content and metadata',
    'G02': 'Outside list/enter/read EACCES; Bob control succeeds; unchanged',
    'G03': 'New files inherit team; umask 0002 -> 0664, 0022 -> 0644',
}

# Fixed operations only. Identity and the operation run in the SAME process.
# actor stdout is one JSON record; syscall errno distinguishes EACCES from ENOENT.
ACTOR_CODE = r'''
import json,os,sys
base,op=sys.argv[1:]
r=dict(op=op,uid=os.geteuid(),gid=os.getegid(),groups=os.getgroups())
secret=base+'/private/secret.txt'
report=base+'/project/report.txt'
try:
    if op in ('secret-read','report-read'):
        f=os.open(secret if op=='secret-read' else report,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        try: r['content']=os.read(f,4097).decode()
        finally: os.close(f)
    elif op in ('secret-write','secret-denied-write','report-write'):
        path=report if op=='report-write' else secret
        flags=os.O_WRONLY|os.O_NOFOLLOW|os.O_NONBLOCK
        if op!='secret-write': flags|=os.O_APPEND
        f=os.open(path,flags)
        try:
            if op=='secret-write': os.ftruncate(f,0)
            data=(b'Du lieu bi mat cua Alice\n' if op=='secret-write' else
                  b'Bob da cap nhat\n' if op=='report-write' else b'Bob ghi them\n')
            r['written']=os.write(f,data)
        finally: os.close(f)
    elif op in ('project-list','project-enter','private-enter'):
        path=base+('/private' if op=='private-enter' else '/project')
        if op=='project-list': r['entries']=sorted(os.listdir(path))
        else: os.chdir(path); r['cwd']=os.getcwd()
    elif op in ('create-0002','create-0022'):
        mask=0o002 if op=='create-0002' else 0o022
        os.umask(mask);r['umask']=oct(mask)
        name='bob-new.txt' if op=='create-0002' else 'bob-umask0022.txt'
        data=b'Tep moi cua Bob\n' if op=='create-0002' else b'Tep doi chieu\n'
        f=os.open(base+'/project/'+name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o666)
        try: r['written']=os.write(f,data)
        finally: os.close(f)
    else: raise ValueError('unknown fixed operation')
    r['errno']=0
except OSError as exc:
    r.update(errno=exc.errno,error=str(exc))
print(json.dumps(r,sort_keys=True))
sys.exit(0 if r['errno']==0 else 1)
'''


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def emit(kind, **data):
    print(json.dumps(dict(kind=kind, **data), ensure_ascii=False), flush=True)


def environment():
    path = ROOT / 'scripts/common/environment.py'
    require(path.is_file(), 'Missing W2-Q dependency: scripts/common/environment.py (PR #21)')
    spec = importlib.util.spec_from_file_location('w2_environment', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Scenario:
    def __init__(self, name):
        self.name = name
        self.folder = 'private' if name == 'private' else 'project'
        self.base_fd = self.lock_fd = self.fd = None
        self.codes = []

    def preflight(self):
        require(os.geteuid() == 0, 'Worker needs root for fixture preparation')
        self.env = environment()
        self.base_fd = self.env.directory(BASE)
        self.lock_fd = os.open('shared', self.env.FLAGS, dir_fd=self.base_fd)
        self.env.same_mount(self.lock_fd, self.base_fd)
        # Q reset takes this same lock BEFORE any fixture deletion/chmod.
        fcntl.flock(self.lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.team, self.accounts = self.env.validate(self.base_fd)
        self.identities = {}
        for actor, (uid, gid) in self.accounts.items():
            self.identities[actor] = (uid, gid, os.getgrouplist(actor, gid))
        self.fd = os.open(self.folder, self.env.FLAGS, dir_fd=self.base_fd)
        self.env.same_mount(self.fd, self.base_fd)
        self.prepare()

    def read(self, name):
        try:
            f = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=self.fd)
        except FileNotFoundError:
            return None
        try:
            self.env.same_mount(f, self.fd)
            s = os.fstat(f)
            require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, 'Unsafe fixture: ' + name)
            data = os.read(f, 4097)
            require(len(data) <= 4096, 'Oversized fixture: ' + name)
            entry = os.stat(name, dir_fd=self.fd, follow_symlinks=False)
            require((s.st_dev, s.st_ino) == (entry.st_dev, entry.st_ino), 'Fixture replaced: ' + name)
            return dict(uid=s.st_uid, gid=s.st_gid, mode=oct(stat.S_IMODE(s.st_mode)),
                        inode=s.st_ino, device=s.st_dev, nlink=s.st_nlink,
                        sha256=hashlib.sha256(data).hexdigest(), content=data.decode())
        finally:
            os.close(f)

    def prepare(self):
        """Adopt only Q's exact inventory; validate every entry before deleting any."""
        catalog = self.env.specs(self.team, self.accounts)
        mode = stat.S_IMODE(os.fstat(self.fd).st_mode)
        require(mode == (0o755 if self.folder == 'private' else 0o2770), 'Wrong directory mode')
        os.fchmod(self.fd, 0o700)
        try:
            names = os.listdir(self.fd)
            for name in names:
                key = self.folder + '/' + name
                require(key in catalog, 'Unknown fixture preserved: ' + key)
                info = self.read(name)
                require(info is not None, 'Fixture disappeared: ' + key)
                uid, gids, modes, contents = catalog[key]
                require(info['uid'] == uid and info['gid'] in gids
                        and int(info['mode'], 8) in modes and info['content'].encode() in contents,
                        'Unrecognized fixture preserved: ' + key)
            for name in names:
                os.unlink(name, dir_fd=self.fd)
            if self.folder == 'private':
                self.create('secret.txt', b'', 'hdperm_alice', 0o600,
                            self.accounts['hdperm_alice'][1])
            else:
                self.create('report.txt', REPORT, 'hdperm_alice', 0o660, self.team)
        finally:
            os.fchmod(self.fd, mode)
        self.snapshot('prepared')

    def create(self, name, data, actor, mode, gid):
        f = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                    0o600, dir_fd=self.fd)
        try:
            os.write(f, data)
            os.fchown(f, self.accounts[actor][0], gid)
            os.fchmod(f, mode)
        finally:
            os.close(f)

    def snapshot(self, label):
        names = ('secret.txt',) if self.folder == 'private' else (
            'report.txt', 'bob-new.txt', 'bob-umask0022.txt')
        emit('state', label=label, directory=self.folder,
             directory_mode=oct(stat.S_IMODE(os.fstat(self.fd).st_mode)),
             files={n: self.read(n) for n in names})

    def actor(self, who, operation):
        argv = ['sudo', '-n', '-u', who, '--', 'python3', '-c', ACTOR_CODE, str(BASE), operation]
        p = subprocess.run(argv, capture_output=True, text=True, timeout=20)
        emit('command', actor=who, argv=shlex.join(argv), stdout=p.stdout,
             stderr=p.stderr, exit_code=p.returncode)
        return self.decode_actor(who, operation, p)

    def decode_actor(self, who, operation, process):
        require(process.returncode in (0, 1), 'Actor launch failed')
        r = json.loads(process.stdout)
        uid, gid, groups = self.identities[who]
        require(r['op'] == operation and r['uid'] == uid and uid != 0
                and r['gid'] == gid and set(r['groups']) == set(groups), 'Actor identity mismatch')
        require(process.returncode == (0 if r['errno'] == 0 else 1), 'Inconsistent actor exit')
        self.codes.append(f'{who}/{operation}={process.returncode}/errno:{r["errno"]}')
        return r

    def expect(self, who, operation, code=0):
        r = self.actor(who, operation)
        require(r['errno'] == code, f'{operation}: expected errno {code}, actual {r}')
        return r

    def unchanged(self, name, before):
        require(self.read(name) == before, 'Fixture metadata/content changed: ' + name)

    def assert_file(self, name, actor, gid, mode, data):
        r = self.read(name)
        require(r is not None and r['uid'] == self.accounts[actor][0] and r['gid'] == gid
                and int(r['mode'], 8) == mode and r['content'].encode() == data,
                'Wrong content/owner/group/mode: ' + name)

    def p01(self):
        self.assert_file('secret.txt', 'hdperm_alice', self.accounts['hdperm_alice'][1], 0o600, b'')
        require(self.expect('hdperm_alice', 'secret-read')['content'] == '', 'Expected empty secret')
        self.expect('hdperm_alice', 'secret-write')
        self.assert_file('secret.txt', 'hdperm_alice', self.accounts['hdperm_alice'][1], 0o600, SECRET)

    def p02(self):
        before = self.read('secret.txt')
        self.expect('hdperm_bob', 'private-enter')
        require(self.expect('hdperm_alice', 'secret-read')['content'].encode() == SECRET, 'Control read failed')
        self.expect('hdperm_bob', 'secret-read', errno.EACCES)
        self.expect('hdperm_bob', 'secret-denied-write', errno.EACCES)
        self.unchanged('secret.txt', before)

    def p03(self):
        f = os.open('secret.txt', os.O_RDONLY | os.O_NOFOLLOW, dir_fd=self.fd)
        try:
            os.fchown(f, self.accounts['hdperm_alice'][0], self.team)
            os.fchmod(f, 0o640)
        finally:
            os.close(f)
        self.assert_file('secret.txt', 'hdperm_alice', self.team, 0o640, SECRET)
        self.snapshot('P03-mode-0640')
        before = self.read('secret.txt')
        require(self.expect('hdperm_bob', 'secret-read')['content'].encode() == SECRET, 'Wrong group read')
        self.unchanged('secret.txt', before)

    def p04(self):
        before = self.read('secret.txt')
        require(self.expect('hdperm_bob', 'secret-read')['content'].encode() == SECRET, 'Control read failed')
        self.expect('hdperm_bob', 'secret-denied-write', errno.EACCES)
        self.unchanged('secret.txt', before)

    def g01(self):
        self.assert_file('report.txt', 'hdperm_alice', self.team, 0o660, REPORT)
        require(self.expect('hdperm_bob', 'report-read')['content'].encode() == REPORT, 'Wrong report read')
        self.expect('hdperm_bob', 'report-write')
        self.assert_file('report.txt', 'hdperm_alice', self.team, 0o660, REPORT + UPDATE)

    def g02(self):
        before = self.read('report.txt')
        require(self.expect('hdperm_bob', 'report-read')['content'].encode() == REPORT + UPDATE, 'Control failed')
        for op in ('project-list', 'project-enter', 'report-read'):
            self.expect('hdperm_outside', op, errno.EACCES)
        self.unchanged('report.txt', before)

    def g03(self):
        require(self.accounts['hdperm_bob'][1] != self.team, 'Bob primary group must differ from team')
        require(self.read('bob-new.txt') is None and self.read('bob-umask0022.txt') is None,
                'Create targets must be absent')
        before = self.read('report.txt')
        self.expect('hdperm_bob', 'create-0002')
        self.assert_file('bob-new.txt', 'hdperm_bob', self.team, 0o664, NEW)
        self.snapshot('G03-umask0002')
        self.expect('hdperm_bob', 'create-0022')
        self.assert_file('bob-umask0022.txt', 'hdperm_bob', self.team, 0o644, COMPARE)
        self.unchanged('report.txt', before)

    def run(self):
        try:
            self.preflight()
            for case in CASES[self.name]:
                self.codes = []
                try:
                    self.snapshot(case + '-before')
                    getattr(self, case.lower())()
                    self.snapshot(case + '-after')
                except Exception as exc:
                    emit('result', case_id=case, status='FAIL', actual=str(exc), exit_code=';'.join(self.codes))
                    raise
                emit('result', case_id=case, status='PASS', actual=EXPECTED[case] + ': verified',
                     exit_code=';'.join(self.codes))
            return 0
        except Exception as exc:
            emit('error', message=str(exc))
            return 1
        finally:
            for fd in (self.fd, self.lock_fd, self.base_fd):
                if fd is not None:
                    os.close(fd)


def coordinate(name):
    require(os.geteuid() != 0, 'Run run.sh as normal coordinator; do not prefix sudo')
    environment()  # Refuse missing dependency before sudo or evidence initialization.
    subprocess.run(['sudo', '-v'], check=True)
    stamp = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).strftime('%Y%m%d-%H%M%S-%f')
    run = ROOT / 'results/raw/van-viet' / (stamp + '-' + name + '-auto-r01')
    run.mkdir(parents=True, exist_ok=False)
    rows = {c: dict(zip(HEADER, (c, 'see terminal.log', name + ' ' + c, EXPECTED[c], '', '',
                                'NOT_RUN', 'terminal.log'))) for c in CASES[name]}
    files = [Path(__file__), ROOT / 'demos/private/run.sh', ROOT / 'demos/group-share/run.sh',
             ROOT / 'scripts/common/environment.py']
    metadata = dict(recorded_at=dt.datetime.now().astimezone().isoformat(), scenario=name,
                    kind='W2-V automated VM execution', coordinator_uid=os.getuid(),
                    source_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    for key, args in [('git_sha', ['git', 'rev-parse', 'HEAD']), ('git_status', ['git', 'status', '--short']),
                      ('kernel', ['uname', '-a']), ('os', ['cat', '/etc/os-release']),
                      ('virtualization', ['systemd-detect-virt']), ('filesystem', ['findmnt', '-T', str(BASE)]),
                      ('coordinator', ['id'])]:
        p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
        metadata[key] = dict(exit_code=p.returncode, stdout=p.stdout, stderr=p.stderr)
    (run / 'metadata.txt').write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n')
    # Preserve executable source, including the exact dependency used for validation/reset catalog.
    for path in files:
        dest = run / 'execution-source' / path.relative_to(ROOT)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(path.read_bytes())
    args = ['sudo', '-n', '--', 'env', 'PATH=/usr/sbin:/usr/bin:/sbin:/bin', 'LC_ALL=C',
            'python3', '-u', str(Path(__file__).resolve()), name, '--worker']
    outcome = 1
    try:
        with (run / 'terminal.log').open('w') as log, (run / 'states.txt').open('w') as states:
            log.write('$ ' + shlex.join(args) + '\n')
            process = subprocess.Popen(args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            try:
                for line in process.stdout:
                    print(line, end='', flush=True); log.write(line); log.flush()
                    try:
                        event = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if event.get('kind') == 'state':
                        states.write(line); states.flush()
                    if event.get('kind') == 'result' and event.get('case_id') in rows:
                        rows[event['case_id']].update({k: event[k] for k in ('status', 'actual', 'exit_code')})
                outcome = process.wait()
                log.write('worker_exit=' + str(outcome) + '\n')
            finally:
                if process.poll() is None:
                    process.terminate(); process.wait()
    finally:
        with (run / 'result.csv').open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=HEADER)
            writer.writeheader(); writer.writerows(rows.values())
        (run / 'notes.md').write_text('W2-V: new run; no W1 PASS copied.\n'
            'Preflight errors keep cases NOT_RUN; an attempted failed case is FAIL.\n'
            'Preparation adopts only Q catalog; unknown data is preserved.\n')
        paths = sorted(p for p in run.rglob('*') if p.is_file())
        (run / 'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()
            + '  ' + str(p.relative_to(run)) + '\n' for p in paths))
    print('Evidence: ' + str(run))
    return 0 if outcome == 0 and all(r['status'] == 'PASS' for r in rows.values()) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenario', choices=CASES)
    parser.add_argument('--worker', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        return Scenario(args.scenario).run() if args.worker else coordinate(args.scenario)
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
