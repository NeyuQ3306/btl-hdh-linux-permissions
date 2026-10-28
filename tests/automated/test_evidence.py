"""Verifier regressions; reads saved evidence, never invokes a scenario or sudo."""
import io
import json
import os
from pathlib import Path
import tarfile
import tempfile
import unittest

from evidence import Archive, validate_d_run, verify_archive


class ArchiveSafetyTests(unittest.TestCase):
    def test_symlink_is_rejected_without_extraction(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'bad.tar.gz'
            with tarfile.open(path, 'w:gz') as archive:
                item = tarfile.TarInfo('outside')
                item.type = tarfile.SYMTYPE
                item.linkname = '/etc/passwd'
                archive.addfile(item)
            with self.assertRaisesRegex(ValueError, 'link or special'):
                Archive(path)

    def test_path_traversal_is_rejected_without_extraction(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'bad.tar.gz'
            with tarfile.open(path, 'w:gz') as archive:
                item = tarfile.TarInfo('../escape')
                item.size = 1
                archive.addfile(item, io.BytesIO(b'x'))
            with self.assertRaisesRegex(ValueError, 'unsafe archive path'):
                Archive(path)


@unittest.skipUnless(os.environ.get('W2_TEST_EVIDENCE'), 'set W2_TEST_EVIDENCE to saved VM archive')
class SavedEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.archive, _, runs = verify_archive(Path(os.environ['W2_TEST_EVIDENCE']))
        self.folder = sorted(runs)[-1]

    def replace_events(self, filename, mutate):
        path = self.folder + '/' + filename
        values = [json.loads(line) for line in self.archive.read(path).decode().splitlines()]
        for value in values:
            mutate(value)
        self.archive.files[path] = ''.join(json.dumps(v) + '\n' for v in values).encode()

    def test_original_evidence_independently_passes(self):
        self.assertEqual(set(validate_d_run(self.archive, self.folder)), {'D01','D02','D03','D04'})

    def test_wrong_errno_is_rejected_despite_pass_label(self):
        def mutate(e):
            if e.get('kind') == 'command':
                r = json.loads(e['stdout'])
                if r['op'] == 'unlink-again':
                    r['errno'] = 2
                    e['stdout'] = json.dumps(r)
        self.replace_events('terminal.log', mutate)
        with self.assertRaisesRegex(ValueError, 'wrong syscall sequence'):
            validate_d_run(self.archive, self.folder)

    def test_wrong_owner_before_delete_is_rejected(self):
        def mutate(e):
            if e.get('label') == 'D04-renamed-before-delete':
                e['files']['bob-renamed.txt']['uid'] += 99
        for path in ('states.txt','terminal.log'):
            self.replace_events(path, mutate)
        with self.assertRaisesRegex(ValueError, 'owner before delete'):
            validate_d_run(self.archive, self.folder)

    def test_incomplete_restoration_is_rejected(self):
        def mutate(e):
            if e.get('label') == 'D03-after':
                e['files']['alice.txt']['gid'] += 99
        for path in ('states.txt','terminal.log'):
            self.replace_events(path, mutate)
        with self.assertRaisesRegex(ValueError, 'failed restoration'):
            validate_d_run(self.archive, self.folder)

    def test_modified_bytes_are_rejected_by_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'changed.tar.gz'
            with tarfile.open(path, 'w:gz') as archive:
                for name, data in self.archive.files.items():
                    if name.endswith('/result.csv'):
                        data += b'changed'
                    item = tarfile.TarInfo(name)
                    item.size = len(data)
                    archive.addfile(item, io.BytesIO(data))
            with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
                Archive(path)


if __name__ == '__main__':
    unittest.main()
