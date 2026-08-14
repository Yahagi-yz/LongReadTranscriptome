import gzip
import importlib.util
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "bin" / "summarize_pychopper_outputs.py"
SPEC = importlib.util.spec_from_file_location("summarize_pychopper_outputs", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class FastqCountTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write_fastq(self, name, reads, gzip_output=False):
        path = self.root / name
        content = "".join(
            "@r{0}\nACGT\n+\n!!!!\n".format(index)
            for index in range(reads)
        )
        if gzip_output:
            with gzip.open(str(path), "wt", encoding="utf-8") as handle:
                handle.write(content)
        else:
            path.write_text(content, encoding="utf-8")
        return path

    def test_counts_plain_fastq(self):
        path = self.write_fastq("reads.fastq", 3)
        self.assertEqual(MODULE.count_fastq(path), 3)

    def test_counts_gzipped_fastq(self):
        path = self.write_fastq("reads.fastq.gz", 2, gzip_output=True)
        self.assertEqual(MODULE.count_fastq(path), 2)

    def test_empty_fastq_is_zero(self):
        path = self.write_fastq("empty.fastq", 0)
        self.assertEqual(MODULE.count_fastq(path), 0)

    def test_malformed_fastq_fails(self):
        path = self.root / "bad.fastq"
        path.write_text("@r1\nACGT\n+\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "不是4的倍数"):
            MODULE.count_fastq(path)


if __name__ == "__main__":
    unittest.main()
