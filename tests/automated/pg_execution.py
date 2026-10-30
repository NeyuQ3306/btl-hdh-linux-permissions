"""Execute only the pinned P/G CLIs, preserving raw output and source overlay."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile

from evidence import require, sha
from pg_evidence import validate_pg_source


def execute_pg(source, run, command):
    require(os.geteuid() != 0, 'Run as a normal sudo coordinator')
    require(Path('/proc/self/uid_map').read_text().split()[-1] != '1', 'single-UID sandbox cannot run real actors')
    require(command(['systemd-detect-virt', '--vm'])['exit_code'] == 0, 'VM required')
    provenance = json.loads((source / 'SOURCE-PROVENANCE.json').read_text())
    validate_pg_source(lambda p: (source / p).read_bytes(), provenance)
    subprocess.run(['sudo', '-v'], check=True)
    capture = Path(__file__).with_name('pg_capture.py')
    anchor_command = ['sudo', '-n', '--', 'python3', str(capture)]
    before = command(anchor_command)
    (run / 'anchor-before.json').write_text(json.dumps(before, indent=2))
    require(before['exit_code'] == 0, 'P/G anchor capture failed before execution')
    execution = {'before': json.loads(before['stdout']), 'commands': [],
                 'source_overlay': provenance, 'collector_sha256': sha(capture.read_bytes()),
                 'note': 'Explicit export overlay; git SHA/status in raw metadata describe the containing checkout, not a merged P/G commit.'}
    staging = run / 'capture'
    (staging / 'evidence').mkdir(parents=True)
    (staging / 'evidence/SOURCE-PROVENANCE.json').write_text(json.dumps(provenance, indent=2))
    for row in provenance:
        target = staging / 'source' / row['path']
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / row['path'], target)
    # Do not call reset/launcher/all or any D scenario in this part of W2-W.
    for name in ('private', 'group-share'):
        parent = source / 'results/raw/van-viet'
        old = set(parent.glob('*-auto-r01'))
        result = command(['bash', str(source / 'demos' / name / 'run.sh')], cwd=source, timeout=None)
        execution['commands'].append(dict(scenario=name, **result))
        new = set(parent.glob('*-auto-r01')) - old
        require(len(new) <= 1, 'CLI produced multiple evidence directories')
        for folder in new:
            shutil.copytree(folder, staging / 'source' / folder.relative_to(source))
        (run / 'pg-execution.json').write_text(json.dumps(execution, indent=2))
        if result['exit_code'] != 0 or len(new) != 1:
            execution['error'] = name + ': CLI failed or did not produce one evidence directory'
            break
    after = command(anchor_command)
    (run / 'anchor-after.json').write_text(json.dumps(after, indent=2))
    execution['after'] = json.loads(after['stdout']) if after['exit_code'] == 0 else None
    (run / 'pg-execution.json').write_text(json.dumps(execution, indent=2))
    (staging / 'evidence/PG-EXECUTION.json').write_text(json.dumps(execution, indent=2))
    files = sorted(p for p in staging.rglob('*') if p.is_file())
    (staging / 'SHA256SUMS').write_text(''.join(sha(p.read_bytes()) + '  ' + p.relative_to(staging).as_posix() + '\n' for p in files))
    bundle = run / 'executed-pg-evidence.tar.gz'
    with tarfile.open(bundle, 'w:gz') as archive:
        archive.add(staging, arcname='.')
    require('error' not in execution, execution.get('error', 'P/G execution failed'))
    require(execution['before'] == execution['after'], 'P/G anchors/shared fixture changed; keep raw execution for diagnosis')
    return bundle
