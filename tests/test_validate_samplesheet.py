import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "bin" / "validate_samplesheet.py"
SPEC = importlib.util.spec_from_file_location("validate_samplesheet", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class ValidateSampleSheetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.fastq = self.root / "sample01.fastq.gz"
        self.fastq.write_bytes(b"placeholder")
        self.genome = self.root / "genome.fa"
        self.genome.write_text(">chr1\nACGT\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def write_sheet(self, rows, fieldnames=("sample", "fastq", "group")):
        path = self.root / "samples.csv"
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        return path

    def test_valid_relative_fastq_is_normalized(self):
        sheet = self.write_sheet([
            {"sample": "S1", "fastq": self.fastq.name, "group": "A"}
        ])
        rows = MODULE.validate_samplesheet(sheet)
        self.assertEqual(rows[0]["sample"], "S1")
        self.assertEqual(rows[0]["fastq"], str(self.fastq.resolve()))

    def test_duplicate_sample_fails(self):
        sheet = self.write_sheet([
            {"sample": "S1", "fastq": self.fastq.name, "group": "A"},
            {"sample": "S1", "fastq": self.fastq.name, "group": "B"},
        ])
        with self.assertRaisesRegex(MODULE.ValidationError, "sample 重复"):
            MODULE.validate_samplesheet(sheet)

    def test_missing_fastq_fails(self):
        sheet = self.write_sheet([
            {"sample": "S1", "fastq": "missing.fastq.gz", "group": "A"}
        ])
        with self.assertRaisesRegex(MODULE.ValidationError, "不存在或不是文件"):
            MODULE.validate_samplesheet(sheet)

    def test_invalid_extension_fails(self):
        invalid = self.root / "reads.txt"
        invalid.write_text("x", encoding="utf-8")
        sheet = self.write_sheet([
            {"sample": "S1", "fastq": invalid.name, "group": "A"}
        ])
        with self.assertRaisesRegex(MODULE.ValidationError, "扩展名不支持"):
            MODULE.validate_samplesheet(sheet)

    def test_missing_required_column_fails(self):
        sheet = self.write_sheet(
            [{"sample": "S1", "fastq": self.fastq.name}],
            fieldnames=("sample", "fastq"),
        )
        with self.assertRaisesRegex(MODULE.ValidationError, "缺少必需列: group"):
            MODULE.validate_samplesheet(sheet)

    def test_reference_guided_requires_genome(self):
        with self.assertRaisesRegex(MODULE.ValidationError, "必须提供 --genome"):
            MODULE.validate_global_inputs("", "")

    def test_genome_must_exist(self):
        with self.assertRaisesRegex(MODULE.ValidationError, "参考基因组不存在"):
            MODULE.validate_global_inputs(str(self.root / "missing.fa"), "")


if __name__ == "__main__":
    unittest.main()
