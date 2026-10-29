"""Focused NEW setup capture for an isolated Ubuntu VM with no demo environment.

Never deletes or adopts accounts/sandbox. Not the historical r02 collector.
"""
import argparse
import csv
import datetime as dt
import grp
import hashlib
import json
import os
from pathlib import Path
import pwd
import shlex
import shutil
import stat
import subprocess
import sys

BASE = Path('/srv/hdh-permissions-demo')
NAMES = ('hdperm_alice', 'hdperm_bob', 'hdperm_outside', 'hdperm_team')
FIELDS = 'case_id,actor,action,expected,actual,exit_code,status,evidence_path'.split(',')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_source(source):
    rows = json.loads((source/'SOURCE-PROVENANCE.json').read_text())
    expected = {'scripts/setup.sh', 'scripts/verify.sh', 'scripts/reset.sh', 'scripts/run_demo.sh',
                'scripts/common/environment.py', 'scripts/common/actor.sh', 'scripts/common/week1-setup.md'}
    require(len(rows) == 7 and {r['path'] for r in rows} == expected, 'unexpected source inventory')
    for r in rows:
        b = (source/r['path']).read_bytes()
        blob = hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
        require(blob == r['git_blob'] and digest(b) == r['sha256'], 'source modified: '+r['path'])
    return rows


def check_absence(records):
    require(records['sandbox_absent']['exit_code'] == records['sandbox_not_symlink']['exit_code'] == 0,
            'sandbox already exists or predicate failed; refuse without cleanup')
    for db in ('passwd', 'group'):
        for name in NAMES:
            r = records[db+'_'+name]
            require(r['exit_code'] == 2 and r['stdout'] == '',
                    'demo identity exists or getent failed: '+db+'/'+name+'; refuse without cleanup')


