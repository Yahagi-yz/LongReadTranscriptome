#!/usr/bin/env python3
"""Validate and normalize LongReadTranscriptome sample-sheet inputs."""

import argparse
import csv
import logging
import os
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Optional

LOGGER = logging.getLogger("validate_samplesheet")

REQUIRED_COLUMNS = ("sample", "fastq", "group")
OPTIONAL_COLUMNS = ("condition", "replicate", "batch")
FASTQ_SUFFIXES = (".fastq", ".fq", ".fastq.gz", ".fq.gz")
LIBRARY_TYPES = ("ont_pcr_cdna",)
TRANSCRIPT_BACKENDS = ("isoquant", "flair", "bambu")


class ValidationError(ValueError):
    """Raised for user-facing input validation failures."""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate LongReadTranscriptome sample sheet and global inputs."
    )
    parser.add_argument("--input", required=True, help="Input sample-sheet CSV")
    parser.add_argument("--output", required=True, help="Normalized output CSV")
    parser.add_argument("--genome", default="", help="Reference genome FASTA")
    parser.add_argument("--annotation", default="", help="Optional reference annotation")
    parser.add_argument(
        "--library-type",
        default="ont_pcr_cdna",
        choices=LIBRARY_TYPES,
        help="Long-read library type",
    )
    parser.add_argument(
        "--transcript-backend",
        default="isoquant",
        choices=TRANSCRIPT_BACKENDS,
        help="Transcript discovery backend",
    )
    return parser.parse_args()


def is_fastq_path(path: Path) -> bool:
    name = path.name.lower()
    return any(name.endswith(suffix) for suffix in FASTQ_SUFFIXES)


def require_readable_file(path: Path, label: str) -> Path:
    resolved = path.expanduser().resolve()
    if not resolved.is_file():
        raise ValidationError(f"{label}不存在或不是文件: {resolved}")
    if not os.access(resolved, os.R_OK):
        raise ValidationError(f"{label}不可读: {resolved}")
    return resolved


def normalize_optional(value: Optional[str]) -> str:
    if value is None:
        return ""
    return value.strip()


def validate_rows(rows: Iterable[Dict[str, str]], samplesheet_dir: Path) -> List[Dict[str, str]]:
    normalized: List[Dict[str, str]] = []
    seen_samples = set()

    for line_number, row in enumerate(rows, start=2):
        sample = normalize_optional(row.get("sample"))
        fastq_text = normalize_optional(row.get("fastq"))
        group = normalize_optional(row.get("group"))

        if not sample:
            raise ValidationError(f"第{line_number}行 sample 为空")
        if sample in seen_samples:
            raise ValidationError(f"第{line_number}行 sample 重复: {sample}")
        if not fastq_text:
            raise ValidationError(f"第{line_number}行 fastq 为空: sample={sample}")
        if not group:
            raise ValidationError(f"第{line_number}行 group 为空: sample={sample}")

        fastq_path = Path(fastq_text).expanduser()
        if not fastq_path.is_absolute():
            fastq_path = samplesheet_dir / fastq_path
        fastq_path = fastq_path.resolve()

        if not is_fastq_path(fastq_path):
            raise ValidationError(
                f"第{line_number}行 FASTQ 扩展名不支持: sample={sample}, fastq={fastq_path}"
            )
        require_readable_file(fastq_path, f"sample={sample} 的 FASTQ")

        normalized_row = {
            "sample": sample,
            "fastq": str(fastq_path),
            "group": group,
        }
        for column in OPTIONAL_COLUMNS:
            normalized_row[column] = normalize_optional(row.get(column))

        seen_samples.add(sample)
        normalized.append(normalized_row)

    if not normalized:
        raise ValidationError("样本表没有数据行")

    return normalized


def validate_samplesheet(samplesheet: Path) -> List[Dict[str, str]]:
    samplesheet = require_readable_file(samplesheet, "样本表")
    with samplesheet.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValidationError("样本表缺少表头")

        fieldnames = [field.strip() if field is not None else "" for field in reader.fieldnames]
        missing = [column for column in REQUIRED_COLUMNS if column not in fieldnames]
        if missing:
            raise ValidationError(f"样本表缺少必需列: {', '.join(missing)}")

        if fieldnames != reader.fieldnames:
            reader.fieldnames = fieldnames

        return validate_rows(reader, samplesheet.parent)


def write_normalized(rows: List[Dict[str, str]], output: Path) -> None:
    output = output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    columns = list(REQUIRED_COLUMNS) + list(OPTIONAL_COLUMNS)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def validate_global_inputs(genome: str, annotation: str) -> None:
    if not genome.strip():
        raise ValidationError("reference-guided 模式必须提供 --genome")
    require_readable_file(Path(genome), "参考基因组")

    if annotation.strip():
        require_readable_file(Path(annotation), "参考注释")


def run(args: argparse.Namespace) -> None:
    validate_global_inputs(args.genome, args.annotation)
    rows = validate_samplesheet(Path(args.input))
    write_normalized(rows, Path(args.output))
    LOGGER.info("输入校验完成: %d 个样本", len(rows))
    LOGGER.info("library_type=%s, transcript_backend=%s", args.library_type, args.transcript_backend)


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    args = parse_args()
    try:
        run(args)
    except ValidationError as exc:
        LOGGER.error("输入校验失败: %s", exc)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
