#!/usr/bin/env python3
"""Collect CSV v1 from an existing, held systemd unit. No workload or cleanup."""

import argparse
import csv
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[1]
COMMON = ["schema_version", "run_id", "configuration", "repeat"]
CPU_COLUMNS = COMMON + ["work_size", "elapsed_seconds", "usage_usec_delta",
                        "nr_throttled_delta", "throttled_usec_delta",
                        "commit_sha", "data_status"]
MEMORY_COLUMNS = COMMON + ["sample_index", "timestamp", "elapsed_seconds",
                           "memory_current_bytes", "memory_max_bytes",
                           "memory_swap_max_bytes", "oom_delta", "oom_kill_delta",
                           "commit_sha", "data_status"]
PROPERTIES = ["Id", "LoadState", "ActiveState", "SubState", "ControlGroup",
              "MainPID", "InvocationID", "NRestarts", "Result", "ExecMainCode",
              "ExecMainStatus"]


class InvalidRun(ValueError):
    """Evidence cannot be attributed to one verified cgroup lifetime."""


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def command(argv, cwd=None, timeout=5):
    result = subprocess.run(argv, cwd=cwd, capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=timeout)
    if result.returncode:
        raise RuntimeError(f"{argv[0]}: {result.stderr.strip() or result.stdout.strip()}")
    return result.stdout


def atomic_json(path, data):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False,
                                    allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def finite_number(value, positive=False):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value) and (value > 0 if positive else value >= 0))


def integer(text):
    if not re.fullmatch(r"[0-9]+", text):
        raise ValueError(f"Expected nonnegative integer, got {text!r}")
    return int(text)


def counters(text):
    result = {}
    for line in text.splitlines():
        key, value = line.split()
        if key in result:
            raise ValueError(f"Duplicate counter {key}")
        result[key] = integer(value)
    return result


def contains(parent, child):
    return child == parent or child.startswith(parent.rstrip("/") + "/")


def membership(pid):
    raw = Path(f"/proc/{pid}/cgroup").read_text(encoding="utf-8")
    for line in raw.splitlines():
        if line.startswith("0::/") and not line.endswith(" (deleted)"):
            return line[3:], raw
    raise InvalidRun(f"No live cgroup v2 membership for PID {pid}")


def mount_info():
    # Require the full hierarchy: a delegated/container subtree cannot map
    # systemd's ControlGroup safely without additional namespace translation.
    for line in Path("/proc/self/mountinfo").read_text().splitlines():
        left, right = line.split(" - ", 1)
        fields = left.split()
        if right.split()[0] == "cgroup2" and fields[3] == "/":
            decode = lambda s: re.sub(r"\\([0-7]{3})",
                                      lambda m: chr(int(m[1], 8)), s)
            return Path(decode(fields[4])), line
    raise InvalidRun("Full cgroup2 mount not found; run on the Linux VM")


def systemd_show(unit, scope):
    argv = ["systemctl"] + (["--user"] if scope == "user" else [])
    raw = command(argv + ["show", "--no-pager", "--property=" + ",".join(PROPERTIES),
                          "--", unit])
    return dict(line.split("=", 1) for line in raw.splitlines() if "=" in line), raw


def validate_spec(path):
    spec = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(spec, dict):
        raise ValueError("Run spec must be an object")
    if (not isinstance(spec.get("argv"), list) or not spec["argv"]
            or not all(isinstance(x, str) for x in spec["argv"])):
        raise ValueError("Run spec needs a nonempty argv array of strings")
    for name in ("workload_parameters", "systemd_properties"):
        if not isinstance(spec.get(name), dict):
            raise ValueError(f"Run spec needs object {name}")
    return spec


