#!/usr/bin/env python3
"""Capture one manual command at a time; PASS/FAIL is an operator decision."""
import argparse
import csv
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
FIELDS = 'case_id,actor,action,expected,actual,exit_code,status,evidence_path'.split(',')
ACTORS = ('hdperm_alice', 'hdperm_bob', 'hdperm_outside', 'admin')
REQUIRED = {
    'P01': ('read', 'write'), 'P02': ('control', 'read', 'write'),
    'P03': ('read',), 'P04': ('control', 'write'), 'G01': ('read', 'write'),
    'G02': ('control', 'list', 'enter'), 'G03': ('create',),
    'D01': ('read-no-x', 'read-with-x'), 'D02': ('delete',),
    'D03': ('delete', 'rename'), 'D04': ('create', 'delete'),
}


def execute(argv):
    try:
        p = subprocess.run(argv, capture_output=True)
        return dict(command=shlex.join(argv), exit_code=p.returncode,
                    stdout=p.stdout.decode('utf-8', 'replace'),
                    stderr=p.stderr.decode('utf-8', 'replace'))
    except OSError as exc:
        return dict(command=shlex.join(argv), exit_code=127, stdout='', stderr=str(exc))


def append(path, value):
    with path.open('a', encoding='utf-8') as stream:
        stream.write(value)


def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def init_run():
    if os.geteuid() == 0:
        raise ValueError('Start evidence as the normal VM operator, not root')
    stamp = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).strftime('%Y%m%d-%H%M%S')
    parent = ROOT / 'results/raw/dai-vuong'
    parent.mkdir(parents=True, exist_ok=True)
    for index in range(1, 1000):
        run = parent / f'{stamp}-manual-r{index:02d}'
        try:
            run.mkdir()
            break
        except FileExistsError:
            continue
    else:
        raise ValueError('No unused run ID')
    (run / 'commands').mkdir()
    metadata = ['Manual capture; no P/G/D case has run at initialization.\n']
    for cmd in (['date', '-Is'], ['git', '-C', str(ROOT), 'rev-parse', 'HEAD'],
                ['git', '-C', str(ROOT), 'status', '--short'], ['uname', '-sr'],
                ['cat', '/etc/os-release'], ['findmnt', '-T', '/srv'], ['id'],
                ['systemd-detect-virt']):
        metadata.append(json.dumps(execute(cmd), ensure_ascii=False) + '\n')
    for actor in ACTORS[:-1]:
        metadata.append(json.dumps(execute(['id', actor]), ensure_ascii=False) + '\n')
    metadata.append(json.dumps(execute(['getent', 'group', 'hdperm_team'])) + '\n')
    for path in (Path(__file__), HERE / 'fixtures.py', HERE / 'acceptance.md',
                 HERE / 'templates/week1-result.csv'):
        metadata.append(f'sha256 {hashlib.sha256(path.read_bytes()).hexdigest()} '
                        f'{path.relative_to(ROOT)}\n')
    (run / 'metadata.txt').write_text(''.join(metadata), encoding='utf-8')
    for name in ('terminal.log', 'states.txt'):
        (run / name).touch()
    with (HERE / 'templates/week1-result.csv').open(newline='', encoding='utf-8') as stream:
        write_csv(run / 'result.csv', list(csv.DictReader(stream)))
    print(run)


def get_run():
    value = os.environ.get('W1_RUN_DIR')
    if not value:
        raise ValueError('Set W1_RUN_DIR using the init command first')
    run = Path(value).resolve(strict=True)
    if run.parent != (ROOT / 'results/raw/dai-vuong').resolve():
        raise ValueError('Run directory must belong to results/raw/dai-vuong')
    for name in ('commands', 'metadata.txt', 'terminal.log', 'states.txt', 'result.csv'):
        if not (run / name).exists() or (run / name).is_symlink():
            raise ValueError(f'Missing or unsafe evidence component: {name}')
    return run


