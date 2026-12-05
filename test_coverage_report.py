import subprocess
import sys
import unittest
from pathlib import Path

from coverage_report import coverage


class CoverageTest(unittest.TestCase):
    def test_demo(self):
        result = subprocess.run(
            [sys.executable, "coverage_report.py", "demo.csv"],
            cwd=Path(__file__).parent, capture_output=True, text=True, check=True,
        )
        self.assertEqual(result.stdout.splitlines(), [
            "11:00-13:00: 1/2 staff",
            "16:00-17:00: 1/2 staff",
            "Understaffed minutes: 180",
        ])

    def test_touching_shifts_have_no_gap(self):
        self.assertEqual(list(coverage([(0, 30), (30, 60)], 10, 50)), [(10, 50, 1)])

    def test_empty_schedule(self):
        self.assertEqual(list(coverage([], 10, 50)), [(10, 50, 0)])
