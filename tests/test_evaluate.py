import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from src.evaluate import evaluate, load_jsonl


class EvalTests(unittest.TestCase):
    def test_saved_outputs_pass(self):
        report = evaluate(load_jsonl('examples/cases.jsonl'), load_jsonl('examples/predictions.jsonl'))
        self.assertEqual(report['passed'], 3)

    def test_regression_has_per_case_reasons(self):
        report = evaluate(load_jsonl('examples/cases.jsonl'), load_jsonl('examples/regression.jsonl'))
        self.assertEqual(report['passed'], 1)
        self.assertFalse(report['cases'][0]['checks']['citation'])
        self.assertFalse(report['cases'][2]['checks']['abstention'])

    def test_dataset_alignment_and_duplicates(self):
        cases = load_jsonl('examples/cases.jsonl')
        rows = load_jsonl('examples/predictions.jsonl')
        for invalid in [rows[:-1], rows + [rows[0]]]:
            with self.assertRaises(ValueError):
                evaluate(cases, invalid)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'cases.jsonl'
            path.write_text('{"id":"same"}\n{"id":"same"}\n')
            with self.assertRaises(ValueError):
                load_jsonl(path)

    def test_cli_exit_codes(self):
        for filename, code in [('predictions.jsonl', 0), ('regression.jsonl', 1)]:
            result = subprocess.run([sys.executable, '-m', 'src.evaluate', 'examples/cases.jsonl',
                                     'examples/' + filename], capture_output=True, text=True)
            self.assertEqual(result.returncode, code, result.stderr)