class Collector:
    def __init__(self, args, spec, revision):
        self.args, self.spec, self.revision = args, spec, revision
        self.run_id = args.run_id or (
            datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
            + f"-{args.operator}-{args.workload}-{args.configuration}-r{args.repeat:02d}")
        expected = (rf"\d{{8}}T\d{{12}}Z-{re.escape(args.operator)}-"
                    rf"{args.workload}-{re.escape(args.configuration)}-r{args.repeat:02d}")
        if not re.fullmatch(expected, self.run_id):
            raise ValueError("run_id must follow data-format.md and match run arguments")
        self.output = args.output_root.resolve() / args.operator / self.run_id
        self.output.mkdir(parents=True, exist_ok=False)
        (self.output / "snapshots").mkdir()
        self.log_file = (self.output / "collector.log").open("x", encoding="utf-8")
        self.data_status = "complete"
        self.cg = None
        self.identity = None
        self.props = {}
        self.last = None
        self.first = None
        self.sample_index = 0
        self.start_mono = time.monotonic()
        self.metadata = dict(
            schema_version=1, run_id=self.run_id, operator=args.operator,
            workload=args.workload, configuration=args.configuration,
            repeat=args.repeat, commit_sha=revision["sha"],
            git_dirty=revision["dirty"], started_at=utc_now(), finished_at=None,
            environment={}, unit=args.unit, systemd_scope=args.systemd_scope,
            cgroup_mount=None, cgroup_path=None,
            parameters={**spec, "timeout_seconds": args.timeout,
                        "sample_interval_seconds": args.interval},
            observed_limits={}, outcome=dict(
                run_status="failed", data_status="invalid", systemd_result=None,
                exec_main_code=None, exec_main_status=None,
                cleanup_status="not_attempted"))
        self.csv_file = (self.output / f"{args.workload}.csv").open(
            "x", encoding="utf-8", newline="")
        self.writer = csv.DictWriter(self.csv_file,
                                     fieldnames=CPU_COLUMNS if args.workload == "cpu"
                                     else MEMORY_COLUMNS, lineterminator="\n")
        self.writer.writeheader()
        self.csv_file.flush()

    def log(self, message):
        self.log_file.write(f"{utc_now()} {message}\n")
        self.log_file.flush()

    def degrade(self, status, reason):
        order = {"complete": 0, "partial": 1, "invalid": 2}
        if order[status] > order[self.data_status]:
            self.data_status = status
        self.log(f"{status}: {reason}")

    def optional(self, label, action):
        try:
            return action()
        except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
            self.degrade("partial", f"{label}: {exc}")
            return None

    def save_metadata(self):
        atomic_json(self.output / "metadata.json", self.metadata)

    def environment(self):
        env = {
            "os_release": self.optional("os_release", lambda: Path("/etc/os-release").read_text()),
            "kernel_release": platform.release(),
            "systemd_version": self.optional("systemd_version", lambda: command(["systemctl", "--version"]).splitlines()[0]),
            "python_version": platform.python_version(), "vcpu_count": os.cpu_count(),
            "memory_total_bytes": self.optional("MemTotal", lambda: next(
                int(line.split()[1]) * 1024 for line in Path("/proc/meminfo").read_text().splitlines()
                if line.startswith("MemTotal:"))),
            "virtualization": self.optional("virtualization", lambda: command(["systemd-detect-virt"]).strip()),
            "cgroup_fs_type": "cgroup2fs",
            "controllers": self.optional("controllers", lambda: (self.mount / "cgroup.controllers").read_text().split()),
        }
        # systemd-detect-virt exits 1 on a physical host; record that explicitly.
        if env["virtualization"] is None:
            self.log("virtualization unavailable; expected VM environment must be verified")
        self.metadata["environment"] = env

    def snapshot_sources(self):
        (self.output / "git-status.txt").write_text(self.revision["status"], encoding="utf-8")
        (self.output / "source.patch").write_text(self.revision["diff"], encoding="utf-8")
        for name in self.revision["untracked"]:
            path = ROOT / name
            if path.is_symlink() or path.stat().st_size > 2 * 1024 * 1024:
                self.degrade("partial", f"Source snapshot omitted: {name}")
                continue
            destination = self.output / "source-untracked" / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, destination)
        atomic_json(self.output / "run-spec.json", self.spec)

    def show(self, label):
        props, raw = systemd_show(self.args.unit, self.args.systemd_scope)
        (self.output / "snapshots" / f"{label}.systemd.txt").write_text(raw, encoding="utf-8")
        (self.output / "unit-status.txt").write_text(raw, encoding="utf-8")
        self.log(f"systemd {label}: {props.get('ActiveState')} {props.get('ControlGroup')}")
        self.props = props
        return props

    def prepare(self):
        self.mount, raw_mount = mount_info()
        (self.output / "mountinfo.txt").write_text(raw_mount + "\n", encoding="utf-8")
        self.metadata["cgroup_mount"] = str(self.mount)
        props = self.show("initial")
        path = props.get("ControlGroup", "")
        if (not path.startswith("/") or path == "/"
                or any(p in (".", "..") for p in path.split("/")[1:])):
            raise InvalidRun(f"Unsafe or empty ControlGroup: {path!r}")
        self.metadata["cgroup_path"] = path
        self.cg = self.mount / path.lstrip("/")
        if self.cg.resolve() != self.cg or not self.cg.is_dir():
            raise InvalidRun("ControlGroup missing or resolves through symlink")
        own, own_raw = membership("self")
        if contains(path, own):
            raise InvalidRun("Collector is inside the target cgroup subtree")
        pid = self.args.workload_pid or integer(props.get("MainPID", "0"))
        if pid <= 0:
            raise InvalidRun("No MainPID; provide --workload-pid for a scope unit")
        work, work_raw = membership(pid)
        if not contains(path, work):
            raise InvalidRun("Workload PID does not belong to ControlGroup")
        (self.output / "membership.txt").write_text(
            f"collector_pid={os.getpid()}\n{own_raw}workload_pid={pid}\n{work_raw}", encoding="utf-8")
        if props.get("LoadState") != "loaded" or props.get("ActiveState") not in ("active", "activating"):
            raise InvalidRun("Unit must be loaded and running a waiting workload")
        if not props.get("InvocationID"):
            raise InvalidRun("InvocationID unavailable; cannot verify unit lifetime")
        stat = self.cg.stat()
        self.identity = (path, props["InvocationID"], props.get("NRestarts"), stat.st_dev, stat.st_ino)
        self.snapshot_sources()
        self.environment()
        self.log("Initial membership verified; runner must keep workload paused until ready.json")

    def verify_identity(self, label):
        props = self.show(label)
        stat = self.cg.stat()
        identity = (props.get("ControlGroup"), props.get("InvocationID"),
                    props.get("NRestarts"), stat.st_dev, stat.st_ino)
        if identity != self.identity:
            raise InvalidRun("Unit restarted, cgroup changed or cgroup was recreated")
        own, _ = membership("self")
        if contains(self.metadata["cgroup_path"], own):
            raise InvalidRun("Collector moved inside target cgroup subtree")

    def read(self, filename, label, parse):
        def action():
            raw = (self.cg / filename).read_text(encoding="utf-8")
            (self.output / "snapshots" / f"{label}.{filename}").write_text(raw, encoding="utf-8")
            self.log(f"read {self.cg / filename} -> {label}.{filename}")
            return parse(raw.strip())
        return self.optional(filename, action)

    def delta(self, first, last, key):
        if first is None or last is None or key not in first or key not in last:
            self.degrade("partial", f"Missing start/end counter {key}")
            return None
        value = last[key] - first[key]
        if value < 0:
            self.degrade("invalid", f"Counter decreased: {key}")
            return None
        return value

    def sample(self, label):
        self.verify_identity(label + "-before")
        timestamp, tick = utc_now(), time.monotonic()
        limit = lambda value: value if value == "max" else integer(value)
        limits = {
            "cpu_max": self.read("cpu.max", label, str),
            "memory_max": self.read("memory.max", label, limit),
            "memory_swap_max": self.read("memory.swap.max", label, limit),
        }
        if not self.metadata["observed_limits"]:
            self.metadata["observed_limits"] = limits
            # Record ancestor limits so a baseline is not mistaken for unlimited.
            ancestor = self.cg.parent
            index = 0
            while ancestor.is_relative_to(self.mount):
                for name in ("cpu.max", "memory.max", "memory.swap.max"):
                    path = ancestor / name
                    if path.exists():
                        self.optional(str(path), lambda p=path, i=index: (
                            (self.output / "snapshots" / f"ancestor-{i}.{p.name}").write_text(p.read_text()),
                            self.log(f"ancestor {i}: {p}")))
                if ancestor == self.mount:
                    break
                ancestor, index = ancestor.parent, index + 1
        elif any(value is not None and self.metadata["observed_limits"].get(key) is not None
                 and value != self.metadata["observed_limits"][key]
                 for key, value in limits.items()):
            self.degrade("invalid", "Limits changed during run")
        if self.args.workload == "cpu":
            result = self.read("cpu.stat", label, counters)
            if result is not None:
                for key in ("usage_usec", "nr_throttled", "throttled_usec"):
                    if key not in result:
                        self.degrade("partial", f"Missing {key} in {label}.cpu.stat")
        else:
            events = self.read("memory.events", label, counters)
            current = self.read("memory.current", label, integer)
            if self.first is None and label == "start":
                self.first = events
                self.start_mono = tick
            previous_status = self.data_status
            values = [self.delta(self.first, events, key) for key in ("oom", "oom_kill")]
            row_status = "invalid" if self.data_status == "invalid" else (
                "partial" if current is None or any(v is None for v in [*limits.values(), *values])
                else "complete")
            # A prior sampling error persists in run metadata, not every good row.
            if previous_status == "invalid":
                row_status = "invalid"
            row = self.common() | dict(sample_index=self.sample_index, timestamp=timestamp,
                elapsed_seconds=round(tick - self.start_mono, 9), memory_current_bytes=current,
                memory_max_bytes=limits["memory_max"], memory_swap_max_bytes=limits["memory_swap_max"],
                oom_delta=values[0], oom_kill_delta=values[1], data_status=row_status)
            result = events
        # Detect lifecycle changes even if they happened while files were read.
        self.verify_identity(label + "-after")
        if self.args.workload == "memory":
            self.writer.writerow(row)
            self.csv_file.flush()
        self.sample_index += 1
        return result

    def common(self):
        return dict(schema_version=1, run_id=self.run_id, configuration=self.args.configuration,
                    repeat=self.args.repeat, commit_sha=self.revision["sha"])

    def finish_message(self):
        path = self.output / "finish.json"
        if not path.exists():
            return None
        message = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(message, dict) or message.get("run_id") != self.run_id:
            raise InvalidRun("finish.json run_id mismatch")
        code, signal = message.get("exit_code"), message.get("signal")
        if (code is None) == (signal is None):
            raise InvalidRun("finish.json requires exactly one of exit_code or signal")
        if code is not None and (type(code) is not int or not 0 <= code <= 255):
            raise InvalidRun("Invalid workload exit_code")
        if signal is not None and (type(signal) is not int or not 1 <= signal <= 64):
            raise InvalidRun("Invalid workload signal")
        elapsed = message.get("elapsed_seconds")
        if elapsed is not None and not finite_number(elapsed):
            raise InvalidRun("elapsed_seconds must be finite and nonnegative")
        if self.args.workload == "cpu" and code == 0 and elapsed is None:
            self.degrade("partial", "Successful CPU workload missing monotonic elapsed_seconds")
        return message

    def run(self):
        finish = None
        status = "failed"
        print(self.output, flush=True)
        self.save_metadata()
        try:
            self.prepare()
            self.first = self.sample("start")
            self.save_metadata()
            if self.data_status != "complete":
                raise InvalidRun("Incomplete initial evidence; workload must remain paused")
            if (self.output / "finish.json").exists():
                raise InvalidRun("finish.json appeared before ready; initial workload boundary unverified")
            atomic_json(self.output / "ready.json", {"run_id": self.run_id,
                "stdout_path": str(self.output / "workload.stdout.log"),
                "stderr_path": str(self.output / "workload.stderr.log")})
            deadline = time.monotonic() + self.args.timeout
            while True:
                finish = self.finish_message()
                if finish is not None:
                    self.last = self.sample("end")
                    status = "completed"
                    break
                if time.monotonic() >= deadline:
                    status = "timeout"
                    self.degrade("partial", "Timed out waiting for finish.json; no final workload boundary")
                    break
                if self.args.workload == "memory":
                    self.sample(f"sample-{self.sample_index:06d}")
                else:
                    self.verify_identity(f"poll-{self.sample_index:06d}")
                    self.sample_index += 1
                time.sleep(min(self.args.interval, max(0, deadline - time.monotonic())))
        except KeyboardInterrupt:
            status = "interrupted"
            self.degrade("partial", "Collector interrupted; workload left untouched")
        except InvalidRun as exc:
            self.degrade("invalid", str(exc))
        except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
            self.degrade("partial" if self.identity else "invalid", str(exc))
        finally:
            try:
                # The runner must keep the unit until this process exits.
                self.optional("final systemd status", lambda: self.show("final"))
                if finish is not None:
                    self.metadata["workload_result"] = finish
                for filename in ("workload.stdout.log", "workload.stderr.log"):
                    if not (self.output / filename).is_file():
                        self.degrade("partial", f"Runner did not supply {filename}")
                if self.args.workload == "cpu":
                    values = {key + "_delta": self.delta(self.first, self.last, key)
                              for key in ("usage_usec", "nr_throttled", "throttled_usec")}
                    if self.data_status == "invalid":
                        values = dict.fromkeys(values)
                    elapsed = finish.get("elapsed_seconds") if finish and finish.get("exit_code") == 0 else None
                    self.writer.writerow(self.common() | values | dict(
                        work_size=self.args.work_size, elapsed_seconds=elapsed,
                        data_status=self.data_status))
                outcome = self.metadata["outcome"]
                outcome.update(run_status=status, data_status=self.data_status,
                    systemd_result=self.props.get("Result") or None,
                    exec_main_code=self.props.get("ExecMainCode") or None,
                    exec_main_status=self.props.get("ExecMainStatus") or None)
                self.metadata["finished_at"] = utc_now()
                self.metadata["status_observation"] = "unit held after workload; raw systemd status may still be active"
                self.save_metadata()
            finally:
                self.csv_file.close()
                self.log_file.close()
        return 0 if status == "completed" and self.data_status == "complete" else 2


