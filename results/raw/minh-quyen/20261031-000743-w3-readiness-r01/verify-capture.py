#!/usr/bin/env python3
"""Read-only consistency check; never executes archived collectors/scenarios."""
import csv, hashlib, io, json, pathlib, tarfile
p = pathlib.Path(__file__).with_name("capture.tar.gz")
assert hashlib.sha256(p.read_bytes()).hexdigest() == "95ac70ea5aaeb705cdb7d1c45083cbdd3b2c60d193280c537d85b7bd407d233e"
with tarfile.open(p) as t:
    members = [m for m in t.getmembers() if m.isfile()]
    assert len({m.name for m in members}) == len(members)
    fs = {m.name: t.extractfile(m).read() for m in members}
assert len(fs) == 37
roots = sorted(n.rsplit("/", 1)[0] for n in fs if n.endswith("/SHA256SUMS"))
assert len(roots) == 4
checks = 0
ids = []
for root in roots:
    for line in fs[root + "/SHA256SUMS"].decode().splitlines():
        h, name = line.split(None, 1)
        assert hashlib.sha256(fs[root + "/" + name.lstrip("*")]).hexdigest() == h
        checks += 1
    if root + "/result.csv" not in fs:
        readiness = root
        continue
    events = []
    for line in fs[root + "/terminal.log"].decode().splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            pass
    rows = list(csv.DictReader(io.StringIO(fs[root + "/result.csv"].decode())))
    results = [e for e in events if e.get("kind") == "result"]
    assert len(rows) == len(results)
    for row in rows:
        event = next(e for e in results if e["case_id"] == row["case_id"])
        assert row["status"] == "PASS"
        assert all(row[k] == event[k] for k in ("status", "actual", "exit_code"))
        ids.append(row["case_id"])
    assert [e for e in events if e.get("kind") == "state"] == [json.loads(l) for l in fs[root + "/states.txt"].decode().splitlines()]
    metadata = json.loads(fs[root + "/metadata.txt"])
    assert metadata["git_sha"]["stdout"].strip() == "547879598149187f46c1a93efda366c059311418"
    print(root, len(rows), "PASS rows consistent")
assert checks == 33
assert sorted(ids) == ["D01","D02","D03","D04","G01","G02","G03","P01","P02","P03","P04"]
assert fs[readiness + "/baseline-1.txt"] == fs[readiness + "/baseline-2.txt"]
for log, labels in [
    ("environment.log", ["root_identity_exit","adopt_exit","verify_exit"]),
    ("launcher-reset.log", ["all_launcher_exit","reset_1_exit","reset_2_exit","verify_after_reset_1_exit","verify_after_reset_2_exit","baseline_compare_exit"])
]:
    lines = fs[readiness + "/" + log].decode().splitlines()
    for label in labels:
        assert label + "=0" in lines
assert fs[readiness + "/result.txt"].decode().strip() == "environment_capture_exit=0"
assert fs[readiness + "/launcher-result.txt"].decode().strip() == "launcher_reset_capture_exit=0"
for name in ("collector.sha256", "launcher-collector.sha256"):
    h, path = fs[readiness + "/" + name].decode().split(None, 1)
    assert hashlib.sha256(fs[readiness + "/" + path.strip().rsplit("/",1)[-1]]).hexdigest() == h
print("archive SHA256 OK; 33/33 checksums OK; 11/11 PASS rows consistent; readiness exits 0; baseline inventories identical")
