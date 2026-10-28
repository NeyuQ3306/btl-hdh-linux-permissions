"""Verify the pinned main report fixture in a private mount namespace on the VM.

Run as the normal coordinator: python3 tests/manual/verify_main_report.py
sudo authenticates on the caller's terminal before transcript capture.
The original project directory is hidden only in the child mount namespace.
"""
import base64
import csv
import datetime
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import traceback

REPO = Path(__file__).resolve().parents[2]
SOURCE = REPO / 'results/raw/dai-vuong/20261024-review-pr15/source/main'
MAIN = 'dccdee4278d360dcb2d866e557d87e09c409b77d'
EXPECTED_BLOB = '5c2c07d5497a44a200248e226e2beb10a7b38e45'
BASE = Path('/srv/hdh-permissions-demo')
REPORT = BASE / 'project/report.txt'
CASES = ['REPORT_EXISTING', 'REPORT_NEW', 'REPORT_REPEAT', 'REPORT_SYMLINK']


def block():
    raw = (SOURCE / 'demos/group-share/manual.md').read_bytes()
    blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    if blob != EXPECTED_BLOB:
        raise RuntimeError('Pinned main manual blob mismatch')
    return re.findall(r'```bash\n(.*?)```', raw.decode(), re.S)[0]


def command(args, **kwargs):
    print('+ ' + repr([str(a) for a in args]), flush=True)
    check = kwargs.pop('check', False)
    result = subprocess.run(args, **kwargs)
    print('exit_code=' + str(result.returncode), flush=True)
    if check:
        result.check_returncode()
    return result


def snapshot(path):
    try:
        s = path.lstat()
    except FileNotFoundError:
        return {'exists': False}
    value = dict(exists=True, device=s.st_dev, inode=s.st_ino,
                 mode=oct(stat.S_IMODE(s.st_mode)), uid=s.st_uid, gid=s.st_gid,
                 size=s.st_size, nlink=s.st_nlink, mtime_ns=s.st_mtime_ns,
                 ctime_ns=s.st_ctime_ns)
    if stat.S_ISREG(s.st_mode):
        raw = path.read_bytes()
        value.update(sha256=hashlib.sha256(raw).hexdigest(),
                     content_base64=base64.b64encode(raw).decode())
    elif stat.S_ISLNK(s.st_mode):
        value['target'] = os.readlink(path)
    else:
        raise RuntimeError('Unexpected fixture type')
    return value


def worker(run):
    if os.geteuid() != 0:
        raise RuntimeError('Worker needs root inside a private mount namespace')
    script = block()
    results = {case: {'status': 'NOT_RUN'} for case in CASES}
    scratch = None
    mounted = False
    original = None
    try:
        for p in (Path('/srv'), BASE, BASE / 'project'):
            s = p.lstat()
            if not stat.S_ISDIR(s.st_mode) or s.st_uid != 0 or stat.S_IMODE(s.st_mode) & 2:
                raise RuntimeError('Unsafe demo directory: ' + str(p))
        for actor in ('hdperm_alice', 'hdperm_bob', 'hdperm_outside'):
            command(['sudo', '-n', '-u', actor, '--', 'id'], check=True)
        original = snapshot(REPORT)
        print('ORIGINAL_BEFORE ' + json.dumps(original), flush=True)
        # Only a newly created directory is cleaned up; existing fixtures stay put.
        scratch = Path(tempfile.mkdtemp(prefix='.review-report-', dir=BASE))
        scratch.chmod(0o755)
        project = scratch / 'project'
        command(['install', '-d', '-o', 'root', '-g', 'hdperm_team', '-m', '2770', str(project)], check=True)
        command(['mount', '--bind', str(project), str(BASE / 'project')], check=True)
        mounted = True
        command(['findmnt', '-T', str(BASE / 'project')], check=True)
        command(['stat', '-c', '%a %U:%G %n', str(BASE / 'project')], check=True)
        bob = pwd.getpwnam('hdperm_bob')
        REPORT.write_bytes(b'Existing report must stay byte-for-byte\n')
        os.chown(REPORT, bob.pw_uid, bob.pw_gid)
        REPORT.chmod(0o640)

        def existing(case):
            before = snapshot(REPORT)
            p = command(['bash', '-x', '-c', script])
            after = snapshot(REPORT)
            ok = p.returncode == 1 and before == after
            results[case] = dict(status='PASS' if ok else 'FAIL', exit_code=p.returncode,
                                 before=before, after=after)
            if not ok:
                raise RuntimeError(case + ' did not stop and preserve fixture')

        existing('REPORT_EXISTING')
        # Remove only the fixture created above inside the private mount.
        REPORT.unlink()
        before = snapshot(REPORT)
        p = command(['bash', '-x', '-c', script])
        after = snapshot(REPORT)
        alice = pwd.getpwnam('hdperm_alice')
        import grp
        ok = (p.returncode == 0 and REPORT.read_bytes() == b'Bao cao cua nhom\n'
              and after['uid'] == alice.pw_uid
              and after['gid'] == grp.getgrnam('hdperm_team').gr_gid
              and after['mode'] == '0o660')
        results['REPORT_NEW'] = dict(status='PASS' if ok else 'FAIL',
                                     exit_code=p.returncode, before=before, after=after)
        if not ok:
            raise RuntimeError('New fixture content/owner/group/mode mismatch')
        existing('REPORT_REPEAT')
        REPORT.unlink()
        REPORT.symlink_to('missing-target.txt')
        existing('REPORT_SYMLINK')
        if (BASE / 'project/missing-target.txt').exists():
            results['REPORT_SYMLINK']['status'] = 'FAIL'
            raise RuntimeError('Dangling symlink target was created')
    except Exception as exc:
        results['error'] = str(exc)
        traceback.print_exc()
    finally:
        if mounted:
            command(['umount', str(BASE / 'project')], check=True)
        if scratch is not None:
            shutil.rmtree(scratch)
        if original is not None:
            restored = snapshot(REPORT)
            results['original'] = dict(before=original, after=restored,
                                       preserved=original == restored)
        (run / 'worker-result.json').write_text(json.dumps(results, indent=2) + '\n')
    return 0 if (all(results[c]['status'] == 'PASS' for c in CASES)
                 and results.get('original', {}).get('preserved')) else 1