def arguments(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--unit", required=True)
    parser.add_argument("--systemd-scope", choices=("system", "user"), default="system")
    parser.add_argument("--workload", choices=("cpu", "memory"), required=True)
    parser.add_argument("--configuration", required=True)
    parser.add_argument("--operator", default="dai-vuong")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--work-size", type=int)
    parser.add_argument("--workload-pid", type=int)
    parser.add_argument("--run-spec", type=Path, required=True)
    parser.add_argument("--run-id")
    parser.add_argument("--output-root", type=Path, default=ROOT / "results/raw")
    parser.add_argument("--interval", type=float, default=0.1)
    parser.add_argument("--timeout", type=float, default=60.0)
    args = parser.parse_args(argv)
    for name in ("operator", "configuration"):
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", getattr(args, name)):
            parser.error(f"--{name} must be a lowercase slug")
    if not re.fullmatch(r"[A-Za-z0-9_:.-]+\.(service|scope)", args.unit) or args.unit.startswith("-"):
        parser.error("--unit must be an explicit service/scope name")
    if args.repeat < 1 or (args.workload_pid is not None and args.workload_pid < 1):
        parser.error("--repeat and --workload-pid must be positive")
    if args.workload == "cpu" and (args.work_size is None or args.work_size < 1):
        parser.error("CPU requires positive --work-size")
    if not finite_number(args.interval, positive=True) or not finite_number(args.timeout, positive=True):
        parser.error("--interval and --timeout must be finite and positive")
    return args


def git_revision():
    sha = command(["git", "rev-parse", "HEAD"], cwd=ROOT).strip()
    status = command(["git", "status", "--porcelain=v1", "--untracked-files=all"], cwd=ROOT)
    untracked = command(["git", "ls-files", "--others", "--exclude-standard", "-z", "--",
                         "tools", "workloads", "scripts", "docs/data-format.md"], cwd=ROOT)
    return dict(sha=sha, dirty=bool(status), status=status,
                diff=command(["git", "diff", "--binary", "HEAD", "--"], cwd=ROOT),
                untracked=[name for name in untracked.split("\0") if name])


def main(argv=None):
    args = arguments(argv)
    try:
        spec = validate_spec(args.run_spec)
        return Collector(args, spec, git_revision()).run()
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"Collector error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
