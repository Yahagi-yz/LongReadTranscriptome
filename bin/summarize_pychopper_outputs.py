#!/usr/bin/env python3
"""Create read-level summary metrics from Pychopper FASTQ outputs."""

import argparse
import gzip
import logging
import sys
from pathlib import Path

LOGGER = logging.getLogger("summarize_pychopper_outputs")


def parse_args():
    parser = argparse.ArgumentParser(description="Summarize Pychopper FASTQ outputs by read count.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--full-length", required=True)
    parser.add_argument("--rescued", required=True)
    parser.add_argument("--unclassified", required=True)
    parser.add_argument("--length-fail", required=True)
    parser.add_argument("--qc-fail", required=True)
    parser.add_argument("--output", required=True)
    return parser.parse_args()


def open_text(path):
    path = Path(path)
    if path.name.lower().endswith(".gz"):
        return gzip.open(str(path), "rt", encoding="utf-8", errors="replace")
    return path.open("r", encoding="utf-8", errors="replace")


def count_fastq(path):
    path = Path(path)
    if not path.is_file():
        raise ValueError("FASTQ不存在: {}".format(path))

    line_count = 0
    with open_text(path) as handle:
        for line_count, _ in enumerate(handle, start=1):
            pass

    if line_count % 4 != 0:
        raise ValueError("FASTQ行数不是4的倍数: {} ({} lines)".format(path, line_count))
    return line_count // 4


def write_summary(args):
    metrics = [
        ("input_reads", count_fastq(args.input), "reads", "input FASTQ read count"),
        ("classified_full_length_reads", count_fastq(args.full_length), "reads", "Pychopper classified full-length FASTQ read count"),
        ("rescued_fastq_reads", count_fastq(args.rescued), "reads", "rescued FASTQ read count; may differ from native segment-level rescue statistics"),
        ("unclassified_reads", count_fastq(args.unclassified), "reads", "unclassified FASTQ read count"),
        ("length_fail_reads", count_fastq(args.length_fail), "reads", "length-filter failure FASTQ read count"),
        ("qc_fail_reads", count_fastq(args.qc_fail), "reads", "mean-quality failure FASTQ read count"),
    ]

    output = Path(args.output)
    with output.open("w", encoding="utf-8", newline="") as handle:
        handle.write("metric\tvalue\tunit\tdefinition\n")
        for metric, value, unit, definition in metrics:
            handle.write("{}\t{}\t{}\t{}\n".format(metric, value, unit, definition))


def main():
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    args = parse_args()
    try:
        write_summary(args)
    except ValueError as exc:
        LOGGER.error("Pychopper汇总失败: %s", exc)
        return 2
    LOGGER.info("Pychopper read-level summary written: %s", args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
