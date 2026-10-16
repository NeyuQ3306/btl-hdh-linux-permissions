#!/usr/bin/env python3
"""Runner CPU/RAM của Quyền, dùng nguyên workload và collector đã bàn giao."""
import argparse
import csv
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid

from hold_workload import atomic_json

ROOT = Path(__file__).resolve().parents[2]


def positive(value):
    value = int(value)
    if value <= 0:
        raise argparse.ArgumentTypeError('Phải là số nguyên dương')
    return value


def arguments(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workload', choices=['cpu', 'memory'])
    parser.add_argument('configuration', help='CPU: baseline/50; RAM: baseline/200')
    parser.add_argument('--iterations', type=positive, default=50_000_000)
    parser.add_argument('--mib', type=positive, default=400)
    parser.add_argument('--block-mib', type=positive, default=10)
    parser.add_argument('--hold-seconds', type=int, default=5)
    parser.add_argument('--operator', default='minh-quyen')
    parser.add_argument('--repeat', type=positive, default=1)
    parser.add_argument('--timeout', type=positive, default=120)
    parser.add_argument('--plan', action='store_true', help='Chỉ in cấu hình, không chạy tải')
    args = parser.parse_args(argv)
    allowed = ['baseline', '50'] if args.workload == 'cpu' else ['baseline', '200']
    if args.configuration not in allowed:
        parser.error('Cấu hình không hợp lệ cho workload')
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', args.operator):
        parser.error('--operator phải là tên không dấu, chữ thường, số, gạch ngang')
    if not 1 <= args.mib <= 1024 or args.block_mib > args.mib or not 0 <= args.hold_seconds <= 60:
        parser.error('RAM: mib 1..1024, block-mib <= mib, hold-seconds 0..60')
    tokens = argv if argv is not None else sys.argv[1:]
    irrelevant = ['--mib', '--block-mib', '--hold-seconds'] if args.workload == 'cpu' else ['--iterations']
    if any(token.split('=')[0] in irrelevant for token in tokens):
        parser.error('Tham số không thuộc workload đã chọn')
    if args.timeout > 600:
        parser.error('--timeout tối đa 600 giây')
    return args


def run_command(argv, check=True, timeout=15):
    result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    if check and result.returncode:
        raise RuntimeError(f'{argv[0]}: {result.stderr.strip() or result.stdout.strip()}')
    return result


def build_spec(args):
    config = ('baseline' if args.configuration == 'baseline' else
              'quota50' if args.workload == 'cpu' else 'mem200m-noswap')
    properties = {'Type': 'exec', 'Restart': 'no', 'KillMode': 'control-group',
                  'TimeoutStopSec': '10s', 'RuntimeMaxSec': f'{args.timeout + 90}s',
                  'OOMPolicy': 'continue', 'OOMScoreAdjust': '-1000',
                  'CPUAccounting': 'yes', 'CPUWeight': '100', 'MemoryAccounting': 'yes'}
    if args.workload == 'cpu':
        parameters = {'iterations': args.iterations}
        command = [sys.executable, str(ROOT / 'workloads/cpu/cpu_work.py'),
                   '--iterations', str(args.iterations)]
        if config == 'quota50':
            properties['CPUQuota'] = '50%'
    else:
        parameters = {'mib': args.mib, 'block_mib': args.block_mib, 'hold_seconds': args.hold_seconds}
        command = [sys.executable, str(ROOT / 'workloads/memory/memory_work.py'),
                   '--mib', str(args.mib), '--block-mib', str(args.block_mib),
                   '--hold-seconds', str(args.hold_seconds)]
        if config != 'baseline':
            properties.update(MemoryMax='200M', MemorySwapMax='0')
    return config, {'argv': command, 'workload_parameters': parameters,
                    'systemd_properties': properties}


def preflight(spec):
    if os.geteuid() == 0:
        raise RuntimeError('Chạy bằng tài khoản thường, không sudo trước run_demo.sh')
    if Path('/proc/1/comm').read_text().strip() != 'systemd':
        raise RuntimeError('PID 1 không phải systemd; hãy dùng Ubuntu VM')
    run_command(['systemd-detect-virt', '--vm'])
    for name in ('sudo', 'systemctl', 'systemd-run', 'git'):
        if not shutil.which(name):
            raise RuntimeError(f'Thiếu {name}')
    for name in (spec['argv'][1], ROOT / 'tools/collect_metrics.py'):
        if not Path(name).is_file():
            raise RuntimeError(f'Thiếu dependency: {name}')
    if not Path('/sys/fs/cgroup/cgroup.controllers').is_file():
        raise RuntimeError('Chưa có cgroups v2')
    run_command(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'])
    # Chỉ hỏi mật khẩu một lần ở terminal, trước khi tạo unit.
    subprocess.run(['sudo', '-v'], check=True)


def wait_file(path, processes, deadline, error_path=None):
    while not path.exists():
        if error_path and error_path.exists():
            raise RuntimeError(error_path.read_text())
        if any(p.poll() is not None for p in processes):
            raise RuntimeError(f'Tiến trình kết thúc trước {path.name}')
        if time.monotonic() >= deadline:
            raise TimeoutError(f'Hết thời gian chờ {path.name}')
        time.sleep(.05)


def validate_evidence(output, args, config):
    meta = json.loads((output / 'metadata.json').read_text())
    finish = json.loads((output / 'finish.json').read_text())
    if meta['outcome']['data_status'] != 'complete' or meta['outcome']['run_status'] != 'completed':
        raise RuntimeError('Collector chưa có dữ liệu đầy đủ')
    limits = meta['observed_limits']
    quota, period = limits['cpu_max'].split()
    if args.workload == 'cpu':
        with (output / 'cpu.csv').open(newline='', encoding='utf-8') as stream:
            rows = list(csv.DictReader(stream))
        if len(rows) != 1 or rows[0]['data_status'] != 'complete' or finish.get('exit_code') != 0:
            raise RuntimeError('CPU chưa hoàn thành hợp lệ')
        if config == 'quota50':
            if quota == 'max' or int(quota) * 2 != int(period):
                raise RuntimeError('cpu.max không đúng quota 50%')
            if int(rows[0]['nr_throttled_delta']) <= 0 or int(rows[0]['throttled_usec_delta']) <= 0:
                raise RuntimeError('Chưa có throttling; tăng iterations rồi đo lại')
        elif quota != 'max':
            raise RuntimeError('CPU baseline có quota tại unit')
    else:
        with (output / 'memory.csv').open(newline='', encoding='utf-8') as stream:
            rows = list(csv.DictReader(stream))
        if not rows or any(r['data_status'] != 'complete' for r in rows):
            raise RuntimeError('CSV RAM chưa đầy đủ')
        if config == 'baseline':
            if limits['memory_max'] != 'max' or finish.get('exit_code') != 0:
                raise RuntimeError('RAM baseline không hoàn thành hoặc có trần tại unit')
        elif (limits['memory_max'] != 209715200 or limits['memory_swap_max'] != 0
              or finish.get('signal') != 9 or int(rows[-1]['oom_kill_delta']) <= 0):
            raise RuntimeError('Chưa đủ bằng chứng SIGKILL và oom_kill trong cấu hình RAM 200M')
    return 'passed'


def interrupted(signum, frame):
    raise KeyboardInterrupt(signum)


def execute(args):
    config, spec = build_spec(args)
    if args.plan:
        print(json.dumps(spec, indent=2, ensure_ascii=False))
        return 0
    preflight(spec)
    spec['source_sha256'] = source_hashes(spec)
    # Khóa theo user để tránh hai phép đo đồng thời gây nhiễu; kernel nhả khi chết.
    lock_path = Path(tempfile.gettempdir()) / f'cg-demo-{os.getuid()}.lock'
    lock_fd = os.open(lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(lock_fd, 'w') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError('Đang có demo của tài khoản này chạy')
        return experiment(args, config, spec)


def verify_oom_group(unit):
    cg = run_command(['systemctl', 'show', unit, '-p', 'ControlGroup', '--value']).stdout.strip()
    if not cg.startswith('/') or cg == '/' or any(p in ('.', '..') for p in cg.split('/')[1:]):
        raise RuntimeError('ControlGroup không hợp lệ')
    base = Path('/sys/fs/cgroup') / cg.lstrip('/')
    if base.resolve() != base or (base / 'memory.oom.group').read_text().strip() != '0':
        raise RuntimeError('Cần memory.oom.group=0 để giữ wrapper qua OOM')


def source_hashes(spec):
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [Path(spec['argv'][1]), ROOT / 'tools/collect_metrics.py',
                      ROOT / 'scripts/common/run_experiment.py', ROOT / 'scripts/common/hold_workload.py']}


def experiment(args, config, spec):
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    run_id = f'{stamp}-{args.operator}-{args.workload}-{config}-r{args.repeat:02d}'
    output = ROOT / 'results/raw' / args.operator / run_id
    if output.exists():
        raise RuntimeError('run-id đã tồn tại')
    unit = f'cg-demo-{args.workload}-{uuid.uuid4().hex}.service'
    control = Path(tempfile.mkdtemp(prefix='cg-demo-'))
    collector = None
    log_handle = None
    created = False
    code = 2
    report = {'run_id': run_id, 'unit': unit, 'evidence_kind': 'real_demo',
              'validation': 'failed', 'cleanup': 'not_attempted'}
    old_handlers = {s: signal.signal(s, interrupted) for s in (signal.SIGINT, signal.SIGTERM)}
    try:
        atomic_json(control / 'run-spec.json', spec)
        atomic_json(control / 'wrapper-spec.json', dict(spec, control=str(control),
                    run_id=run_id, workload=args.workload, timeout=args.timeout))
        argv = ['sudo', '-n', 'systemd-run', '--quiet', f'--unit={unit}',
                f'--uid={pwd.getpwuid(os.getuid()).pw_name}', f'--working-directory={ROOT}']
        for key, value in spec['systemd_properties'].items():
            argv += ['-p', f'{key}={value}']
        argv += [sys.executable, str(ROOT / 'scripts/common/hold_workload.py'),
                 str(control / 'wrapper-spec.json')]
        # Tên UUID thuộc lần chạy này; cleanup cả khi lệnh khởi tạo bị timeout.
        created = True
        run_command(argv)
        deadline = time.monotonic() + 30
        wait_file(control / 'wrapper-ready.json', [], deadline, control / 'wrapper-error.json')
        verify_oom_group(unit)
        log_handle = (control / 'collector-process.log').open('w')
        collector_argv = [sys.executable, str(ROOT / 'tools/collect_metrics.py'),
            '--unit', unit, '--workload', args.workload, '--configuration', config,
            '--operator', args.operator, '--repeat', str(args.repeat), '--run-id', run_id,
            '--run-spec', str(control / 'run-spec.json'), '--timeout', str(args.timeout + 10)]
        if args.workload == 'cpu':
            collector_argv += ['--work-size', str(args.iterations)]
        collector = subprocess.Popen(collector_argv, stdout=log_handle, stderr=log_handle,
                                     start_new_session=True)
        wait_file(output / 'ready.json', [collector], time.monotonic() + 30,
                  control / 'wrapper-error.json')
        ready = json.loads((output / 'ready.json').read_text())
        if ready['run_id'] != run_id:
            raise RuntimeError('Collector ready không khớp run-id')
        atomic_json(control / 'start.json', {'output': str(output)})
        wait_file(output / 'finish.json', [collector], time.monotonic() + args.timeout + 5,
                  control / 'wrapper-error.json')
        collector_rc = collector.wait(timeout=20)
        report['collector_exit_code'] = collector_rc
        if collector_rc:
            raise RuntimeError('Collector thất bại; xem collector.log')
        report['validation'] = validate_evidence(output, args, config)
        code = 0
    except KeyboardInterrupt as exc:
        code = 143 if exc.args and exc.args[0] == signal.SIGTERM else 130
        report['error'] = 'interrupted'
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as exc:
        report['error'] = f'{type(exc).__name__}: {exc}'
        print(report['error'], file=sys.stderr)
    finally:
        # Không để Ctrl+C lần hai cắt ngang cleanup; systemd RuntimeMaxSec là dự phòng.
        for s in old_handlers:
            signal.signal(s, signal.SIG_IGN)
        if collector is not None and collector.poll() is None:
            collector.send_signal(signal.SIGINT)
            try:
                collector.wait(timeout=10)
            except subprocess.TimeoutExpired:
                collector.kill()
                collector.wait()
        if log_handle:
            log_handle.close()
        # Thu trạng thái trước khi dừng đúng unit của run này.
        cleanup_errors = []
        if created:
            try:
                before = run_command(['systemctl', 'show', unit, '-p', 'ActiveState', '-p', 'ControlGroup',
                                      '-p', 'MainPID', '-p', 'Result', '-p', 'OOMPolicy'], check=False)
                report['before_cleanup'] = before.stdout
                cg = next((line.split('=', 1)[1] for line in before.stdout.splitlines()
                           if line.startswith('ControlGroup=')), '')
                # Wrapper chỉ được giải phóng sau khi collector đã đóng dữ liệu.
                (control / 'release').touch()
                stop = run_command(['sudo', '-n', 'systemctl', 'stop', unit], check=False, timeout=20)
                after = run_command(['systemctl', 'show', unit, '-p', 'LoadState', '-p', 'ActiveState',
                                     '-p', 'MainPID'], check=False)
                report['after_cleanup'] = after.stdout
                props = dict(line.split('=', 1) for line in after.stdout.splitlines() if '=' in line)
                inactive = props.get('ActiveState') in ('inactive', 'failed') and props.get('MainPID') == '0'
                if not inactive:
                    cleanup_errors.append('Không xác minh được unit đã dừng')
                if stop.returncode and props.get('LoadState') != 'not-found':
                    cleanup_errors.append(stop.stderr.strip() or 'systemctl stop thất bại')
                if cg.startswith('/') and cg != '/' and '..' not in cg.split('/'):
                    events = Path('/sys/fs/cgroup') / cg.lstrip('/') / 'cgroup.events'
                    if events.exists() and 'populated 1' in events.read_text():
                        cleanup_errors.append('Cgroup vẫn còn tiến trình')
                elif cg:
                    cleanup_errors.append('ControlGroup không hợp lệ khi kiểm tra cleanup')
                # Chỉ xóa trạng thái failed sau khi đã lưu, đúng tên unit hiện tại.
                run_command(['sudo', '-n', 'systemctl', 'reset-failed', unit], check=False)
            except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
                cleanup_errors.append(str(exc))
        report['cleanup'] = 'failed' if cleanup_errors else 'completed'
        report['cleanup_errors'] = cleanup_errors
        if cleanup_errors:
            code = 2
        output.mkdir(parents=True, exist_ok=True)
        for name in ['collector-process.log', 'wrapper-ready.json', 'worker-started.json', 'wrapper-error.json']:
            if (control / name).exists():
                shutil.copyfile(control / name, output / name)
        report['source_sha256'] = source_hashes(spec)
        if spec.get('source_sha256') and spec['source_sha256'] != report['source_sha256']:
            report['validation'] = 'failed'
            report['error'] = 'Source changed during run'
            code = 2
        report['runner_exit_code'] = code
        atomic_json(output / 'runner-result.json', report)
        shutil.rmtree(control)
        for s, handler in old_handlers.items():
            signal.signal(s, handler)
    print(f'Kết quả: {output}')
    print('PASS: bằng chứng và cleanup đạt.' if code == 0 else 'Chưa đạt; đọc runner-result.json và log.')
    return code


def main(argv=None):
    args = arguments(argv)
    try:
        return execute(args)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f'Lỗi: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
