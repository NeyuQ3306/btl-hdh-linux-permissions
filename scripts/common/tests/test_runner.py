"""Kiểm thử điều phối bằng dữ liệu giả; không phải bằng chứng cgroups thật."""
import csv
import importlib.util
import json
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

COMMON = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(COMMON))
import hold_workload as hold
import run_experiment as run


class ContractTests(unittest.TestCase):
    def test_cpu_mapping(self):
        args = run.arguments(['cpu', '50', '--iterations', '123'])
        config, spec = run.build_spec(args)
        self.assertEqual(config, 'quota50')
        self.assertEqual(spec['argv'][-2:], ['--iterations', '123'])
        self.assertEqual(spec['systemd_properties']['CPUQuota'], '50%')

    def test_memory_mapping(self):
        args = run.arguments(['memory', '200'])
        config, spec = run.build_spec(args)
        self.assertEqual(config, 'mem200m-noswap')
        self.assertEqual(spec['systemd_properties']['MemoryMax'], '200M')
        self.assertEqual(spec['systemd_properties']['MemorySwapMax'], '0')
        self.assertEqual(spec['systemd_properties']['OOMPolicy'], 'continue')
        self.assertEqual(spec['systemd_properties']['OOMScoreAdjust'], '-1000')

    def test_baseline_does_not_add_resource_limit(self):
        for workload in ['cpu', 'memory']:
            props = run.build_spec(run.arguments([workload, 'baseline']))[1]['systemd_properties']
            self.assertNotIn('CPUQuota', props)
            self.assertNotIn('MemoryMax', props)

    def test_reject_wrong_config_and_values(self):
        for argv in [['cpu', '200'], ['memory', '50'], ['cpu', '50', '--iterations', '0'],
                     ['memory', '200', '--mib', '1025'], ['cpu', '50', '--operator', '../bad'],
                     ['memory', '200', '--hold-seconds', '-1']]:
            with self.subTest(argv=argv), self.assertRaises(SystemExit):
                run.arguments(argv)

    def test_plan_has_no_side_effect(self):
        with patch.object(run, 'preflight', side_effect=AssertionError('must not run')):
            self.assertEqual(run.execute(run.arguments(['memory', '200', '--plan'])), 0)

    def test_wait_collector_death_and_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            class Dead:
                def poll(self): return 2
            with self.assertRaises(RuntimeError):
                run.wait_file(Path(tmp) / 'none', [Dead()], float('inf'))
            with self.assertRaises(TimeoutError):
                run.wait_file(Path(tmp) / 'none', [], 0)

    def test_elapsed_is_workload_value_and_requires_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'stdout'
            path.write_text('iterations=2\nelapsed_seconds=1.250000\n')
            self.assertEqual(hold.elapsed_from_log(path), 1.25)
            path.write_text('elapsed_seconds=1\nelapsed_seconds=2\n')
            with self.assertRaises(ValueError): hold.elapsed_from_log(path)


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.output = Path(self.tmp.name)

    def write(self, workload, config, finish, **changes):
        meta = {'outcome': {'data_status': 'complete', 'run_status': 'completed'},
                'observed_limits': {'cpu_max': '50000 100000' if config == 'quota50' else 'max 100000',
                    'memory_max': 209715200 if config == 'mem200m-noswap' else 'max',
                    'memory_swap_max': 0}}
        hold.atomic_json(self.output / 'metadata.json', meta)
        hold.atomic_json(self.output / 'finish.json', finish)
        row = dict(data_status='complete', nr_throttled_delta=5, throttled_usec_delta=100,
                   oom_kill_delta=1)
        row.update(changes)
        with (self.output / f'{workload}.csv').open('w') as f:
            writer = csv.DictWriter(f, fieldnames=list(row))
            writer.writeheader(); writer.writerow(row)

    def test_cpu_valid_and_no_throttling(self):
        args = run.arguments(['cpu', '50'])
        self.write('cpu', 'quota50', {'exit_code': 0})
        self.assertEqual(run.validate_evidence(self.output, args, 'quota50'), 'passed')
        self.write('cpu', 'quota50', {'exit_code': 0}, nr_throttled_delta=0)
        with self.assertRaises(RuntimeError): run.validate_evidence(self.output, args, 'quota50')

    def test_signal9_alone_is_not_oom(self):
        args = run.arguments(['memory', '200'])
        self.write('memory', 'mem200m-noswap', {'signal': 9}, oom_kill_delta=0)
        with self.assertRaises(RuntimeError): run.validate_evidence(self.output, args, 'mem200m-noswap')
        self.write('memory', 'mem200m-noswap', {'signal': 9})
        self.assertEqual(run.validate_evidence(self.output, args, 'mem200m-noswap'), 'passed')

    def test_memoryerror_not_oom_success(self):
        args = run.arguments(['memory', '200'])
        self.write('memory', 'mem200m-noswap', {'exit_code': 2})
        with self.assertRaises(RuntimeError): run.validate_evidence(self.output, args, 'mem200m-noswap')

    def test_baseline_must_finish(self):
        args = run.arguments(['memory', 'baseline'])
        self.write('memory', 'baseline', {'signal': 9})
        with self.assertRaises(RuntimeError): run.validate_evidence(self.output, args, 'baseline')


