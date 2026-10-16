#!/usr/bin/env python3
"""Giữ cgroup qua mốc đầu/cuối; chỉ workload con có thể bị kernel OOM kill."""
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time


def atomic_json(path, value):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, allow_nan=False) + '\n')
    temporary.replace(path)


def read_score():
    return int(Path('/proc/self/oom_score_adj').read_text())


def exec_workload(spec):
    # systemd đặt -1000 cho wrapper. Con tự bỏ bảo vệ trước khi exec workload.
    Path('/proc/self/oom_score_adj').write_text('0\n')
    if read_score() != 0:
        raise RuntimeError('Workload chưa bỏ bảo vệ OOM')
    atomic_json(spec['control'] + '/worker-started.json',
                {'pid': os.getpid(), 'oom_score_adj': read_score()})
    os.execv(spec['argv'][0], spec['argv'])


def elapsed_from_log(path):
    values = re.findall(r'^elapsed_seconds=([0-9]+(?:\.[0-9]+)?)$',
                        Path(path).read_text(), re.MULTILINE)
    if len(values) != 1 or not math.isfinite(float(values[0])):
        raise ValueError('Thiếu hoặc trùng elapsed_seconds của workload CPU')
    return float(values[0])


def hold(spec):
    control = Path(spec['control'])
    if os.geteuid() == 0 or read_score() != -1000:
        raise RuntimeError('Wrapper phải chạy user thường và oom_score_adj=-1000')
    atomic_json(control / 'wrapper-ready.json',
                {'pid': os.getpid(), 'uid': os.getuid(), 'oom_score_adj': read_score()})
    deadline = time.monotonic() + 40
    while not (control / 'start.json').exists():
        if time.monotonic() >= deadline:
            raise TimeoutError('Không nhận start từ runner')
        time.sleep(.05)
    start = json.loads((control / 'start.json').read_text())
    output = Path(start['output'])
    ready = json.loads((output / 'ready.json').read_text())
    if ready['run_id'] != spec['run_id']:
        raise ValueError('ready run_id không khớp')
    # Đường dẫn log phải nằm đúng trong output đã được runner cấp.
    if (Path(ready['stdout_path']) != output / 'workload.stdout.log'
            or Path(ready['stderr_path']) != output / 'workload.stderr.log'):
        raise ValueError('Đường dẫn log không khớp')
    result = {'run_id': spec['run_id']}
    with Path(ready['stdout_path']).open('x') as out, Path(ready['stderr_path']).open('x') as err:
        proc = subprocess.Popen([sys.executable, str(Path(__file__).resolve()),
                                 '--exec', str(control / 'wrapper-spec.json')],
                                stdout=out, stderr=err)
        try:
            rc = proc.wait(timeout=spec['timeout'])
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            atomic_json(control / 'wrapper-error.json', {'error': 'workload_timeout'})
            # Không biến lần đo timeout thành finish hợp lệ.
            raise
    if rc < 0:
        result['signal'] = -rc
    else:
        result['exit_code'] = rc
    if rc == 0 and spec['workload'] == 'cpu':
        result['elapsed_seconds'] = elapsed_from_log(ready['stdout_path'])
    atomic_json(output / 'finish.json', result)
    # Chỉ runner bên ngoài được phép kết thúc wrapper sau khi collector thoát.
    deadline = time.monotonic() + 40
    while not (control / 'release').exists():
        if time.monotonic() >= deadline:
            raise TimeoutError('Không nhận release sau thu số liệu')
        time.sleep(.1)


def main():
    spec_path = Path(sys.argv[-1])
    spec = json.loads(spec_path.read_text())
    try:
        if len(sys.argv) == 3 and sys.argv[1] == '--exec':
            exec_workload(spec)
        else:
            hold(spec)
        return 0
    except Exception as exc:
        atomic_json(Path(spec['control']) / 'wrapper-error.json',
                    {'error': type(exc).__name__, 'detail': str(exc)})
        print(f'Wrapper: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
