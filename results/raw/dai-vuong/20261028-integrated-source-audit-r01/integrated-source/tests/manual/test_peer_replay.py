"""Checks for manual extraction/snapshot handling; does not execute sudo/scenarios."""
import importlib.util
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest.mock import patch


def load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


replay = load('replay_handoffs')
state = load('peer_state')


class ReplayTests(unittest.TestCase):
    def test_explicit_sudo_denial_can_return_zero_or_one(self):
        function = re.search(r'(?ms)^check_policy\(\) \{.*?^\}', replay.build()).group()
        denial = 'User hdperm_alice is not allowed to run sudo on ubuntu-cgroups.'
        for returncode in (0, 1):
            shell = f'sudo() {{ printf "%s\\n" "$POLICY"; return {returncode}; }}\n'
            result = subprocess.run(['bash', '-c', shell + function + '\ncheck_policy hdperm_alice'],
                                    env=dict(os.environ, POLICY=denial), capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
        for message, returncode in (
            ('User hdperm_alice may run the following commands: ALL', 0),
            ('sudo: a password is required', 1),
            (denial, 2),
            (denial + '\nUser hdperm_alice may run ALL', 0),
            ('User hdperm_bob is not allowed to run sudo on ubuntu-cgroups.', 0),
        ):
            shell = f'sudo() {{ printf "%s\\n" "$POLICY"; return {returncode}; }}\n'
            result = subprocess.run(['bash', '-c', shell + function + '\ncheck_policy hdperm_alice'],
                                    env=dict(os.environ, POLICY=message), capture_output=True)
            self.assertNotEqual(result.returncode, 0)

    def test_resume_skips_setup_but_retains_verification_and_collision_guards(self):
        script = replay.build(existing_env=True)
        self.assertNotIn('useradd ', script)
        self.assertNotIn('groupadd ', script)
        self.assertIn('verify-week1-env.sh', script)
        self.assertIn('check_policy "$actor"', script)
        self.assertIn('sudo test ! -e', script)
        self.assertIn('sudo test ! -L', script)
        self.assertIn('snapshot ENVIRONMENT', script)
        subprocess.run(['bash', '-n'], input=script, text=True, check=True)

    def test_extraction_has_all_cases_and_valid_bash(self):
        script = replay.build()
        self.assertEqual(re.findall(r'===== ([PGD]\d{2}) =====', script),
                         ['P01', 'P02', 'P03', 'P04', 'G01', 'G02', 'G03', 'D01', 'D02', 'D03', 'D04'])
        subprocess.run(['bash', '-n'], input=script, text=True, check=True)
        for source, heading in (
            (replay.HERE / 'handoffs/main/scripts/common/week1-setup.md', '## 3.'),
            (replay.HERE / 'handoffs/12/demos/private/manual.md', '## 3.'),
            (replay.HERE / 'handoffs/11/demos/shared-dir/manual.md', '## 7.'),
        ):
            for block in replay.blocks(source, heading):
                self.assertIn(block, script)

    def test_snapshot_failure_is_not_hidden_by_later_output(self):
        script = replay.build()
        function = re.search(r'(?ms)^snapshot\(\) \{.*?^\}', script).group()
        with tempfile.TemporaryDirectory(prefix='w1-snapshot-check-') as directory:
            (Path(directory) / 'snapshots').mkdir()
            snippet = 'sudo() { return 23; }\n' + function + '\nif snapshot test; then exit 99; else exit $?; fi\n'
            p = subprocess.run(['bash', '-c', snippet], env=dict(os.environ, RUN_DIR=directory))
            self.assertEqual(p.returncode, 23)
            self.assertFalse((Path(directory) / 'states.txt').exists())

    def test_state_reader_never_follows_symlink(self):
        with tempfile.TemporaryDirectory(prefix='w1-read-check-') as directory:
            root = Path(directory)
            base = root / 'srv/hdh-permissions-demo'
            (base / 'private').mkdir(parents=True)
            outside = root / 'outside'
            outside.write_text('must not read this')
            (base / 'private/secret.txt').symlink_to(outside)
            real_open = os.open

            def open_under_temp(path, *args, **kwargs):
                return real_open(root if path == '/' else path, *args, **kwargs)

            with patch.object(state.os, 'open', side_effect=open_under_temp):
                with self.assertRaises(OSError):
                    state.inspect('private/secret.txt')
                self.assertEqual(state.inspect('project/report.txt'), {'exists': False})
            self.assertEqual(outside.read_text(), 'must not read this')


if __name__ == '__main__':
    unittest.main()