class WrapperTests(unittest.TestCase):
    def exercise(self, rc, workload='cpu', timeout=False):
        with tempfile.TemporaryDirectory() as tmp:
            control = Path(tmp) / 'control'; control.mkdir()
            output = Path(tmp) / 'output'; output.mkdir()
            hold.atomic_json(control / 'start.json', {'output': str(output)})
            hold.atomic_json(output / 'ready.json', {'run_id': 'test',
                'stdout_path': str(output / 'workload.stdout.log'),
                'stderr_path': str(output / 'workload.stderr.log')})
            (control / 'release').touch()
            spec = {'control': str(control), 'run_id': 'test', 'workload': workload, 'timeout': 1}
            class Child:
                killed = False
                def wait(self, timeout=None):
                    if timeout and timeout_flag: raise subprocess.TimeoutExpired('fixture', timeout)
                    return rc
                def kill(self): self.killed = True
            child = Child(); timeout_flag = timeout
            def popen(argv, stdout, stderr):
                self.assertTrue((control / 'wrapper-ready.json').exists())
                stdout.write('elapsed_seconds=2.500000\n')
                return child
            with patch.object(hold.os, 'geteuid', return_value=1000), patch.object(hold, 'read_score', return_value=-1000), patch.object(hold.subprocess, 'Popen', side_effect=popen):
                if timeout:
                    with self.assertRaises(subprocess.TimeoutExpired): hold.hold(spec)
                    self.assertFalse((output / 'finish.json').exists())
                    self.assertTrue(child.killed)
                    return None
                hold.hold(spec)
                return json.loads((output / 'finish.json').read_text())

    def test_cpu_finish(self):
        self.assertEqual(self.exercise(0), {'run_id':'test', 'exit_code':0, 'elapsed_seconds':2.5})

    def test_killed_memory_finish(self):
        self.assertEqual(self.exercise(-9, 'memory'), {'run_id':'test', 'signal':9})

    def test_timeout_has_no_fake_finish(self): self.exercise(0, timeout=True)

    def test_wrapper_requires_protection(self):
        with patch.object(hold.os, 'geteuid', return_value=1000), patch.object(hold, 'read_score', return_value=0):
            with self.assertRaises(RuntimeError): hold.hold({'control': '/unused'})


class LifecycleTests(unittest.TestCase):
    def exercise(self, failure=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ['workloads/cpu/cpu_work.py', 'tools/collect_metrics.py',
                         'scripts/common/run_experiment.py', 'scripts/common/hold_workload.py']:
                path = root / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_text('# fixture\n')
            events = []
            class Collector:
                rc = None
                def poll(self): return self.rc
                def wait(self, timeout=None):
                    events.append('collector-finished'); self.rc = 0; return 0
                def send_signal(self, sig): events.append('collector-interrupted'); self.rc = 2
                def kill(self): self.rc = -9
            collector = Collector()
            def popen(argv, **kwargs):
                events.append('collector-started')
                runid = argv[argv.index('--run-id')+1]
                out = root / 'results/raw/minh-quyen' / runid
                out.mkdir(parents=True)
                hold.atomic_json(out / 'ready.json', {'run_id':runid})
                return collector
            def wait_file(path, *args):
                if path.name == 'wrapper-ready.json': events.append('wrapper-waiting')
                if path.name == 'ready.json':
                    events.append('collector-ready')
                    if failure == 'interrupt': raise KeyboardInterrupt(signal.SIGINT)
                    if failure == 'collector': raise RuntimeError('collector failed')
                if path.name == 'finish.json': events.append('workload-finished')
            def command(argv, **kwargs):
                if 'systemd-run' in argv: events.append('unit-created')
                if 'stop' in argv:
                    events.append('unit-stopped')
                    if failure == 'cleanup': return subprocess.CompletedProcess(argv, 1, '', 'stop failed')
                stdout = 'LoadState=loaded\nActiveState=inactive\nMainPID=0\nControlGroup=\n'
                if failure == 'cleanup': stdout = 'LoadState=loaded\nActiveState=active\nMainPID=42\n'
                return subprocess.CompletedProcess(argv, 0, stdout, '')
            with patch.object(run, 'ROOT', root), patch.object(run, 'verify_oom_group'), patch.object(run.subprocess, 'Popen', side_effect=popen), patch.object(run, 'run_command', side_effect=command), patch.object(run, 'wait_file', side_effect=wait_file), patch.object(run, 'validate_evidence', return_value='passed'):
                args = run.arguments(['cpu', '50'])
                config, spec = run.build_spec(args)
                code = run.experiment(args, config, spec)
            report = json.loads(next(root.glob('results/raw/*/*/runner-result.json')).read_text())
            self.assertIn('unit-stopped', events)
            self.assertLess(events.index('collector-finished'), events.index('unit-stopped'))
            return code, report, events

    def test_normal_order(self):
        code, report, events = self.exercise()
        self.assertEqual(code, 0)
        self.assertEqual(report['cleanup'], 'completed')
        self.assertLess(events.index('collector-ready'), events.index('workload-finished'))

    def test_ctrl_c_stops_unit(self):
        code, report, events = self.exercise('interrupt')
        self.assertEqual(code, 130)
        self.assertIn('collector-interrupted', events)

    def test_collector_failure_stops_unit(self):
        self.assertEqual(self.exercise('collector')[0], 2)

    def test_cleanup_failure_not_pass(self):
        code, report, _ = self.exercise('cleanup')
        self.assertEqual(code, 2)
        self.assertEqual(report['cleanup'], 'failed')


if __name__ == '__main__': unittest.main()