def main():
    block()  # Verify source before asking sudo or modifying any fixture.
    if len(sys.argv) == 3 and sys.argv[1] == '--worker':
        return worker(Path(sys.argv[2]))
    if len(sys.argv) != 1:
        raise SystemExit('Usage: python3 tests/manual/verify_main_report.py')
    stamp = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).strftime('%Y%m%d-%H%M%S')
    run = REPO / ('results/raw/dai-vuong/' + stamp + '-main-report-r01')
    run.mkdir(exist_ok=False)
    with (run / 'metadata.txt').open('w') as out:
        out.write('source_main=' + MAIN + '\nsource_blob=' + EXPECTED_BLOB + '\n')
        out.write('scope=report guard only; exact main block, private mount namespace; not 11-case certification\n')
        out.write('timestamp=' + datetime.datetime.now().astimezone().isoformat() + '\n')
        for args in (['git', 'rev-parse', 'HEAD'], ['git', 'status', '--short'],
                     ['uname', '-a'], ['cat', '/etc/os-release'], ['id']):
            subprocess.run(args, cwd=REPO, stdout=out, stderr=subprocess.STDOUT)
        out.write('runner_sha256=' + hashlib.sha256(Path(__file__).read_bytes()).hexdigest() + '\n')
    (run / 'fixture-block.sh').write_text(block())
    shutil.copyfile(__file__, run / 'runner.py')
    shutil.copyfile(SOURCE / 'demos/group-share/manual.md', run / 'manual.md')
    print('Run directory: ' + str(run), flush=True)
    # Authenticate before capture; passwords never enter a transcript.
    auth = subprocess.run(['sudo', '-v'])
    with (run / 'terminal.log').open('w') as log:
        if auth.returncode == 0:
            args = ['sudo', '-n', 'unshare', '--mount', '--propagation', 'private',
                    sys.executable, '-u', str(Path(__file__).resolve()), '--worker', str(run)]
            log.write('+ ' + repr(args) + '\n')
            log.flush()
            proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in proc.stdout:
                print(line, end='', flush=True)
                log.write(line)
            rc = proc.wait()
        else:
            rc = auth.returncode
            log.write('sudo authentication failed before worker; cases NOT_RUN\n')
        log.write('worker_exit=' + str(rc) + '\n')
    data = json.loads((run / 'worker-result.json').read_text()) if (run / 'worker-result.json').exists() else {}
    with (run / 'result.csv').open('w', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['case', 'status', 'exit_code'])
        for case in CASES:
            value = data.get(case, {})
            writer.writerow([case, value.get('status', 'NOT_RUN'), value.get('exit_code', '')])
    sums = []
    for path in sorted(run.iterdir()):
        sums.append(hashlib.sha256(path.read_bytes()).hexdigest() + '  ' + path.name)
    (run / 'SHA256SUMS').write_text('\n'.join(sums) + '\n')
    print('Evidence: ' + str(run))
    print('Review result.csv and worker-result.json; update summary/HANDOFF after checking log.')
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
