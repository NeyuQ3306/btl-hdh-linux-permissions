"""Read-only source audit; run from repository root. Never runs VM scenarios."""
import argparse
import ast
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path.cwd()
OUT = Path(__file__).resolve().parent
PIN = 'af9a505d2c0c9ae5b6f3486034de9c5584ff881d'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', required=True, help='New directory for reproduced outputs')
DEST = Path(parser.parse_args().output).resolve()
DEST.mkdir(parents=True, exist_ok=False)

def blob(path):
    raw = path.read_bytes()
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()

def same(current, reference):
    a, b = ROOT / current, ROOT / reference
    return dict(path=current, reference=reference, current_blob=blob(a),
                reference_blob=blob(b), equal=a.read_bytes() == b.read_bytes())

manifest = json.loads((OUT / 'main-tree.json').read_text())
# The PR updates these two living handoff documents; all other baseline blobs
# must still match when this audit is reproduced on the PR branch.
mutable = ['tests/manual/HANDOFF.md', 'results/summary/week-1.md']
manifest = [x for x in manifest if x['path'] not in mutable]
failures = [x['path'] for x in manifest if blob(ROOT / x['path']) != x['sha']]
assert not failures, failures
rows = []
for scenario, handoff in [('private', '12'), ('shared-dir', '11')]:
    p = f'demos/{scenario}/manual.md'
    rows.append(same(p, f'tests/manual/handoffs/{handoff}/{p}'))
p = 'demos/group-share/manual.md'
rows.append(same(p, 'results/raw/dai-vuong/20261024-094838-main-report-r01/manual.md'))
for p in ['scripts/common/week1-setup.md', 'scripts/common/verify-week1-env.sh']:
    rows.append(same(p, f'tests/manual/handoffs/main/{p}'))
for name in ['evidence.py', 'fixtures.py', 'peer_state.py', 'replay_handoffs.py']:
    p = f'tests/manual/{name}'
    rows.append(same(p, f'results/raw/dai-vuong/20261021-231610-manual-r01/execution-source/{p}'))
rows.append(same('tests/manual/verify_main_report.py',
                 'results/raw/dai-vuong/20261024-094838-main-report-r01/runner.py'))
assert all(x['equal'] for x in rows), rows
a = (ROOT / 'tests/manual/handoffs/main/docs/interface.md').read_text()
b = (ROOT / 'docs/interface.md').read_text()
diff = ''.join(difflib.unified_diff(a.splitlines(True), b.splitlines(True),
                                 fromfile='W1-Q 2d91c39', tofile=PIN))
(DEST / 'interface.diff').write_text(diff)
assert a.splitlines()[:-1] == b.splitlines()[:-1]
compare = json.loads((OUT / 'compare-dccdee4.json').read_text())
assert compare['head'] == PIN and compare['behind_by'] == 0
runtime_changes = [x['filename'] for x in compare['files']
                   if x['filename'].startswith(('demos/', 'scripts/')) or x['filename'] == 'docs/interface.md']
assert not runtime_changes, runtime_changes
checks = []
for args in [['python3', 'tests/manual/test_helpers.py'],
             ['python3', 'tests/manual/test_peer_replay.py']]:
    run = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    checks.append(dict(command=args, returncode=run.returncode, stdout=run.stdout, stderr=run.stderr))
    assert run.returncode == 0, checks[-1]
python_count = bash_count = manual_blocks = 0
for folder in ['scripts', 'demos', 'tests']:
    for p in sorted((ROOT / folder).rglob('*.py')):
        ast.parse(p.read_text(), filename=str(p)); python_count += 1
    for p in sorted((ROOT / folder).rglob('*.sh')):
        subprocess.run(['bash', '-n', str(p)], check=True); bash_count += 1
for p in sorted((ROOT / 'demos').glob('*/manual.md')):
    for block in re.findall(r'```bash\n(.*?)```', p.read_text(), re.S):
        subprocess.run(['bash', '-n'], input=block, text=True, check=True); manual_blocks += 1
checksum_files = []
for p in sorted((ROOT / 'results/raw/dai-vuong').glob('*/SHA256SUMS')):
    if p.parent == OUT:
        continue
    for line in p.read_text().splitlines():
        if not line.strip(): continue
        expected, relative = line.split(maxsplit=1)
        target = p.parent / relative.lstrip('*')
        assert hashlib.sha256(target.read_bytes()).hexdigest() == expected, str(target)
    checksum_files.append(str(p.relative_to(ROOT)))
result = dict(kind='source_audit_not_vm_execution', pinned_main=PIN,
              verified_main_blobs=len(manifest), excluded_living_documents=mutable, source_comparisons=rows,
              interface_change='Only final progress sentence; contract lines identical',
              runtime_changes_since_guard_source=runtime_changes,
              checks=checks, python_ast_files=python_count, bash_files=bash_count,
              manual_bash_blocks=manual_blocks, historical_checksum_manifests=checksum_files,
              new_vm_runs=0, conclusion='Source continuity confirmed; no changed runtime requires VM rerun')
(DEST / 'audit.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: v for k, v in result.items() if k not in ['checks', 'source_comparisons']}, ensure_ascii=False, indent=2))
