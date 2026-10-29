"""Normal-coordinator VM capture; source archive remains unmodified."""
import argparse
import csv
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evidence import require, sha, FIELDS
from verify import MAIN, TREE, PLAN, verify, manifest_tree

HERE = Path(__file__).resolve().parent


def command(argv, cwd, record):
    start = dt.datetime.now(dt.timezone.utc).isoformat()
    p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True)
    result = dict(argv=list(map(str, argv)), cwd=str(cwd), started_at=start,
                  finished_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                  exit_code=p.returncode, stdout=p.stdout, stderr=p.stderr)
    record.append(result)
    return result


def extract_source(archive, destination):
    with tarfile.open(archive, 'r:gz') as tar:
        seen, size = set(), 0
        for m in tar:
            p = PurePosixPath(m.name)
            require(p.parts and p.parts[0] == 'integrated-main-9bf3724' and
                    not p.is_absolute() and '..' not in p.parts, 'unsafe source archive path')
            require(m.name not in seen and (m.isdir() or m.isfile()), 'linked/duplicate source archive member')
            seen.add(m.name)
            size += m.size
            require(m.size <= 16 * 1024 * 1024 and size <= 128 * 1024 * 1024, 'source archive size limit')
            target = destination.joinpath(*p.parts[1:])
            if m.isdir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open('xb') as stream:
                    shutil.copyfileobj(tar.extractfile(m), stream)
                target.chmod(m.mode & 0o777)


def source_check(source, manifest, records):
    head = command(['git', 'rev-parse', 'HEAD'], source, records)
    tree = command(['git', 'rev-parse', 'HEAD^{tree}'], source, records)
    status = command(['git', 'status', '--porcelain=v1', '--untracked-files=all'], source, records)
    require(head['exit_code'] == tree['exit_code'] == status['exit_code'] == 0 and
            head['stdout'].strip() == MAIN and tree['stdout'].strip() == TREE, 'wrong Git source')
    require(len(manifest) == 376 and manifest_tree(manifest) == TREE, 'wrong pinned source manifest')
    for row in manifest:
        path = source / row['path']
        require(path.is_file() and not path.is_symlink(), 'missing or linked source file')
        require(sha(path.read_bytes()) == row['sha256'] and
                stat.S_IMODE(path.stat().st_mode) == int(row['git_mode'], 8) & 0o777,
                'tracked source/history modified: ' + row['path'])
    # Only new raw evidence is expected to dirty this initially clean source.
    require(all(line.startswith('?? results/raw/van-viet/') or
                line.startswith('?? results/raw/the-phong/') for line in status['stdout'].splitlines()),
            'unexpected source dirty-state')
    return dict(ok=True, head=head, tree=tree, status=status)


def history_inventory(roots):
    result = {}
    for root in roots:
        require(root.is_dir() and not root.is_symlink(), 'missing or linked history root: ' + str(root))
        for p in sorted(root.rglob('*')):
            require(not p.is_symlink(), 'symlink in historical logs')
            if p.is_file():
                result[str(p)] = sha(p.read_bytes())
    return result


def child_dirs(source):
    return set(p for owner in ('van-viet', 'the-phong')
               for p in (source / 'results/raw' / owner).glob('*') if p.is_dir())


def order_children(children):
    return sorted(children, key=lambda child: dt.datetime.fromisoformat(child['recorded_at']))