def capture(label, actor, command, state=False):
    if not re.fullmatch(r'[A-Za-z0-9-]+', label):
        raise ValueError('Invalid label')
    if not command:
        raise ValueError('Missing command')
    run = get_run()
    # Reserve first, so a repeated label never executes a destructive action twice.
    path = run / 'commands' / f'{label}.json'
    with path.open('x', encoding='utf-8') as stream:
        stream.write('{}\n')
    prefix = ['sudo', '-n'] if actor == 'admin' else ['sudo', '-n', '-u', actor]
    identity = execute(prefix + ['--', 'id'])
    result = execute(prefix + ['--'] + command) if identity['exit_code'] == 0 else {
        'command': shlex.join(prefix + ['--'] + command), 'exit_code': 125,
        'stdout': '', 'stderr': 'Identity/sudo failed; command was NOT executed'}
    record = dict(label=label, actor=actor, identity=identity, result=result,
                  infrastructure_error=identity['exit_code'] != 0,
                  time=dt.datetime.now(dt.timezone.utc).isoformat())
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    text = (f'\n[{label}] actor={actor}\n$ {identity["command"]}\n'
            f'{identity["stdout"]}{identity["stderr"]}identity_exit={identity["exit_code"]}\n'
            f'$ {result["command"]}\nstdout:\n{result["stdout"]}'
            f'\nstderr:\n{result["stderr"]}\nexit_code={result["exit_code"]}\n')
    append(run / 'terminal.log', text)
    if state:
        append(run / 'states.txt', text)
    print(text, end='')
    return result['exit_code'] if result['exit_code'] >= 0 else 128 - result['exit_code']


def finish(case, status, actual):
    run = get_run()
    with (run / 'result.csv').open(newline='', encoding='utf-8') as stream:
        rows = list(csv.DictReader(stream))
    row = next((r for r in rows if r['case_id'] == case), None)
    if row is None:
        raise ValueError('Unknown case ID')
    if row['status'] != 'NOT_RUN':
        raise ValueError('Case already concluded; preserve it and start a new run for retry')
    records = [json.loads(p.read_text()) for p in sorted((run / 'commands').glob(f'{case}-*.json'))]
    operations = [r for r in records if r.get('actor') in ACTORS[:-1]]
    if not operations:
        raise ValueError('No test-user operation recorded; keep NOT_RUN')
    if status == 'PASS':
        if any(r.get('infrastructure_error') or not r.get('result') for r in records):
            raise ValueError('Infrastructure failure/incomplete capture cannot PASS')
        if any(r.get('actor') == 'admin' and r['result']['exit_code'] != 0 for r in records):
            raise ValueError('Preparation/state failure cannot PASS')
        for label in (f'{case}-before', f'{case}-after'):
            if not any(r['label'] == label and r['result']['exit_code'] == 0 for r in records):
                raise ValueError('PASS requires successful before/after state captures')
        for suffix in REQUIRED[case]:
            if not any(r['label'] == f'{case}-{suffix}' for r in operations):
                raise ValueError(f'Missing operation: {case}-{suffix}')
        extras = {'D01': ('restore-x',), 'D04': ('created',)}.get(case, ())
        for suffix in extras:
            if not any(r['label'] == f'{case}-{suffix}' and r['actor'] == 'admin'
                       and r['result']['exit_code'] == 0 for r in records):
                raise ValueError(f'Missing intermediate state/preparation: {case}-{suffix}')
    row.update(status=status, actual=actual,
               exit_code=';'.join(f'{r["label"]}={r["result"]["exit_code"]}' for r in operations),
               evidence_path=str((run / 'terminal.log').relative_to(ROOT)))
    append(run / 'terminal.log', '\nMANUAL VERDICT ' + json.dumps(dict(
        case_id=case, status=status, actual=actual), ensure_ascii=False) + '\n')
    write_csv(run / 'result.csv', rows)
    print(f'{case}: {status} (manual verdict; inspect all required operations)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='mode', required=True)
    sub.add_parser('init')
    run = sub.add_parser('run')
    run.add_argument('label')
    run.add_argument('actor', choices=ACTORS)
    run.add_argument('command', nargs=argparse.REMAINDER)
    for name in ('prepare', 'state'):
        part = sub.add_parser(name)
        part.add_argument('label')
        if name == 'prepare':
            part.add_argument('fixture')
    result = sub.add_parser('result')
    result.add_argument('case')
    result.add_argument('status', choices=('PASS', 'FAIL'))
    result.add_argument('actual')
    args = parser.parse_args()
    if args.mode == 'init':
        init_run()
    elif args.mode == 'run':
        return capture(args.label, args.actor, args.command)
    elif args.mode in ('prepare', 'state'):
        command = ['python3', str(HERE / 'fixtures.py'), args.mode]
        if args.mode == 'prepare':
            command.append(args.fixture)
        return capture(args.label, 'admin', command, state=True)
    else:
        finish(args.case, args.status, args.actual)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        print(f'Evidence error: {exc}', file=sys.stderr)
        sys.exit(2)
