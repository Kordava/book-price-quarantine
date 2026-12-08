"""Verify book-price-quarantine through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('reviewed', {'limit_percent': 60, 'offers': [{'id': 'atlas', 'old': 100, 'new': 10}, {'id': 'fables', 'old': 50, 'new': 30}, {'id': 'maps', 'old': 80, 'new': 85}], 'reviewed': ['atlas'], 'filter': 'reviewed'}, {'quarantined': 1, 'filtered': [{'id': 'atlas', 'discount_percent': '90.00', 'reason': 'discount >= 60%', 'reviewed': True}], 'csv': 'id,discount_percent,reason,reviewed\natlas,90.00,discount >= 60%,True\n'}, None), ('initial pending', {'limit_percent': 60, 'offers': [{'id': 'atlas', 'old': 100, 'new': 10}, {'id': 'fables', 'old': 50, 'new': 30}, {'id': 'maps', 'old': 80, 'new': 85}], 'reviewed': [], 'filter': 'pending'}, {'quarantined': 1, 'filtered': [{'id': 'atlas', 'discount_percent': '90.00', 'reason': 'discount >= 60%', 'reviewed': False}], 'csv': 'id,discount_percent,reason,reviewed\natlas,90.00,discount >= 60%,False\n'}, None), ('review clears pending', {'limit_percent': 60, 'offers': [{'id': 'atlas', 'old': 100, 'new': 10}, {'id': 'fables', 'old': 50, 'new': 30}, {'id': 'maps', 'old': 80, 'new': 85}], 'reviewed': ['atlas'], 'filter': 'pending'}, {'quarantined': 1, 'filtered': [], 'csv': 'id,discount_percent,reason,reviewed\n'}, None), ('price boundary', {'limit_percent': 60, 'offers': [{'id': 'guide', 'old': 10, 'new': 4}]}, {'quarantined': 1, 'filtered': [{'id': 'guide', 'discount_percent': '60.00', 'reason': 'discount >= 60%', 'reviewed': False}], 'csv': 'id,discount_percent,reason,reviewed\nguide,60.00,discount >= 60%,False\n'}, None)]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["book-price-quarantine", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)
