"""Regression checks for evidence integrity; no actual cgroup operations."""

import contextlib
from concurrent.futures import ThreadPoolExecutor
import csv
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import tempfile
import time
import unittest
from unittest.mock import patch


MODULE = Path(__file__).resolve().parents[1] / "collect_metrics.py"
SPEC = importlib.util.spec_from_file_location("collect_metrics", MODULE)
metrics = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(metrics)


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.mount = self.root / "cgroup"
        self.cg = self.mount / "system.slice/demo.service"
        self.cg.mkdir(parents=True)
        self.props = dict(Id="demo.service", LoadState="loaded", ActiveState="active",
                          SubState="running", ControlGroup="/system.slice/demo.service",
                          MainPID="123", InvocationID="abc", NRestarts="0",
                          Result="success", ExecMainCode="0", ExecMainStatus="0")
        self.spec = dict(argv=["python3", "work.py"], workload_parameters={}, systemd_properties={})
        self.spec_path = self.root / "spec.json"
        self.spec_path.write_text(json.dumps(self.spec))
        self.revision = dict(sha="a" * 40, dirty=False, status="", diff="", untracked=[])
        self.write_cgroup(100, 2, 10, 0, 0)
        for name, value in (("cpu.max", "50000 100000"), ("memory.max", "209715200"),
                            ("memory.swap.max", "0")):
            (self.cg / name).write_text(value + "\n")
        self.patches = [
            patch.object(metrics, "mount_info", return_value=(self.mount, "fixture mount")),
            patch.object(metrics, "systemd_show", side_effect=lambda *args: (
                self.props.copy(), "".join(f"{k}={v}\n" for k, v in self.props.items()))),
            patch.object(metrics, "membership", side_effect=lambda pid: (
                ("/outside", "0::/outside\n") if pid == "self" else
                ("/system.slice/demo.service", "0::/system.slice/demo.service\n"))),
            patch.object(metrics.Collector, "environment", lambda c: c.metadata.update(environment={"fixture": True})),
        ]
        for item in self.patches:
            item.start()
            self.addCleanup(item.stop)

    def write_cgroup(self, usage, throttled, usec, oom, killed):
        (self.cg / "cpu.stat").write_text(
            f"usage_usec {usage}\nnr_throttled {throttled}\nthrottled_usec {usec}\n")
        (self.cg / "memory.events").write_text(f"low 0\nhigh 0\nmax 0\noom {oom}\noom_kill {killed}\n")
        (self.cg / "memory.current").write_text("8192\n")

    def collector(self, workload="cpu", extra=()):
        argv = ["--unit", "demo.service", "--workload", workload, "--configuration", "baseline",
                "--run-spec", str(self.spec_path), "--output-root", str(self.root / "output"),
                "--interval", "0.001", "--timeout", "0.03"]
        if workload == "cpu":
            argv += ["--work-size", "100"]
        return metrics.Collector(metrics.arguments(argv + list(extra)), self.spec, self.revision)

    def finish(self, collector, change=None, signal=None):
        def action():
            self.assertTrue((collector.output / "ready.json").exists())
            if change:
                change()
            for name in ("workload.stdout.log", "workload.stderr.log"):
                (collector.output / name).write_text("fixture\n")
            message = dict(run_id=collector.run_id)
            message.update({"signal": signal} if signal else {"exit_code": 0, "elapsed_seconds": 1.25})
            metrics.atomic_json(collector.output / "finish.json", message)
            return original()
        original = collector.finish_message
        collector.finish_message = action

    def run_collector(self, collector):
        with contextlib.redirect_stdout(io.StringIO()):
            code = collector.run()
        metadata = json.loads((collector.output / "metadata.json").read_text())
        with (collector.output / f"{collector.args.workload}.csv").open() as file:
            rows = list(csv.DictReader(file))
        evidence_root = os.environ.get("METRICS_TEST_EVIDENCE_ROOT")
        if evidence_root:
            destination = Path(evidence_root) / self._testMethodName / collector.run_id
            shutil.copytree(collector.output, destination)
            metrics.atomic_json(destination / "evidence-kind.json", {
                "evidence_kind": "synthetic_fixture",
                "performance_result": False,
                "note": "Mocked systemd/cgroup and counters; not a real CPU/RAM measurement",
            })
        return code, metadata, rows

    def test_cpu_delta_and_raw_evidence(self):
        c = self.collector()
        self.finish(c, lambda: self.write_cgroup(600, 5, 80, 0, 0))
        code, meta, rows = self.run_collector(c)
        self.assertEqual(code, 0)
        self.assertEqual(rows[0]["usage_usec_delta"], "500")
        self.assertEqual(rows[0]["nr_throttled_delta"], "3")
        self.assertEqual(rows[0]["throttled_usec_delta"], "70")
        self.assertEqual(rows[0]["elapsed_seconds"], "1.25")
        self.assertEqual(meta["cgroup_path"], "/system.slice/demo.service")
        self.assertIn("usage_usec 100", (c.output / "snapshots/start.cpu.stat").read_text())
        self.assertIn("usage_usec 600", (c.output / "snapshots/end.cpu.stat").read_text())

    def test_ram_oom_delta_and_signal_are_not_success_exit(self):
        self.write_cgroup(100, 2, 10, 4, 2)
        c = self.collector("memory")
        self.finish(c, lambda: self.write_cgroup(100, 2, 10, 6, 3), signal=9)
        code, meta, rows = self.run_collector(c)
        self.assertEqual(code, 0)
        self.assertEqual(rows[0]["oom_delta"], "0")
        self.assertEqual(rows[-1]["oom_delta"], "2")
        self.assertEqual(rows[-1]["oom_kill_delta"], "1")
        self.assertEqual(meta["workload_result"]["signal"], 9)
        self.assertEqual(meta["outcome"]["cleanup_status"], "not_attempted")

    def test_collector_inside_target_is_rejected_before_ready(self):
        c = self.collector()
        with patch.object(metrics, "membership", return_value=("/system.slice/demo.service/child", "raw")):
            code, meta, _ = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "invalid")
        self.assertFalse((c.output / "ready.json").exists())

    def test_root_cgroup_is_rejected(self):
        self.props["ControlGroup"] = "/"
        c = self.collector()
        code, meta, _ = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "invalid")

    def test_wrong_workload_membership_is_rejected(self):
        c = self.collector()
        with patch.object(metrics, "membership", return_value=("/outside", "raw")):
            code, meta, _ = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "invalid")

    def test_restart_cannot_produce_a_cpu_delta(self):
        c = self.collector()
        self.finish(c, lambda: self.props.update(InvocationID="new"))
        code, meta, rows = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "invalid")
        self.assertEqual(rows[0]["usage_usec_delta"], "")

    def test_missing_final_counter_is_empty_not_zero(self):
        c = self.collector()
        self.finish(c, lambda: (self.cg / "cpu.stat").write_text("usage_usec 500\n"))
        code, meta, rows = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(rows[0]["nr_throttled_delta"], "")
        self.assertEqual(rows[0]["usage_usec_delta"], "400")
        self.assertEqual(meta["outcome"]["data_status"], "partial")

    def test_decreased_counter_is_invalid(self):
        c = self.collector()
        self.finish(c, lambda: self.write_cgroup(1, 0, 0, 0, 0))
        code, meta, rows = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "invalid")
        self.assertEqual(rows[0]["usage_usec_delta"], "")

    def test_disappeared_cgroup_preserves_start_evidence(self):
        c = self.collector()
        hidden = self.cg.with_name("removed")
        self.finish(c, lambda: self.cg.rename(hidden))
        code, meta, rows = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "partial")
        self.assertTrue((c.output / "snapshots/start.cpu.stat").exists())
        self.assertEqual(rows[0]["usage_usec_delta"], "")

    def test_limits_change_is_invalid(self):
        c = self.collector("memory")
        self.finish(c, lambda: (self.cg / "memory.max").write_text("max\n"))
        code, meta, rows = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "invalid")
        self.assertEqual(rows[-1]["memory_max_bytes"], "max")

    def test_timeout_does_not_use_last_poll_as_final(self):
        c = self.collector()
        code, meta, rows = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["run_status"], "timeout")
        self.assertEqual(rows[0]["usage_usec_delta"], "")
        self.assertEqual(rows[0]["elapsed_seconds"], "")

    def test_existing_run_directory_is_never_overwritten(self):
        c = self.collector()
        c.csv_file.close()
        c.log_file.close()
        c.args.run_id = c.run_id
        sentinel = c.output / "original.log"
        sentinel.write_text("keep me")
        with self.assertRaises(FileExistsError):
            metrics.Collector(c.args, self.spec, self.revision)
        self.assertEqual(sentinel.read_text(), "keep me")

    def test_mismatched_finish_is_invalid(self):
        c = self.collector()
        self.finish(c)
        original = c.finish_message
        def mismatch():
            original()
            metrics.atomic_json(c.output / "finish.json", {"run_id": "other", "exit_code": 0})
            return metrics.Collector.finish_message(c)
        c.finish_message = mismatch
        code, meta, _ = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "invalid")

    def test_missing_start_counter_never_releases_workload(self):
        (self.cg / "cpu.stat").write_text("usage_usec 100\n")
        c = self.collector()
        code, meta, _ = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertFalse((c.output / "ready.json").exists())
        self.assertEqual(meta["outcome"]["data_status"], "invalid")

    def test_unit_not_found_never_emits_ready(self):
        self.props.update(LoadState="not-found", ActiveState="inactive", ControlGroup="", MainPID="0")
        c = self.collector()
        code, meta, rows = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "invalid")
        self.assertFalse((c.output / "ready.json").exists())
        self.assertEqual(rows[0]["usage_usec_delta"], "")

    def test_cpu_read_permission_denied_preserves_partial_evidence(self):
        c = self.collector()
        deny = [False]
        self.finish(c, lambda: deny.__setitem__(0, True))
        original = Path.read_text
        def guarded(path, *args, **kwargs):
            if path == self.cg / "cpu.stat" and deny[0]:
                raise PermissionError("fixture permission denied")
            return original(path, *args, **kwargs)
        with patch.object(Path, "read_text", autospec=True, side_effect=guarded):
            code, meta, rows = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "partial")
        self.assertEqual(rows[0]["usage_usec_delta"], "")
        self.assertTrue((c.output / "snapshots/start.cpu.stat").is_file())
        self.assertIn("fixture permission denied", (c.output / "collector.log").read_text())

    def test_malformed_cpu_counter_keeps_raw_input(self):
        c = self.collector()
        self.finish(c, lambda: (self.cg / "cpu.stat").write_text("usage_usec broken\n"))
        code, meta, rows = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "partial")
        self.assertEqual(rows[0]["usage_usec_delta"], "")
        self.assertEqual((c.output / "snapshots/end.cpu.stat").read_text(), "usage_usec broken\n")

    def test_missing_ram_limit_is_partial_not_a_limit_change(self):
        c = self.collector("memory")
        self.finish(c, lambda: (self.cg / "memory.max").unlink())
        code, meta, rows = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "partial")
        self.assertEqual(rows[-1]["memory_max_bytes"], "")
        self.assertEqual(rows[-1]["data_status"], "partial")

    def test_missing_ram_current_is_empty_not_zero(self):
        c = self.collector("memory")
        self.finish(c, lambda: (self.cg / "memory.current").unlink())
        code, meta, rows = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "partial")
        self.assertEqual(rows[-1]["memory_current_bytes"], "")

    def test_systemd_query_error_is_logged(self):
        c = self.collector()
        with patch.object(metrics, "systemd_show", side_effect=RuntimeError("fixture bus failure")):
            code, meta, _ = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertEqual(meta["outcome"]["data_status"], "invalid")
        self.assertFalse((c.output / "ready.json").exists())
        self.assertIn("fixture bus failure", (c.output / "collector.log").read_text())

    def test_finish_before_ready_is_rejected(self):
        c = self.collector()
        metrics.atomic_json(c.output / "finish.json", {"run_id": c.run_id, "exit_code": 0})
        code, meta, _ = self.run_collector(c)
        self.assertEqual(code, 2)
        self.assertFalse((c.output / "ready.json").exists())
        self.assertEqual(meta["outcome"]["data_status"], "invalid")

    def test_file_handshake_with_separate_runner(self):
        c = self.collector(extra=("--timeout", "2"))
        def runner():
            deadline = time.monotonic() + 2
            while not (c.output / "ready.json").exists():
                if time.monotonic() >= deadline:
                    raise AssertionError("Collector did not become ready")
                time.sleep(0.001)
            ready = json.loads((c.output / "ready.json").read_text())
            self.assertTrue((c.output / "snapshots/start.cpu.stat").is_file())
            self.write_cgroup(900, 7, 100, 0, 0)
            Path(ready["stdout_path"]).write_text("finished\n")
            Path(ready["stderr_path"]).write_text("")
            metrics.atomic_json(c.output / "finish.json", dict(
                run_id=ready["run_id"], exit_code=0, elapsed_seconds=0.2))
        with ThreadPoolExecutor(max_workers=1) as pool:
            task = pool.submit(runner)
            code, meta, rows = self.run_collector(c)
            task.result(timeout=3)
        self.assertEqual(code, 0)
        self.assertEqual(rows[0]["usage_usec_delta"], "800")
        self.assertEqual(meta["workload_result"]["elapsed_seconds"], 0.2)


if __name__ == "__main__":
    unittest.main()
