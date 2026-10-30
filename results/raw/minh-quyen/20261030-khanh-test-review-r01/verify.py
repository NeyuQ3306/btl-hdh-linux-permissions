#!/usr/bin/env python3
"""Read-only audit of the uploaded Khanh Test.zip; never runs scenarios."""
import csv, hashlib, io, json, pathlib, zipfile
archive = pathlib.Path(__file__).with_name("Test.zip")
expected = "260cc21b80c17c6aa2f58633e8873ca310c20383e56135297001ef6d8a5ae1af"
assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected, "archive SHA256 mismatch"
total = checks = 0
with zipfile.ZipFile(archive) as z:
    roots = sorted(n[:-1] for n in z.namelist() if n.endswith("/") and n.count("/") == 1)
    assert len(roots) == 3
    for root in roots:
        for line in z.read(root + "/SHA256SUMS").decode().splitlines():
            digest, name = line.split(None, 1)
            assert hashlib.sha256(z.read(root + "/" + name.lstrip("*"))).hexdigest() == digest
            checks += 1
        metadata = json.loads(z.read(root + "/metadata.txt"))
        assert metadata["git_sha"]["stdout"].strip() == "3f7b877f2111ff1996b447b30c31ee6f05c67f4a"
        events = []
        for line in z.read(root + "/terminal.log").decode().splitlines():
            try:
                events.append(json.loads(line))
            except ValueError:
                pass
        rows = list(csv.DictReader(io.StringIO(z.read(root + "/result.csv").decode())))
        results = [e for e in events if e.get("kind") == "result"]
        assert len(results) == len(rows)
        for row in rows:
            event = next(e for e in results if e["case_id"] == row["case_id"])
            assert row["status"] == "PASS"
            assert all(row[k] == event[k] for k in ("status", "actual", "exit_code"))
        states = [json.loads(line) for line in z.read(root + "/states.txt").decode().splitlines()]
        assert states == [e for e in events if e.get("kind") == "state"]
        print(root + ": " + str(len(rows)) + " PASS rows match result events; states match")
        total += len(rows)
assert checks == 23 and total == 11
print("archive SHA256 OK; 23/23 internal checksums OK; 11 PASS rows consistent")
