"""Isolated adapter tests. Historical bytes are mutated in memory as test fixtures.

Synthetic envelopes are never saved as VM evidence or reported as scenario PASS.
"""
import copy
import io
import json
import os
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
from evidence import Archive, BASE, sha, verify_archive
from run import extract_source, source_check, pack, order_children, snapshot_collector
import verify as verifier

ROOT = Path(__file__).resolve().parents[3]
AUDIT = ROOT / 'results/raw/dai-vuong/20261028-integrated-source-audit-r01'
PG = ROOT / 'results/raw/dai-vuong/20261027-201043-789551-w2-automated-r01'
D_SHA256 = '64b7d4c58b3d66892c9401977e2826ee384931d393fc11c6656488c398d37747'
PG_SHA256 = '28f10371528f60b7af2344e88ef0b1da40957a173da154956c4e69bc894a2533'
MANIFEST_SHA256 = '06fe524a7c6644dab0f497660423201fa7285ddc05fd1114cbdd27a35b082284'


def pinned_fixture(default, digest, env=None):
    """Resolve repo-relative data by default; reject missing/changed bytes before parsing."""
    path = Path(os.environ.get(env, str(default)) if env else default).expanduser()
    if not path.is_file():
        raise ValueError('Missing fixture: ' + str(path))
    if sha(path.read_bytes()) != digest:
        raise ValueError('Fixture SHA256 mismatch: ' + str(path))
    return path


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(pinned_fixture(AUDIT / 'export-manifest.json', MANIFEST_SHA256).read_text())
        cls.pg = Archive(pinned_fixture(PG / 'executed-pg-evidence.tar.gz', PG_SHA256,
                                       'W2_TEST_INTEGRATION_PG_EVIDENCE'))
        cls.d, _, cls.druns = verify_archive(pinned_fixture(PG / 'input-evidence.tar.gz', D_SHA256,
                                                          'W2_TEST_EVIDENCE'))
        cls.anchor = cls.pg.json('evidence/PG-EXECUTION.json')['before']

    def fixture(self):
        archive = object.__new__(Archive)
        archive.files = {'evidence/source-manifest.json': json.dumps(self.manifest).encode()}
        for row in self.manifest:
            if row['path'].startswith(('scripts/', 'demos/')):
                archive.files['source/' + row['path']] = (AUDIT / 'integrated-source' / row['path']).read_bytes()
        inv = {BASE: dict(kind='directory', mode='0o755')}
        inv[BASE + '/.hdperm-manifest'] = dict(kind='file', mode='0o600')
        for name, mode in [('private', '0o755'), ('project', '0o2770'), ('shared', '0o770')]:
            inv[BASE + '/' + name] = dict(kind='directory', mode=mode)
        snap = dict(anchor=self.anchor, sandbox=inv, account_hashes={'test': 'fixture'}, sentinel={'test': 'fixture'})
        ok = dict(exit_code=0, stdout='test-fixture-only')
        check = dict(ok=True, head=dict(exit_code=0, stdout=verifier.MAIN), tree=dict(exit_code=0, stdout=verifier.TREE),
                     status=dict(exit_code=0, stdout=''))
        ex = dict(main_sha=verifier.MAIN, snapshot_confirmed=True, completed=True, uid=1000,
                  source_checks=[check] * (len(verifier.PLAN) + 2), snapshots={'initial': snap},
                  history_before={'fixture': 'hash'}, history_after={'fixture': 'hash'}, steps=[])
        for key in ('coordinator', 'os', 'kernel', 'vm', 'filesystem', 'verify-initial'):
            ex[key] = dict(ok)
        ex['os']['stdout'] = 'Ubuntu 24.04'
        ex['coordinator']['stdout'] = 'uid=1000(vuong) gid=1000(vuong)'
        ex['vm']['stdout'] = 'oracle\n'
        ex['filesystem']['stdout'] = 'TARGET SOURCE FSTYPE\n/srv /dev/sda ext4'
        for i, (label, names) in enumerate(verifier.PLAN):
            ex['snapshots'][label + '-before'] = copy.deepcopy(snap)
            ex['snapshots'][label + '-after'] = copy.deepcopy(snap)
            if label.startswith('reset-'):
                argv = ['sudo', '-n', '--', 'bash', '/fixture/scripts/reset.sh']
            elif label == 'verify-final':
                argv = ['sudo', '-n', '--', 'bash', '/fixture/scripts/verify.sh']
            else:
                argv = ['bash', '/fixture/scripts/run_demo.sh', label.split('-r')[0]]
            step = dict(label=label, exit_code=0, cwd='/fixture', argv=argv, children=[])
            for name in names:
                original = self.d if name == 'shared-dir' else self.pg
                folder = next(iter(self.druns)) if name == 'shared-dir' else next(
                    p.removesuffix('/result.csv') for p in self.pg.files if '-' + name + '-auto-' in p and p.endswith('/result.csv'))
                new = 'source/results/raw/' + ('the-phong' if name == 'shared-dir' else 'van-viet') + f'/fixture-{i}-{name}'
                for p, data in original.files.items():
                    if p.startswith(folder + '/'):
                        archive.files[new + p[len(folder):]] = data
                meta = archive.json(new + '/metadata.txt')
                meta['git_sha'] = dict(exit_code=0, stdout=verifier.MAIN + '\n')
                archive.files[new + '/metadata.txt'] = json.dumps(meta).encode()
                # Recompute only the synthetic child manifest, never original bytes.
                archive.files[new + '/SHA256SUMS'] = ''.join(sha(data) + '  ' + p[len(new)+1:] + '\n'
                    for p, data in sorted(archive.files.items()) if p.startswith(new + '/') and p != new + '/SHA256SUMS').encode()
                step['children'].append(dict(scenario=name, path=new.removeprefix('source/')))
            ex['steps'].append(step)
        return archive, ex

    def check(self, archive, execution):
        archive.files['evidence/integration.json'] = json.dumps(execution).encode()
        with patch.object(verifier, 'Archive', return_value=archive):
            return verifier.verify('in-memory synthetic fixture')

    def test_synthetic_complete_envelope_verifies_real_child_contracts(self):
        a, e = self.fixture()
        a.files['evidence/integration.json'] = json.dumps(e).encode()
        with tempfile.TemporaryDirectory() as td:
            run = Path(td) / 'capture'
            for name, data in a.files.items():
                p = run / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)
            result = verifier.verify(pack(run))
        self.assertEqual(len(result['all-r01']), 11)
        self.assertEqual(len(result['all-r02']), 11)

    def test_missing_all_child_rejected(self):
        a, e = self.fixture(); e['steps'][2]['children'].pop()
        with self.assertRaisesRegex(ValueError, 'child evidence inventory'): self.check(a, e)

    def test_old_source_sha_rejected(self):
        a, e = self.fixture(); folder = 'source/' + e['steps'][0]['children'][0]['path']
        m = a.json(folder + '/metadata.txt'); m['git_sha']['stdout'] = '8' * 40
        a.files[folder + '/metadata.txt'] = json.dumps(m).encode()
        with self.assertRaises(ValueError): self.check(a, e)

    def test_account_change_rejected(self):
        a, e = self.fixture(); e['snapshots']['reset-2-after']['account_hashes']['test'] = 'changed'
        with self.assertRaisesRegex(ValueError, 'anchor changed'): self.check(a, e)

    def test_reset_leftover_rejected(self):
        a, e = self.fixture()
        e['snapshots']['reset-1-after']['sandbox'][BASE + '/shared/alice.txt'] = dict(kind='file', mode='0o644')
        with self.assertRaisesRegex(ValueError, 'reset inventory'): self.check(a, e)

    def test_history_change_rejected(self):
        a, e = self.fixture(); e['history_after']['fixture'] = 'changed'
        with self.assertRaisesRegex(ValueError, 'historical logs changed'): self.check(a, e)

    def test_wrong_reset_invocation_rejected(self):
        a, e = self.fixture(); e['steps'][3]['argv'] = ['bash', '/fixture/scripts/reset.sh']
        with self.assertRaisesRegex(ValueError, 'wrong reset command'): self.check(a, e)

    def test_reusing_child_as_fresh_evidence_rejected(self):
        a, e = self.fixture(); e['steps'][5]['children'] = e['steps'][2]['children']
        with self.assertRaisesRegex(ValueError, 'reused between'): self.check(a, e)

    def test_changed_source_manifest_rejected(self):
        a, e = self.fixture(); m = copy.deepcopy(self.manifest); m[0]['git_mode'] = '100755'
        a.files['evidence/source-manifest.json'] = json.dumps(m).encode()
        with self.assertRaisesRegex(ValueError, 'root tree mismatch'): self.check(a, e)

    def test_named_actor_mapping_mismatch_rejected(self):
        a, e = self.fixture()
        # Keep every stable snapshot equal but contradict the actual child UID.
        for snap in e['snapshots'].values():
            snap['anchor'] = copy.deepcopy(snap['anchor'])
            snap['anchor']['accounts']['hdperm_bob']['uid'] = 9999
        with self.assertRaisesRegex(ValueError, 'named actor identity'): self.check(a, e)

    def test_source_extraction_and_tracked_mutation_guard(self):
        with tempfile.TemporaryDirectory() as td:
            source = Path(td) / 'source'
            extract_source(AUDIT / 'integrated-main-9bf3724.tar.gz', source)
            self.assertTrue(source_check(source, self.manifest, [])['ok'])
            (source / 'scripts/run_demo.sh').write_text('changed')
            with self.assertRaisesRegex(ValueError, 'tracked source/history modified'):
                source_check(source, self.manifest, [])

    def test_child_order_uses_iso_offset_not_folder_timezone(self):
        children = [dict(scenario='shared-dir', recorded_at='2026-10-28T08:00:03+00:00'),
                    dict(scenario='group-share', recorded_at='2026-10-28T15:00:02+07:00'),
                    dict(scenario='private', recorded_at='2026-10-28T15:00:01+07:00')]
        self.assertEqual([r['scenario'] for r in order_children(children)], ['private', 'group-share', 'shared-dir'])

    def test_dirty_source_record_rejected_even_with_ok_flag(self):
        a, e = self.fixture(); e['source_checks'][0]['status']['stdout'] = ' M scripts/run_demo.sh\n'
        with self.assertRaisesRegex(ValueError, 'dirty-state'): self.check(a, e)

    def test_top_coordinator_mismatch_rejected(self):
        a, e = self.fixture(); e['coordinator']['stdout'] = 'uid=0(root)'
        with self.assertRaisesRegex(ValueError, 'top-level coordinator'): self.check(a, e)

    def test_unsafe_archive_rejected(self):
        for name, link in [('integrated-main-9bf3724/../escape', False), ('integrated-main-9bf3724/link', True)]:
            with tempfile.TemporaryDirectory() as td:
                p = Path(td) / 'bad.tar.gz'
                with tarfile.open(p, 'w:gz') as tar:
                    m = tarfile.TarInfo(name)
                    if link: m.type = tarfile.SYMTYPE; m.linkname = '/tmp/escape'
                    tar.addfile(m, io.BytesIO(b''))
                with self.assertRaises(ValueError): extract_source(p, Path(td) / 'out')

    def test_collector_snapshot_keeps_source_tarball_and_nested_manifest(self):
        with tempfile.TemporaryDirectory() as td:
            package = Path(td) / 'package'; package.mkdir()
            data = b'unit fixture for pinned source archive, not VM evidence'
            (package / 'integrated-main-9bf3724.tar.gz').write_bytes(data)
            (package / 'PACKAGE-SHA256SUMS').write_text(sha(data) + '  integrated-main-9bf3724.tar.gz\n')
            run = Path(td) / 'capture'
            snapshot_collector(package, run / 'collector-source')
            archive = Archive(pack(run))
            self.assertEqual(archive.read('collector-source/integrated-main-9bf3724.tar.gz'), data)

    def test_collector_snapshot_rejects_mismatched_dependency(self):
        with tempfile.TemporaryDirectory() as td:
            package = Path(td) / 'package'; package.mkdir()
            (package / 'dependency').write_bytes(b'changed')
            (package / 'PACKAGE-SHA256SUMS').write_text(sha(b'original') + '  dependency\n')
            with self.assertRaisesRegex(ValueError, 'collector snapshot checksum'):
                snapshot_collector(package, Path(td) / 'collector-source')


class FixturePinTests(unittest.TestCase):
    def test_missing_or_changed_fixture_errors_before_parsing(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'fixture.tar.gz'
            with self.assertRaisesRegex(ValueError, 'Missing fixture'):
                pinned_fixture(path, sha(b'expected'))
            path.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'Fixture SHA256 mismatch'):
                pinned_fixture(path, sha(b'expected'))

    def test_override_path_still_requires_pinned_bytes(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'fixture.tar.gz'; path.write_bytes(b'expected')
            with patch.dict(os.environ, {'W2_TEST_EVIDENCE': str(path)}):
                self.assertEqual(pinned_fixture(Path(td) / 'missing-default', sha(b'expected'),
                                                'W2_TEST_EVIDENCE'), path)
                path.write_bytes(b'changed')
                with self.assertRaisesRegex(ValueError, 'Fixture SHA256 mismatch'):
                    pinned_fixture(path, sha(b'expected'), 'W2_TEST_EVIDENCE')


if __name__ == '__main__':
    unittest.main()
