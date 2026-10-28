#!/usr/bin/env python3
"""Replay reviewed manual blocks from immutable W1-Q/Việt/Phong snapshots."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def blocks(source, heading):
    text = source.read_text()
    sections = re.split(r'(?m)^(?=## )', text)
    section = next(s for s in sections if s.startswith(heading))
    result = re.findall(r'```bash\n(.*?)```', section, re.S)
    if not result:
        raise ValueError('No Bash blocks for ' + heading)
    return result


def verify_sources():
    manifest = json.loads((HERE / 'handoffs/sources.json').read_text())
    for item in manifest:
        data = (ROOT / item['snapshot_path']).read_bytes()
        actual = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        if actual != item['sha'] or hashlib.sha256(data).hexdigest() != item['sha256']:
            raise ValueError('Changed source snapshot: ' + item['snapshot_path'])


def build(existing_env=False):
    verify_sources()
    snapshots = HERE / 'handoffs'
    private = snapshots / '12/demos/private/manual.md'
    group = snapshots / '12/demos/group-share/manual.md'
    shared = snapshots / '11/demos/shared-dir/manual.md'
    setup = snapshots / 'main/scripts/common/week1-setup.md'
    verifier = snapshots / 'main/scripts/common/verify-week1-env.sh'
    quote = shlex.quote
    script = f'''#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
sudo() {{ command sudo -n "$@"; }}
check_policy() {{
  local actor=$1 policy policy_rc
  # sudo versions differ in -l's return code for an explicitly denied target.
  # Accept only a complete denial message, never exit status alone.
  set +x
  if policy=$(sudo -l -U "$actor" 2>&1); then policy_rc=0; else policy_rc=$?; fi
  set -x
  printf '%s\\nsudo_policy_exit=%s\\n' "$policy" "$policy_rc"
  (( policy_rc == 0 || policy_rc == 1 )) || return 2
  [[ "$policy" =~ ^User\\ ${{actor}}\\ is\\ not\\ allowed\\ to\\ run\\ sudo\\ on\\ [^[:space:]]+\\.$ ]] || return 2
}}
snapshot() {{
  local label=$1
  sudo python3 {quote(str(HERE / 'peer_state.py'))} > "$RUN_DIR/snapshots/$label.json" || return $?
  printf '\\n[%s]\\n' "$label" >> "$RUN_DIR/states.txt"
  cat "$RUN_DIR/snapshots/$label.json" >> "$RUN_DIR/states.txt"
}}
set -x
sudo true
'''
    if existing_env:
        script += '\nprintf "Reuse existing marked W1-Q environment; do not create accounts.\\n"\n'
    else:
        script += '\n'.join(blocks(setup, '## 3.'))
    script += f'\nsudo bash {quote(str(verifier))}\necho "environment_verify_exit=$?"\n'
    script += '''for actor in hdperm_alice hdperm_bob hdperm_outside; do
  sudo -u "$actor" -- id
  check_policy "$actor"
done
snapshot ENVIRONMENT
# New and resumed environments both require an untouched peer fixture set.
for name in private/secret.txt project/report.txt project/bob-new.txt project/bob-umask0022.txt shared/traversal shared/alice.txt shared/alice-renamed.txt shared/bob.txt shared/bob-renamed.txt; do
  sudo test ! -e "/srv/hdh-permissions-demo/$name"
  sudo test ! -L "/srv/hdh-permissions-demo/$name"
done
'''
    for source, cases in ((private, ('P01', 'P02', 'P03', 'P04')),
                          (group, ('G01', 'G02', 'G03')),
                          (shared, ('D01', 'D02', 'D03', 'D04'))):
        if source != shared:
            script += '\nset -e\n' + '\n'.join(blocks(source, '## 2.'))
        for case in cases:
            text = source.read_text()
            heading = next(h for h in re.findall(r'^## .*$', text, re.M) if f' {case} ' in h)
            commands = blocks(source, heading)
            # Shared cases combine preparation and operations in separate blocks.
            # Execute preparation with errexit; all expected-denial blocks without it.
            script += f'\nprintf "\\n===== {case} =====\\n"\nsnapshot {case}-entry\n'
            if source == shared and case != 'D04':
                script += 'set -e\n' + commands.pop(0) + f'\nsnapshot {case}-prepared\n'
            script += 'set +e\n'
            for actor in ('hdperm_alice', 'hdperm_bob', 'hdperm_outside'):
                script += f'sudo -u {actor} -- id || exit 2\n'
            for index, command in enumerate(commands):
                script += command + f'\nsnapshot {case}-block{index + 1} || exit 2\n'
            script += f'set -e\nsnapshot {case}-after\n'
        if source == group:
            script += 'set -e\n' + '\n'.join(blocks(group, '## 6.'))
            script += '\nsnapshot G03-umask0022\n'
    script += '\nprintf "Peer manual replay finished; reviewer must classify results.\\n"\n'
    return script


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dump', action='store_true', help='Print shell only; never run it')
    parser.add_argument('--existing-env', action='store_true',
                        help='Skip account creation; verify marked W1-Q environment and absent fixtures')
    args = parser.parse_args()
    script = build(existing_env=args.existing_env)
    if args.dump:
        print(script)
        return 0
    if os.geteuid() == 0:
        raise ValueError('Run as vuong; use sudo only at the password prompt')
    if subprocess.check_output(['systemd-detect-virt'], text=True).strip() != 'oracle':
        raise ValueError('This replay is approved for the selected VirtualBox VM only')
    # Authenticate before starting transcript: never capture a password in evidence.
    subprocess.run(['sudo', '-v'], check=True)
    init = subprocess.check_output(['python3', str(HERE / 'evidence.py'), 'init'], text=True)
    run = Path(init.strip())
    (run / 'snapshots').mkdir()
    path = run / 'replay.sh'
    path.write_text(script)
    (run / 'handoff-sources.json').write_bytes((HERE / 'handoffs/sources.json').read_bytes())
    with (run / 'metadata.txt').open('a') as stream:
        stream.write('replay_kind=peer_manual_blocks\n')
        stream.write(f'existing_env={args.existing_env}\n')
        stream.write('source_main=2d91c396c0ab66223d7beb37845cacc458e89130\n')
        stream.write('source_PR11=79c33095b4e608f51cbd40ff6cab3d97b1606d2d\n')
        stream.write('source_PR12=4a56506272227d3475416d0d8248981f411f9657\n')
        for file in (Path(__file__), HERE / 'peer_state.py', path):
            stream.write(f'sha256 {hashlib.sha256(file.read_bytes()).hexdigest()} {file}\n')
    (run / 'README.md').write_text('''# Peer manual replay on Vuong VM

Source blocks: PR #11 Phong, PR #12 Viet, main W1-Q; exact refs in metadata.txt.
Fresh fixture set required. Existing-env mode verifies the W1-Q marker/identities
and refuses existing scenario fixtures; it never recreates accounts or deletes data.
result.csv starts NOT_RUN and must be classified from the real transcript and snapshots
by the reviewer, including errors and incomplete cases. It is not a finished verdict.
metadata records local HEAD plus dirty status and source hashes; do not call HEAD clean
unless the recorded Git state actually was clean. No teammate PASS is copied here.
''')
    env = dict(os.environ, RUN_DIR=str(run))
    # Preserve the authenticating terminal's controlling TTY. Creating a new PTY
    # here would lose sudo's per-TTY timestamp and fail even after sudo -v.
    process = subprocess.Popen(['bash', str(path)], env=env, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    with (run / 'terminal.log').open('ab') as transcript:
        while True:
            chunk = os.read(process.stdout.fileno(), 65536)
            if not chunk:
                break
            transcript.write(chunk)
            transcript.flush()
            sys.stdout.buffer.write(chunk)
            sys.stdout.buffer.flush()
    returncode = process.wait()
    (run / 'replay-exit.txt').write_text(f'replay_exit={returncode}\n')
    print(f'\nEvidence: {run}\nSend this path back for review and final CSV/summary.')
    return returncode


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print('Replay error: ' + str(exc), file=sys.stderr)
        sys.exit(2)
