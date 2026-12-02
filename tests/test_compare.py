import json
import subprocess
import sys
import unittest
from pathlib import Path

from src.compare import compare
from src.evaluate import load_jsonl


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / 'examples'


class CompareTests(unittest.TestCase):
    def run_comparison(self, baseline, candidate):
        return subprocess.run(
            [sys.executable, '-m', 'src.compare', str(EXAMPLES / 'cases.jsonl'),
             str(EXAMPLES / baseline), str(EXAMPLES / candidate)],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )

    def test_regressions_report_and_fail(self):
        result = self.run_comparison('predictions.jsonl', 'regression.jsonl')
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['regressions'], ['restore', 'unknown'])
        self.assertEqual(report['pass_rate_delta'], -2 / 3)
        self.assertFalse(report['cases'][0]['candidate']['checks']['citation'])

    def test_improvements_succeed(self):
        result = self.run_comparison('regression.jsonl', 'predictions.jsonl')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['improvements'], ['restore', 'unknown'])

    def test_persistent_failures_do_not_count_as_regressions(self):
        result = self.run_comparison('regression.jsonl', 'regression.jsonl')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['regressions'], [])

    def test_regression_detected_even_when_pass_rate_is_unchanged(self):
        cases = load_jsonl(EXAMPLES / 'cases.jsonl')
        passing = load_jsonl(EXAMPLES / 'predictions.jsonl')
        failing = load_jsonl(EXAMPLES / 'regression.jsonl')
        report = compare(cases, [failing[0], *passing[1:]], [*passing[:2], failing[2]])
        self.assertEqual(report['pass_rate_delta'], 0)
        self.assertEqual(report['regressions'], ['unknown'])
        self.assertEqual(report['improvements'], ['restore'])

    def test_invalid_input_returns_usage_error(self):
        result = self.run_comparison('predictions.jsonl', 'cases.jsonl')
        self.assertEqual(result.returncode, 2)
        self.assertIn('Prediction answer must be a string', result.stderr)
