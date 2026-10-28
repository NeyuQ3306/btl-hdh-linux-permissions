"""Focused setup collector rejection tests; no sudo, accounts or /srv writes."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from fresh_setup.capture import NAMES, check_absence, check_source


class FreshSetupGuardTests(unittest.TestCase):
    def records(self):
        rows = {name: dict(exit_code=0, stdout='') for name in ('sandbox_absent','sandbox_not_symlink')}
        rows.update({db+'_'+name: dict(exit_code=2, stdout='') for db in ('passwd','group') for name in NAMES})
        return rows

    def test_absent_environment_accepts_exact_expected_codes(self):
        check_absence(self.records())

    def test_existing_sandbox_or_symlink_refuses(self):
        for label in ('sandbox_absent','sandbox_not_symlink'):
            rows = self.records();rows[label]['exit_code'] = 1
            with self.assertRaisesRegex(ValueError, 'refuse without cleanup'):
                check_absence(rows)

    def test_existing_actor_or_primary_group_refuses(self):
        for db in ('passwd','group'):
            for name in NAMES:
                rows = self.records();rows[db+'_'+name] = dict(exit_code=0, stdout='existing identity\n')
                with self.assertRaisesRegex(ValueError, 'refuse without cleanup'):
                    check_absence(rows)

    def test_getent_error_does_not_count_as_absence(self):
        for code in (1, 3, 125):
            rows = self.records();rows['passwd_hdperm_alice']['exit_code'] = code
            with self.assertRaisesRegex(ValueError, 'getent failed'):
                check_absence(rows)

    def test_source_tamper_rejected_before_execution(self):
        paths = ['scripts/setup.sh','scripts/verify.sh','scripts/reset.sh','scripts/run_demo.sh',
                 'scripts/common/environment.py','scripts/common/actor.sh','scripts/common/week1-setup.md']
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory);rows=[]
            for path in paths:
                b=b'original\n';p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
                rows.append(dict(path=path,git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),
                                 sha256=hashlib.sha256(b).hexdigest()))
            (root/'SOURCE-PROVENANCE.json').write_text(json.dumps(rows))
            check_source(root)
            (root/'scripts/setup.sh').write_bytes(b'changed\n')
            with self.assertRaisesRegex(ValueError, 'source modified'):
                check_source(root)


if __name__ == '__main__':
    unittest.main()