def snapshot():
    require(os.geteuid() == 0, 'snapshot requires root')
    result = dict(uid=os.geteuid(), gid=os.getegid(), groups=os.getgroups(), accounts={}, directories={})
    team = grp.getgrnam('hdperm_team').gr_gid
    require(team > 0, 'root team')
    result['team'] = team
    lines = ['hdh-permissions-demo:manual-v1', f'group hdperm_team {team}']
    for name in NAMES[:3]:
        p = pwd.getpwnam(name)
        groups = sorted(os.getgrouplist(name, p.pw_gid))
        require(p.pw_uid > 0 and p.pw_gid > 0 and p.pw_shell == '/usr/sbin/nologin', 'unsafe actor')
        require((team in groups) == (name != 'hdperm_outside'), 'wrong team membership')
        result['accounts'][name] = dict(uid=p.pw_uid, gid=p.pw_gid, groups=groups, shell=p.pw_shell)
        lines.append(f'user {name} {p.pw_uid} {p.pw_gid}')
    require(len({p['uid'] for p in result['accounts'].values()}) == 3, 'duplicate actor UID')
    fd = os.open(BASE/'.hdperm-manifest', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        s = os.fstat(fd)
        require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and
                (s.st_uid, s.st_gid, stat.S_IMODE(s.st_mode)) == (0, 0, 0o600), 'unsafe manifest')
        data = os.read(fd, 8193)
    finally:
        os.close(fd)
    result['manifest'] = data.decode()
    require(result['manifest'].splitlines() == lines+['complete'], 'manifest/account mismatch')
    for name, gid, mode in (('', 0, 0o755), ('private', 0, 0o755),
                            ('project', team, 0o2770), ('shared', team, 0o770)):
        fd = os.open(BASE/name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            s = os.fstat(fd)
            require((s.st_uid, s.st_gid, stat.S_IMODE(s.st_mode)) == (0, gid, mode), 'wrong directory '+name)
            result['directories'][name or 'base'] = dict(uid=s.st_uid, gid=s.st_gid,
                mode=oct(stat.S_IMODE(s.st_mode)), inode=s.st_ino, device=s.st_dev, entries=sorted(os.listdir(fd)))
        finally:
            os.close(fd)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--environment-label', required=True, help='Name of isolated clone/snapshot and its origin')
    args = parser.parse_args()
    package = Path(__file__).resolve().parent
    source = package/'source'
    provenance = check_source(source)
    require(os.geteuid() != 0, 'run as normal sudo coordinator')
    require(Path('/proc/self/uid_map').read_text().split()[-1] != '1', 'use VM Terminal, not single-UID sandbox')
    stamp = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).strftime('%Y%m%d-%H%M%S-%f')
    run = package/'results'/(stamp+'-fresh-setup-r01')
    run.mkdir(parents=True, exist_ok=False)
    (run/'.gitattributes').write_text('* -text -eol\n')
    shutil.copyfile(__file__, run/'collector-source.py')
    shutil.copytree(source, run/'execution-source')
    metadata = dict(kind='focused-new-setup-on-isolated-VM', environment_label=args.environment_label,
        time=dt.datetime.now().astimezone().isoformat(), coordinator_uid=os.geteuid(),
        uid_map=Path('/proc/self/uid_map').read_text(), source_provenance=provenance,
        collector_sha256=digest(Path(__file__).read_bytes()),
        note='New capture; not a reconstruction of historical clone r02. Export provenance identifies source; checkout git SHA/status are context only.')
    records = {}
    attempted = False
    row = dict(zip(FIELDS, ('Q-setup-fresh', 'root', 'create demo environment then verify',
                           'absent sandbox/identities; setup and verify exit0; exact manifest/directory state',
                           '', '', 'NOT_RUN', '')))

    def command(label, argv):
        require(label not in records, 'duplicate command label')
        p = subprocess.run(argv, cwd=source, capture_output=True, text=True)
        r = dict(argv=argv, exit_code=p.returncode, stdout=p.stdout, stderr=p.stderr)
        records[label] = r
        with (run/'terminal.log').open('a') as out:
            out.write('$ '+shlex.join(argv)+'\n'+p.stdout+p.stderr+f'\nexit_code={p.returncode}\n')
        (run/'commands.json').write_text(json.dumps(records, indent=2)+'\n')
        return r

    try:
        for label, argv in (
            ('coordinator', ['id']), ('kernel', ['uname', '-a']), ('os', ['cat', '/etc/os-release']),
            ('virtualization', ['systemd-detect-virt', '--vm']),
            ('filesystem_before', ['findmnt', '-T', '/srv']),
            ('checkout_sha', ['git', 'rev-parse', 'HEAD']), ('checkout_dirty', ['git', 'status', '--short'])):
            command(label, argv)
        require(records['virtualization']['exit_code'] == 0, 'isolated VM required')
        require('24.04' in records['os']['stdout'] and 'Ubuntu' in records['os']['stdout'], 'Ubuntu24.04 required')
        require(records['filesystem_before']['exit_code'] == 0 and any(
            fs in records['filesystem_before']['stdout'].split() for fs in ('ext4', 'xfs', 'btrfs')), 'Linux filesystem required')
        # Password entry stays in Terminal and never enters evidence/chat.
        subprocess.run(['sudo', '-v'], check=True)
        command('root_context', ['sudo', '-n', '--', 'id'])
        command('sandbox_absent', ['sudo', '-n', '--', 'test', '!', '-e', str(BASE)])
        command('sandbox_not_symlink', ['sudo', '-n', '--', 'test', '!', '-L', str(BASE)])
        for db in ('passwd', 'group'):
            for name in NAMES:
                command(db+'_'+name, ['getent', db, name])
        check_absence(records)
        require(records['root_context']['exit_code'] == 0, 'root context not captured')
        attempted = True
        r = command('setup_fresh', ['sudo', '-n', '--', 'bash', '-x', 'scripts/setup.sh'])
        require(r['exit_code'] == 0, 'new setup failed; preserve run, do not clean up or adopt')
        r = command('verify_after_setup', ['sudo', '-n', '--', 'bash', '-x', 'scripts/verify.sh'])
        require(r['exit_code'] == 0, 'verify after new setup failed')
        r = command('state_after', ['sudo', '-n', '--', 'python3', str(run/'collector-source.py'), '--snapshot'])
        require(r['exit_code'] == 0, 'independent manifest/account/directory snapshot failed')
        (run/'states.txt').write_text(r['stdout'])
        command('filesystem_after', ['findmnt', '-T', str(BASE)])
        require(records['filesystem_after']['exit_code'] == 0, 'post-setup filesystem metadata missing')
        row.update(status='PASS', actual='new setup/verify and independent state checks passed',
            exit_code='setup=0;verify=0;state=0', evidence_path='terminal.log')
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        metadata['error'] = str(exc)
        if attempted:
            row.update(status='FAIL', actual='environment: '+str(exc),
                       exit_code=';'.join(f"{k}={v['exit_code']}" for k,v in records.items()), evidence_path='terminal.log')
    finally:
        metadata['status'] = row['status']
        (run/'metadata.txt').write_text(json.dumps(metadata, indent=2)+'\n')
        (run/'states.txt').touch(exist_ok=True)
        with (run/'result.csv').open('w', newline='') as stream:
            w = csv.DictWriter(stream, fieldnames=FIELDS);w.writeheader();w.writerow(row)
        (run/'notes.md').write_text('Focused NEW setup capture; no cleanup/adoption/reset/scenario execution.\n'
            'Clone/snapshot identity is operator-supplied; it is not proof of a new Ubuntu installation.\n'+metadata.get('error','')+'\n')
        files = sorted(p for p in run.rglob('*') if p.is_file())
        (run/'SHA256SUMS').write_text(''.join(digest(p.read_bytes())+'  '+p.relative_to(run).as_posix()+'\n' for p in files))
        print('Evidence:',run)
        print('Q-setup-fresh='+row['status'])
        if 'error' in metadata:print(metadata['error'])
    return 0 if row['status'] == 'PASS' else 1


if __name__ == '__main__':
    if sys.argv[1:] == ['--snapshot']:
        print(json.dumps(snapshot(), sort_keys=True))
    else:
        sys.exit(main())
