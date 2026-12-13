"""Exercise the standalone report command from outside the repository."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPORT = Path(__file__).resolve().parents[1] / "pipeline" / "report.py"
HEADER = "sample,editing_rate,indel_rate\n"


class ReportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name)
        self.source = self.work / "private metadata.csv"

    def invoke(self, content, *args, status=0):
        self.source.write_text(content, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(REPORT), self.source.name, *args],
            cwd=self.work, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result

    def test_unweighted_statistics_and_anonymous_output(self):
        result = self.invoke(
            "\ufeffindel_rate,sample,extra,editing_rate\n0,private_A,1,100\n"
            "20,private_B,99,0\n10,private_C,7,20\n"
        )
        report = json.loads(result.stdout)
        self.assertEqual(report["data_source"], "unspecified")
        self.assertEqual(report["sample_count"], 3)
        self.assertEqual(report["metrics"]["editing_rate"],
                         {"min": 0, "median": 20, "mean": 40, "max": 100})
        self.assertEqual(report["metrics"]["indel_rate"]["mean"], 10)
        self.assertNotIn("private", result.stdout)

    def test_one_sample_and_nested_json_file(self):
        result = self.invoke(HEADER + "A,0.5,0\n", "-o", "output/my report.json")
        self.assertFalse(result.stdout)
        report = json.loads((self.work / "output/my report.json").read_text())
        self.assertEqual(report["metrics"]["editing_rate"]["median"], 0.5)

    def test_html_retains_label_and_omits_identifiers(self):
        self.invoke("sample,editing_rate,indel_rate,data_source\n"
                    "<private>,2,0,synthetic\nA,5,2,synthetic\n", "-o", "report.html")
        page = (self.work / "report.html").read_text(encoding="utf-8")
        self.assertIn("synthetic", page)
        self.assertIn("3.50%", page)
        self.assertNotIn("private", page)
        self.assertNotIn("http", page)

    def test_invalid_inputs_leave_no_report(self):
        for content, error in [
            (HEADER, "at least one"),
            ("sample,editing_rate\nA,2\n", "indel_rate"),
            ("sample,sample,editing_rate,indel_rate\n", "unique"),
            (HEADER + "A,1,2\n A ,2,3\n", "Line 3"),
            (HEADER + ",1,2\n", "empty"),
            (HEADER + "A,1\n", "column count"),
            (HEADER + "A,1,2,3\n", "column count"),
            (HEADER + 'A,"1,2\n', "unexpected end"),
            (HEADER + "A,,2\n", "editing_rate"),
            (HEADER + "A,1,NaN\n", "indel_rate"),
            (HEADER + "A,inf,2\n", "editing_rate"),
            (HEADER + "A,101,2\n", "editing_rate"),
            (HEADER + "A,1,-1\n", "indel_rate"),
            ("sample,editing_rate,indel_rate,data_source\nA,1,2,unknown\n", "data_source"),
            ("sample,editing_rate,indel_rate,data_source\nA,1,2,synthetic\n"
             "B,3,4,user-provided\n", "mixed"),
        ]:
            with self.subTest(content=content):
                result = self.invoke(content, "-o", "bad.json", status=2)
                self.assertIn(error, result.stderr)
                self.assertFalse((self.work / "bad.json").exists())

    def test_protect_existing_outputs(self):
        existing = self.work / "existing.html"
        existing.write_text("original")
        self.invoke(HEADER + "A,1,2\n", "-o", existing.name, status=2)
        self.assertEqual(existing.read_text(), "original")
        self.invoke(HEADER + "A,1,2\n", "-o", "bad.csv", status=2)
        self.assertFalse((self.work / "bad.csv").exists())