def snapshot_collector(package, destination):
    # Preserve every dependency named by PACKAGE-SHA256SUMS, including the
    # pinned source tarball. Excluding it makes the raw capture unverifiable.
    shutil.copytree(package, destination, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    for line in (destination / 'PACKAGE-SHA256SUMS').read_text().splitlines():
        digest, name = line.split('  ', 1)
        path = PurePosixPath(name)
        require(not path.is_absolute() and '..' not in path.parts, 'unsafe collector manifest path')
        require(sha((destination / name).read_bytes()) == digest, 'collector snapshot checksum mismatch')


def pack(run):
    files = sorted(p for p in run.rglob('*') if p.is_file() and p != run / 'SHA256SUMS')
    (run / 'SHA256SUMS').write_text(''.join(sha(p.read_bytes()) + '  ' +
                                          p.relative_to(run).as_posix() + '\n' for p in files))
    archive = run.with_suffix('.tar.gz')
    with tarfile.open(archive, 'x:gz') as tar:
        for p in files + [run / 'SHA256SUMS']:
            tar.add(p, arcname=p.relative_to(run).as_posix(), recursive=False)
    return archive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot-confirmed', action='store_true', required=True,
                        help='Confirm a VM snapshot exists before reset/launcher mutations')
    parser.add_argument('--history-root', type=Path, action='append', default=[])
    args = parser.parse_args()
    require(os.geteuid() != 0 and Path('/proc/self/uid_map').read_text().split()[-1] != '1',
            'Run in the VM Terminal as a normal coordinator, outside restricted sandbox')
    require(subprocess.run(['systemd-detect-virt', '--vm'], capture_output=True).returncode == 0, 'VM required')
    require(Path('/proc/sys/fs/protected_regular').read_text().strip() == '2', 'protected_regular must already be 2')
    # Authenticate in the user's real Terminal; never capture a password.
    subprocess.run(['sudo', '-v'], check=True)
    work = Path(tempfile.mkdtemp(prefix='w2-integrated-', dir=Path.home()))
    source = work / 'source'
    run = work / 'capture'
    (run / 'evidence').mkdir(parents=True)
    (run / 'source').mkdir()
    manifest = json.loads((HERE / 'source-manifest.json').read_text())
    (run / 'evidence/source-manifest.json').write_text(json.dumps(manifest, indent=2))
    snapshot_collector(HERE, run / 'collector-source')
    records = []
    execution = dict(main_sha=MAIN, uid=os.getuid(), snapshot_confirmed=args.snapshot_confirmed,
                     commands=records, source_checks=[], snapshots={}, steps=[], completed=False,
                     note='New integrated launcher capture. Historical evidence is preserved, not promoted to fresh PASS.')
    state = run / 'evidence/integration.json'
    # This file describes current acceptance, never copies historical PASS rows.
    with (run / 'result.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        for case in ('P01', 'P02', 'P03', 'P04', 'G01', 'G02', 'G03', 'D01', 'D02', 'D03', 'D04'):
            writer.writerow(dict(case_id=case, actor='see child log', action='integrated launcher all',
                                 expected='independent verification of both fresh all runs', status='NOT_RUN',
                                 actual='', exit_code='', evidence_path=''))
    def save():
        state.write_text(json.dumps(execution, indent=2))
    def snap(label):
        result = command(['sudo', '-n', '--', 'python3', str(HERE / 'capture.py'), str(work / 'sentinel')], source, records)
        save()
        require(result['exit_code'] == 0, 'snapshot failed: ' + label)
        execution['snapshots'][label] = json.loads(result['stdout'])
        save()
    save()
    try:
        require(sha((HERE / 'integrated-main-9bf3724.tar.gz').read_bytes()) ==
                '46397680830b512df8918e6c6914a4a7bc14fe49ca9ddd53b8f7e180c568e517', 'source archive checksum mismatch')
        extract_source(HERE / 'integrated-main-9bf3724.tar.gz', source)
        execution['source_checks'].append(source_check(source, manifest, records))
        for row in manifest:
            if row['path'].startswith(('scripts/', 'demos/')):
                dest = run / 'source' / row['path']
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source / row['path'], dest)
        for key, argv in [('coordinator', ['id']), ('os', ['cat', '/etc/os-release']),
                          ('kernel', ['uname', '-a']), ('vm', ['systemd-detect-virt', '--vm']),
                          ('filesystem', ['findmnt', '-T', '/srv/hdh-permissions-demo']),
                          ('verify-initial', ['sudo', '-n', '--', 'bash', str(source / 'scripts/verify.sh')])]:
            result = command(argv, source, records)
            execution[key] = result
            save()
            require(result['exit_code'] == 0, 'preflight failed: ' + key + '; no setup/adopt attempted')
            if key == 'os':
                require('Ubuntu' in result['stdout'] and '24.04' in result['stdout'], 'Ubuntu 24.04 required')
            if key == 'filesystem':
                require(any(fs in result['stdout'].split() for fs in ('ext4', 'xfs', 'btrfs')), 'unsupported sandbox filesystem')
        (work / 'sentinel').mkdir()
        (work / 'sentinel/control.txt').write_text('W2-W outside sandbox control\n')
        roots = [source / 'results/raw'] + [p.resolve() for p in args.history_root]
        execution['history_before'] = history_inventory(roots)
        snap('initial')
        for label, expected in PLAN:
            snap(label + '-before')
            execution['source_checks'].append(source_check(source, manifest, records))
            old = child_dirs(source)
            if label.startswith('reset-'):
                argv = ['sudo', '-n', '--', 'bash', str(source / 'scripts/reset.sh')]
            elif label == 'verify-final':
                argv = ['sudo', '-n', '--', 'bash', str(source / 'scripts/verify.sh')]
            else:
                argv = ['bash', str(source / 'scripts/run_demo.sh'), label.split('-r')[0]]
            result = command(argv, source, records)
            step = dict(label=label, children=[], **result)
            execution['steps'].append(step)
            for folder in child_dirs(source) - old:
                dest = run / 'source' / folder.relative_to(source)
                shutil.copytree(folder, dest)
                metadata = json.loads((folder / 'metadata.txt').read_text()) if (folder / 'metadata.txt').is_file() else {}
                name = metadata.get('scenario', 'shared-dir' if 'shared-dir' in folder.name else 'UNKNOWN')
                step['children'].append(dict(path=folder.relative_to(source).as_posix(), scenario=name,
                                             recorded_at=metadata.get('recorded_at')))
            # Folder names use different time zones in the two authors' CLIs.
            # ISO metadata has an explicit offset; compare actual instants.
            step['children'] = order_children(step['children'])
            save()
            snap(label + '-after')
            require(result['exit_code'] == 0, 'command failed: ' + label)
            require([c['scenario'] for c in step['children']] == expected, 'unexpected child logs: ' + label)
        execution['source_checks'].append(source_check(source, manifest, records))
        execution['history_after'] = {p: sha(Path(p).read_bytes()) for p in execution['history_before']}
        execution['completed'] = True
        save()
    except Exception as exc:
        execution['error'] = str(exc)
        save()
        print('Capture stopped:', exc, file=sys.stderr)
    finally:
        archive = pack(run)
        print('Raw capture:', archive)
        print('Working source and failed logs retained:', work)
    try:
        report = verify(archive)
        (work / 'verified-results.json').write_text(json.dumps(report, indent=2))
        with (work / 'verified-result.csv').open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            for case, row in report['all-r02'].items():
                writer.writerow(dict(case_id=case, actor='see child log', action='integrated launcher all',
                                     expected='both all runs independently verified', actual='verified in all-r01 and all-r02', **row))
        print('Independent verification: both all runs have 11 PASS; reset/anchors/history verified.')
        return 0
    except Exception as exc:
        (work / 'verification-error.txt').write_text(str(exc) + '\n')
        print('NOT ACCEPTED; send raw capture for analysis:', exc, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
