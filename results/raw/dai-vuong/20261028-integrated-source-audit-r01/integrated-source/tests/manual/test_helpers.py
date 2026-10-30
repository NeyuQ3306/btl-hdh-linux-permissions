"""Synthetic helper checks only; never P/G/D VM evidence or sudo execution."""
import contextlib
import csv
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


def load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


evidence = load('evidence')
fixtures = load('fixtures')


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='w1-helper-check-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.run = self.root / 'results/raw/dai-vuong/synthetic-run'
        self.run.mkdir(parents=True)
        (self.run / 'commands').mkdir()
        for name in ('metadata.txt', 'terminal.log', 'states.txt'):
            (self.run / name).touch()
        with (evidence.HERE / 'templates/week1-result.csv').open(newline='') as stream:
            evidence.write_csv(self.run / 'result.csv', list(csv.DictReader(stream)))
        self.env = patch.dict(os.environ, W1_RUN_DIR=str(self.run))
        self.env.start()
        self.addCleanup(self.env.stop)
        self.root_patch = patch.object(evidence, 'ROOT', self.root)
        self.root_patch.start()
        self.addCleanup(self.root_patch.stop)

    def capture(self, label, actor, rc=0, identity_rc=0, state=False):
        identity = dict(command='sudo id', exit_code=identity_rc, stdout='uid=test\n', stderr='')
        result = dict(command='synthetic command', exit_code=rc,
                      stdout='value, with comma\nand newline\n', stderr='denied' if rc else '')
        with patch.object(evidence, 'execute', side_effect=[identity, result]) as execute:
            with contextlib.redirect_stdout(io.StringIO()):
                actual_rc = evidence.capture(label, actor, ['synthetic'], state=state)
        return actual_rc, execute.call_count

    def row(self, case):
        with (self.run / 'result.csv').open(newline='') as stream:
            return next(row for row in csv.DictReader(stream) if row['case_id'] == case)

    def test_denied_exit_is_preserved_without_automatic_pass(self):
        self.assertEqual(self.capture('P02-read', 'hdperm_bob', rc=1)[0], 1)
        self.assertEqual(self.row('P02')['status'], 'NOT_RUN')
        record = json.loads((self.run / 'commands/P02-read.json').read_text())
        self.assertEqual(record['result']['exit_code'], 1)
        self.assertIn('denied', (self.run / 'terminal.log').read_text())

    def test_identity_failure_skips_operation_and_blocks_pass(self):
        self.assertEqual(self.capture('P03-read', 'hdperm_bob', identity_rc=1), (125, 1))
        with self.assertRaises(ValueError):
            evidence.finish('P03', 'PASS', 'not valid')

    def test_duplicate_label_does_not_execute_again(self):
        self.capture('D02-delete', 'hdperm_bob')
        with patch.object(evidence, 'execute') as execute:
            with self.assertRaises(FileExistsError):
                evidence.capture('D02-delete', 'hdperm_bob', ['synthetic'])
            execute.assert_not_called()

    def test_missing_operation_or_failed_preparation_blocks_pass(self):
        self.capture('P02-before', 'admin', state=True)
        self.capture('P02-after', 'admin', state=True)
        self.capture('P02-read', 'hdperm_bob', rc=1)
        with self.assertRaises(ValueError):
            evidence.finish('P02', 'PASS', 'missing write and control')
        self.capture('P02-control', 'hdperm_alice')
        self.capture('P02-write', 'hdperm_bob', rc=1)
        self.capture('P02-prepare', 'admin', rc=2)
        with self.assertRaises(ValueError):
            evidence.finish('P02', 'PASS', 'bad preparation')

    def test_manual_verdict_csv_quoting_and_preserved_completed_result(self):
        self.capture('P03-before', 'admin', state=True)
        self.capture('P03-read', 'hdperm_bob')
        self.capture('P03-after', 'admin', state=True)
        actual = 'Đã đọc, đúng nội dung\nđã đối chiếu'
        with contextlib.redirect_stdout(io.StringIO()):
            evidence.finish('P03', 'PASS', actual)
        row = self.row('P03')
        self.assertEqual(row['actual'], actual)
        self.assertEqual(row['exit_code'], 'P03-read=0')
        self.assertEqual(row['status'], 'PASS')
        with self.assertRaises(ValueError):
            evidence.finish('P03', 'FAIL', 'do not replace completed verdict')

    def test_unexecuted_case_stays_not_run(self):
        with self.assertRaises(ValueError):
            evidence.finish('D01', 'FAIL', 'no operation yet')
        self.assertEqual(self.row('D01')['status'], 'NOT_RUN')

    def test_d04_requires_middle_snapshot(self):
        for label in ('D04-before', 'D04-after'):
            self.capture(label, 'admin', state=True)
        for label in ('D04-create', 'D04-delete'):
            self.capture(label, 'hdperm_bob')
        with self.assertRaises(ValueError):
            evidence.finish('D04', 'PASS', 'missing proof of ownership after create')


class FixtureFileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='w1-fixture-check-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.directory = self.root / 'sandbox'
        self.directory.mkdir()
        self.fd = os.open(self.directory, fixtures.DIR_FLAGS)
        self.addCleanup(os.close, self.fd)

    def test_symlink_and_hardlink_rejected_without_changing_target(self):
        outside = self.root / 'outside.txt'
        outside.write_text('unchanged')
        link = self.directory / 'secret.txt'
        link.symlink_to(outside)
        with self.assertRaises(OSError):
            fixtures.seed(self.fd, 'secret.txt', os.getuid(), os.getgid(), 0o600, 'new')
        self.assertEqual(outside.read_text(), 'unchanged')
        link.unlink()
        os.link(outside, link)
        with self.assertRaises(ValueError):
            fixtures.seed(self.fd, 'secret.txt', os.getuid(), os.getgid(), 0o600, 'new')
        self.assertEqual(outside.read_text(), 'unchanged')

    def test_regular_fixture_state_content_and_absence(self):
        fixtures.seed(self.fd, 'secret.txt', os.getuid(), os.getgid(), 0o640, 'w1-secret\n')
        state = fixtures.describe(self.fd, 'secret.txt')
        self.assertEqual(state['mode'], '0640')
        self.assertEqual(state['content'], 'w1-secret\n')
        fixtures.remove(self.fd, 'secret.txt', os.getuid())
        self.assertEqual(fixtures.describe(self.fd, 'secret.txt'), {'exists': False})


if __name__ == '__main__':
    unittest.main()
