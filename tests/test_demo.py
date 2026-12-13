"""Exercise the examples without writing to the repository's results folder."""

import csv
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

PIPELINE = Path(__file__).resolve().parents[1] / "pipeline"
sys.path.insert(0, str(PIPELINE))
from step01_design_pegRNA import EXAMPLE, read_candidates


def read_table(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class DemoTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.output = self.work / "test output"
        self.tables = self.output / "tables"

    def run_demo(self, seed=42):
        subprocess.run(
            [sys.executable, str(PIPELINE / "run_demo.py"),
             "--output-dir", str(self.output), "--seed", str(seed)],
            cwd=self.work, check=True, capture_output=True, text=True,
        )
        return {path.name: path.read_bytes() for path in self.tables.glob("*.csv")}

    def test_clean_run_preserves_input(self):
        tables = self.run_demo()
        self.assertEqual(set(tables), {"pegRNA_design.csv", "rt_variant_scores.csv",
                                       "ngs_summary.csv"})
        self.assertEqual(read_table(self.tables / "pegRNA_design.csv"),
                         [dict(row, data_source="example") for row in read_table(EXAMPLE)])

    def test_fixture_sizes_labels_and_ranges(self):
        self.run_demo()
        for filename, count, columns in [
            ("rt_variant_scores.csv", 50, ["editing_efficiency"]),
            ("ngs_summary.csv", 20, ["editing_rate", "indel_rate"]),
        ]:
            rows = read_table(self.tables / filename)
            self.assertEqual(len(rows), count)
            for row in rows:
                self.assertEqual(row["data_source"], "synthetic")
                for column in columns:
                    self.assertTrue(0 <= float(row[column]) <= 100)

    def test_seed_only_affects_synthetic_tables(self):
        first = self.run_demo()
        self.assertEqual(first, self.run_demo())
        changed = self.run_demo(123)
        for name in first:
            if name == "pegRNA_design.csv":
                self.assertEqual(first[name], changed[name])
            else:
                self.assertNotEqual(first[name], changed[name])

    def test_invalid_metadata(self):
        path = self.work / "bad.csv"
        header = "pegRNA_ID,PBS_length,RTT_length,target\n"
        for content, error in [
            ("wrong\n", "columns"),
            (header, "at least one"),
            (header + "a,1,2,x\na,1,2,y\n", "duplicate ID"),
            (header + "a,1,2,\n", "missing"),
            (header + "a,1,2,x,extra\n", "extra"),
            (header + "a,0,2,x\n", "PBS_length"),
            (header + "a,1,2.5,x\n", "RTT_length"),
        ]:
            with self.subTest(content=content):
                path.write_text(content, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, error):
                    read_candidates(path)

    @unittest.skipUnless(shutil.which("Rscript"), "requires Rscript")
    def test_plot_and_reject_unlabelled_data(self):
        self.run_demo()
        command = ["Rscript", "--vanilla", str(PIPELINE / "step04_efficiency_statistics.R"),
                   str(self.output)]
        subprocess.run(command, cwd=self.work, check=True, capture_output=True)
        plot = self.output / "figures" / "editing_rate_hist.png"
        self.assertTrue(plot.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        table = self.tables / "ngs_summary.csv"
        table.write_text("editing_rate\n25\n", encoding="utf-8")
        result = subprocess.run(command, cwd=self.work, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"Expected synthetic", result.stderr)


if __name__ == "__main__":
    unittest.main()
