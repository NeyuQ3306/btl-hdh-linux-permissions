"""W2-W runner: explicit execution or read-only reuse of validated VM evidence."""
import argparse
import csv
import datetime as dt
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tarfile

from evidence import FIELDS, require, sha, verify_archive
from pg_evidence import verify_pg_archive
from pg_execution import execute_pg

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def command(argv, cwd=ROOT, timeout=20):
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return dict(argv=argv, exit_code=p.returncode, stdout=p.stdout, stderr=p.stderr)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return dict(argv=argv, exit_code=125, stdout='', stderr=str(exc))


def create_run():
    parent = ROOT / 'results/raw/dai-vuong'
    parent.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).strftime('%Y%m%d-%H%M%S-%f')
    run = parent / (stamp + '-w2-automated-r01')
    run.mkdir()  # Never overwrite a previous run.
    # This checkout predates Q's global raw-evidence attributes. Protect only
    # newly created W2-W output; never renormalize historical evidence.
    (run / '.gitattributes').write_text('* -text -eol\n')
    return run


def execute_d(source, run):
    """Invoke author's CLI unchanged, only after explicit --execute on a VM."""
    require(os.geteuid() != 0, 'Run as a normal sudo coordinator')
    require(Path('/proc/self/uid_map').read_text().split()[-1] != '1', 'single-UID sandbox cannot run real actors')
    require(command(['systemd-detect-virt', '--vm'])['exit_code'] == 0, 'VM required')
    provenance = json.loads((source / 'SOURCE-PROVENANCE.json').read_text())
    for row in provenance:
        require(sha((source / row['path']).read_bytes()) == row['sha256'], 'source export modified')
    pins = {'scenario.py': '6020b91807bf0d329fc6dc05900c45ed764d5070',
            'run.sh': '152920390a794b85f521cc1048897ebd54057a82'}
    for name, blob in pins.items():
        row = next(r for r in provenance if r['path'] == 'demos/shared-dir/' + name)
        require(row['git_blob'] == blob, 'source changed: delta review required before execution')
    # Interactive password entry occurs before capturing scenario stdout/stderr.
    subprocess.run(['sudo', '-v'], check=True)
    before = set((source / 'results/raw/the-phong').glob('*-shared-dir-auto-r01'))
    # Keep the coordinator in this terminal; do not kill it alone on timeout
    # while leaving a privileged worker. Actor operations have their own timeout.
    result = command(['bash', str(source / 'demos/shared-dir/run.sh')], cwd=source, timeout=None)
    (run / 'execution.json').write_text(json.dumps(result, indent=2))
    new = set((source / 'results/raw/the-phong').glob('*-shared-dir-auto-r01')) - before
    require(len(new) == 1, 'CLI did not produce exactly one new evidence directory')
    require(result['exit_code'] == 0, 'scenario execution failed; original evidence retained at ' + str(next(iter(new))))
    staging = run / 'capture'
    (staging / 'evidence').mkdir(parents=True)
    (staging / 'evidence/SOURCE-PROVENANCE.json').write_text(json.dumps(provenance, indent=2))
    for row in provenance:
        target = staging / 'source' / row['path']
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / row['path'], target)
    folder = next(iter(new))
    shutil.copytree(folder, staging / 'source' / folder.relative_to(source))
    files = sorted(p for p in staging.rglob('*') if p.is_file())
    (staging / 'SHA256SUMS').write_text(''.join(sha(p.read_bytes()) + '  ' + p.relative_to(staging).as_posix() + '\n' for p in files))
    bundle = run / 'executed-evidence.tar.gz'
    with tarfile.open(bundle, 'w:gz') as archive:
        archive.add(staging, arcname='.')
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser
    choice.add_argument('--evidence', type=Path, help='Reuse a W2 VM tar.gz; does not execute scenarios')
    choice.add_argument('--execute', choices=['shared-dir', 'pg'], help='Explicitly run the pinned D or P/G CLIs on a VM')
    parser.add_argument('--source-root', type=Path, help='Verified source export with SOURCE-PROVENANCE.json; only for --execute')
    parser.add_argument('--pg-evidence', type=Path, action='append', default=[], help='Reuse validated P/G archive; repeatable')
    args = parser.parse_args()
    if args.execute == 'shared-dir' and args.evidence:
        parser.error('--execute shared-dir cannot also reuse D evidence')
    if args.execute == 'pg' and args.pg_evidence:
        parser.error('--execute pg cannot also reuse P/G evidence')
    if args.execute and not args.source_root:
        parser.error('--execute requires --source-root')
    if args.source_root and not args.execute:
        parser.error('--source-root only applies to --execute')
    run = create_run()
    matrix = json.loads((HERE / 'matrix.json').read_text())
    require(len(matrix) == 11 and {c['case_id'] for c in matrix} ==
            {'P01','P02','P03','P04','G01','G02','G03','D01','D02','D03','D04'},
            'matrix must contain exactly 11 distinct required cases')
    rows = [dict(zip(FIELDS, (c['case_id'], c['actor'], c['action'], c['expected'], '', '', 'NOT_RUN', ''))) for c in matrix]
    diagnostics = []
    metadata = dict(kind='w2-independent-evidence-aggregation' if not args.execute else 'w2-explicit-execution',
                    argv=sys.argv, time=dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(),
                    commands=[command(v) for v in (['git','rev-parse','HEAD'], ['git','status','--short'],
                              ['uname','-sr'], ['id'], ['systemd-detect-virt'], ['findmnt','-T','/srv'])],
                    helper_hashes={p.name: sha(p.read_bytes()) for p in HERE.iterdir() if p.is_file()},
                    missing_inputs=[])
    (run / 'terminal.log').write_text('Invocation: ' + shlex.join(sys.argv) + '\n')
    (run / 'states.txt').touch()
    (run / 'inputs.json').write_text(json.dumps({name: (ROOT / 'demos' / name / 'run.sh').is_file()
                                               for name in ('private','group-share','shared-dir')}, indent=2))
    sources = []
    if args.evidence:
        sources.append((args.evidence, verify_archive, 'd', False))
    sources.extend((path, verify_pg_archive, 'pg', False) for path in args.pg_evidence)
    if args.execute:
        try:
            execute = execute_pg if args.execute == 'pg' else lambda source, run, command: execute_d(source, run)
            fresh = execute(args.source_root.resolve(), run, command)
            sources.append((fresh, verify_pg_archive if args.execute == 'pg' else verify_archive,
                            'pg' if args.execute == 'pg' else 'd', True))
        except (ValueError, KeyError, OSError, StopIteration, json.JSONDecodeError, tarfile.TarError,
                subprocess.SubprocessError, TypeError) as exc:
            diagnostics.append(dict(kind='environment/execution', message=str(exc)))
    for index, (source, verifier, kind, fresh) in enumerate(sources):
        try:
            require(source.is_file(), 'missing evidence archive: ' + str(source))
            copy = run / ('input-evidence.tar.gz' if kind == 'd' else f'input-pg-{index}.tar.gz')
            shutil.copyfile(source, copy)
            archive, provenance, runs = verifier(copy)
            metadata.setdefault('validated_inputs', []).append(dict(
                archive=copy.name, sha256=sha(copy.read_bytes()), provenance=provenance,
                runs=list(runs), fresh=fresh,
                identity_anchor=('independent named account/directory capture' if fresh and kind == 'pg'
                                 else 'pinned production preflight plus syscall/state records')))
            # Select the latest validated run PER CASE (P and G have separate folders).
            for row in rows:
                case = row['case_id']
                eligible = sorted(folder for folder, cases in runs.items() if case in cases)
                if eligible:
                    latest = eligible[-1]
                    row.update(status='PASS', actual=('new VM execution: ' if fresh else 'reused VM evidence: ')
                               + f'independent actor/errno/state checks; source={latest}',
                               exit_code=runs[latest][case], evidence_path=copy.name + '#' + latest + '/terminal.log')
            with (run / 'states.txt').open('a') as stream:
                for folder in runs:
                    stream.write(json.dumps({'archive': copy.name, 'source': folder}) + '\n')
                    stream.write(archive.read(folder + '/states.txt').decode())
            with (run / 'terminal.log').open('a') as stream:
                stream.write(f'Validated {len(runs)} {kind} run(s); fresh={fresh}.\n')
                for folder in runs:
                    stream.write('\nSOURCE ' + folder + '\n' + archive.read(folder + '/terminal.log').decode())
        except (ValueError, KeyError, OSError, StopIteration, IndexError, json.JSONDecodeError, tarfile.TarError,
                subprocess.SubprocessError, TypeError) as exc:
            diagnostics.append(dict(kind='environment/evidence', message=str(source) + ': ' + str(exc)))
    if not sources and not args.execute:
        diagnostics.append(dict(kind='environment', message='No evidence or execution requested; no scenario executed'))
    if args.execute and (run / 'execution.json').exists():
        execution = json.loads((run / 'execution.json').read_text())
        # Keep real per-case failures without fabricating FAIL for untouched cases.
        for line in execution['stdout'].splitlines():
            if line.startswith('{'):
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if e.get('kind') == 'result' and e.get('status') == 'FAIL':
                    row = next((r for r in rows if r['case_id'] == e.get('case_id')), None)
                    if row:
                        row.update(status='FAIL', actual='behavior: ' + e.get('actual', 'scenario failed'),
                                   exit_code=e.get('exit_code', ''), evidence_path='execution.json')
    if args.execute == 'pg' and (run / 'pg-execution.json').exists():
        execution = json.loads((run / 'pg-execution.json').read_text())
        for result in execution['commands']:
            for line in result['stdout'].splitlines():
                if not line.startswith('{'):
                    continue
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if e.get('kind') == 'result' and e.get('status') == 'FAIL':
                    row = next((r for r in rows if r['case_id'] == e.get('case_id')), None)
                    if row:
                        row.update(status='FAIL', actual='behavior: ' + e.get('actual', 'scenario failed'),
                                   exit_code=e.get('exit_code', ''), evidence_path='pg-execution.json')
    pending = [r['case_id'] for r in rows if r['status'] == 'NOT_RUN']
    metadata['missing_inputs'] = pending
    diagnostics.append(dict(kind='missing-input', cases=pending,
                            message='NOT_RUN has blank actual/exit_code/evidence_path; no accepted evidence for these cases'))
    with (run / 'result.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader(); writer.writerows(rows)
    metadata['diagnostics'] = diagnostics
    metadata['complete'] = all(r['status'] == 'PASS' for r in rows) and not any(
        d['kind'].startswith('environment/') for d in diagnostics)
    (run / 'metadata.txt').write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + '\n')
    (run / 'notes.md').write_text('W2-W test output. Reused evidence retains original source/time/VM.\n'
                                 + ('Explicit execution requested; only successfully verified new inputs are fresh VM results.\n'
                                    if args.execute else 'Read-only aggregation; not a new VM run.\n')
                                 + 'No W1 results imported.\n'
                                 'P/G source pin: PR22 93c0865; reused evidence is not a fresh execution.\n'
                                 + '\n'.join(d['message'] for d in diagnostics) + '\n')
    files = sorted(p for p in run.rglob('*') if p.is_file())
    (run / 'SHA256SUMS').write_text(''.join(sha(p.read_bytes()) + '  ' + p.relative_to(run).as_posix() + '\n' for p in files))
    print('Evidence:', run)
    print(' '.join(r['case_id'] + '=' + r['status'] for r in rows))
    print('Read-only evidence inputs never execute scenarios; fresh results require --execute.')
    return 0 if metadata['complete'] else 1


if __name__ == '__main__':
    sys.exit(main())
