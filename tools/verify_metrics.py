#!/usr/bin/env python3
"""Save tool-check evidence; never start workloads or modify systemd units."""

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import unittest
import uuid

import collect_metrics as metrics


def run_command(argv, log):
    try:
        result = subprocess.run(argv, cwd=metrics.ROOT, capture_output=True,
                                text=True, timeout=15)
        data = dict(argv=argv, returncode=result.returncode,
                    stdout=result.stdout, stderr=result.stderr)
    except (OSError, subprocess.TimeoutExpired) as exc:
        data = dict(argv=argv, returncode=None, stdout="", stderr=str(exc))
    metrics.atomic_json(log, data)
    return data


class EvidenceResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cases = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.cases.append((test.id(), "PASS"))

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.cases.append((test.id(), "FAIL"))

    def addError(self, test, err):
        super().addError(test, err)
        self.cases.append((test.id(), "FAIL"))

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.cases.append((test.id(), "BLOCKED"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=metrics.ROOT / "results/raw/dai-vuong")
    parser.add_argument("--summary-root", type=Path, default=metrics.ROOT / "results/summary")
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    run_id = stamp + "-dai-vuong-verification-toolchecks-r01"
    revision = metrics.git_revision()
    output = args.output_root.resolve() / run_id
    output.mkdir(parents=True, exist_ok=False)
    args.summary_root.mkdir(parents=True, exist_ok=True)
    started = metrics.utc_now()
    rows = []

    def case(name, kind, status, expected, observed, path):
        rows.append(dict(case_id=name, evidence_kind=kind, status=status,
                         expected=expected, observed=observed, run_id=run_id,
                         commit_sha=revision["sha"], evidence_path=str(path)))

    (output / "README.md").write_text(
        "# Bằng chứng kiểm tra công cụ\n\n"
        "Không phải kết quả đo hiệu năng CPU/RAM.\n\n"
        "- `fixtures/`: số liệu giả để kiểm thử lỗi và tính delta; không dùng so sánh hiệu năng.\n"
        "- `negative-probe/`: bộ thu thật truy vấn unit cố ý không tồn tại, không chạy workload.\n"
        "- `preflight-*.json`: quan sát thật, không thay đổi cấu hình hệ thống.\n"
        "- `source-snapshot/`: nguồn dùng trong lần kiểm tra; SHA256SUMS kiểm tra nội dung.\n"
        "- `verification.json`: metadata kiểm tra, khác schema metadata đo CPU/RAM.\n",
        encoding="utf-8")
    (output / "git-status.txt").write_text(revision["status"], encoding="utf-8")
    (output / "source.patch").write_text(revision["diff"], encoding="utf-8")
    source_files = sorted((metrics.ROOT / "tools").rglob("*.py"))
    source_files += [metrics.ROOT / "docs/data-format.md", metrics.ROOT / "tools/README.md"]
    for source in source_files:
        target = output / "source-snapshot" / source.relative_to(metrics.ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)

    preflight = {}
    for name, argv in {
        "pid1": ["ps", "-p", "1", "-o", "comm="],
        "systemd": ["systemctl", "is-system-running"],
        "virtualization": ["systemd-detect-virt"],
        "mount": ["findmnt", "-n", "-t", "cgroup2", "-o", "TARGET,FSROOT,FSTYPE"],
    }.items():
        preflight[name] = run_command(argv, output / f"preflight-{name}.json")

    # Save every fixture with an explicit synthetic label before temp cleanup.
    prior = os.environ.get("METRICS_TEST_EVIDENCE_ROOT")
    os.environ["METRICS_TEST_EVIDENCE_ROOT"] = str(output / "fixtures")
    try:
        suite = unittest.defaultTestLoader.discover(str(metrics.ROOT / "tools/tests"))
        with (output / "unittest.log").open("x", encoding="utf-8") as log:
            result = unittest.TextTestRunner(stream=log, verbosity=2,
                                             resultclass=EvidenceResult).run(suite)
    finally:
        if prior is None:
            os.environ.pop("METRICS_TEST_EVIDENCE_ROOT", None)
        else:
            os.environ["METRICS_TEST_EVIDENCE_ROOT"] = prior
    for name, status in result.cases:
        case(name, "synthetic_fixture", status, "Assertions pass with mocked counters",
             "See unittest.log; fixture values are not measurements", output / "unittest.log")

    # Query a unique nonexistent name. Never create/start/stop a unit.
    unit = f"cgroups-metrics-missing-{uuid.uuid4().hex}.service"
    lookup = run_command(["systemctl", "show", "--property=LoadState", "--value", "--", unit],
                         output / "missing-unit-lookup.json")
    if lookup["stdout"].strip() == "not-found":
        spec = output / "negative-run-spec.json"
        metrics.atomic_json(spec, dict(argv=["NOT_EXECUTED"], workload_parameters={}, systemd_properties={}))
        probe = run_command([sys.executable, str(metrics.ROOT / "tools/collect_metrics.py"),
                             "--unit", unit, "--workload", "cpu", "--configuration", "missingunit",
                             "--work-size", "1", "--run-spec", str(spec),
                             "--output-root", str(output / "negative-probe")], output / "negative-probe-command.json")
        metadata_paths = list((output / "negative-probe").rglob("metadata.json"))
        passed = False
        if len(metadata_paths) == 1:
            probe_meta = json.loads(metadata_paths[0].read_text())
            with metadata_paths[0].with_name("cpu.csv").open() as file:
                cpu_rows = list(csv.DictReader(file))
            passed = (probe["returncode"] == 2
                      and probe_meta["outcome"]["data_status"] == "invalid"
                      and not metadata_paths[0].with_name("ready.json").exists()
                      and len(cpu_rows) == 1 and cpu_rows[0]["usage_usec_delta"] == "")
            metrics.atomic_json(metadata_paths[0].with_name("evidence-kind.json"), dict(
                evidence_kind="real_negative_probe", performance_result=False,
                note="Actual systemd query for a deliberately nonexistent unit; no workload ran"))
        case("real-systemd-missing-unit", "real_negative_probe", "PASS" if passed else "FAIL",
             "Exit 2, invalid metadata, no ready, empty CPU delta",
             f"Collector exit={probe['returncode']}; metadata files={len(metadata_paths)}",
             output / "negative-probe-command.json")
    else:
        case("real-systemd-missing-unit", "real_negative_probe", "BLOCKED",
             "systemd confirms LoadState=not-found",
             lookup["stderr"] or lookup["stdout"], output / "missing-unit-lookup.json")

    # Existence of systemd alone is insufficient: team workloads/runner are required.
    inputs = ["workloads/cpu/cpu_work.py", "scripts/run_demo.sh"]
    missing = [name for name in inputs if not (metrics.ROOT / name).is_file()]
    memory_sources = list((metrics.ROOT / "workloads/memory").glob("*.py"))
    if not memory_sources:
        missing.append("workloads/memory/*.py")
    reason = "Missing: " + ", ".join(missing) if missing else "Runner protocol and VM must be validated before demo"
    for name in ("cpu-baseline-quota50", "ram-baseline-oom-cleanup"):
        case(name, "real_demo", "BLOCKED", "Team VM + workloads + coordinated runner",
             reason, output / "verification.json")

    summary = args.summary_root.resolve() / f"{run_id}.csv"
    with summary.open("x", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    metadata = dict(record_kind="tool_verification", performance_result=False,
                    run_id=run_id, started_at=started, finished_at=metrics.utc_now(),
                    commit_sha=revision["sha"], git_dirty=revision["dirty"],
                    environment=dict(kernel_release=platform.release(), python_version=platform.python_version()),
                    preflight=preflight, tests_run=result.testsRun,
                    test_failures=len(result.failures), test_errors=len(result.errors),
                    summary=str(summary), real_demo_status="BLOCKED", real_demo_reason=reason)
    metrics.atomic_json(output / "verification.json", metadata)
    with (output / "SHA256SUMS").open("x", encoding="utf-8") as file:
        for path in sorted(output.rglob("*")):
            if path.is_file() and path.name != "SHA256SUMS":
                file.write(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(output)}\n")
    print(json.dumps(dict(evidence=str(output), summary=str(summary),
                          tests_run=result.testsRun, real_demo="BLOCKED"), indent=2))
    return 1 if any(row["status"] == "FAIL" for row in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
