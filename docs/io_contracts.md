# I/O contracts

## Sample sheet

The public sample-sheet format is CSV. Required columns are:

| Column | Required | Meaning |
|---|---:|---|
| `sample` | yes | Stable, non-empty, unique sample identifier |
| `fastq` | yes | Readable `.fastq`, `.fq`, `.fastq.gz`, or `.fq.gz` file |
| `group` | yes | Biological group used by later comparison design |
| `condition` | no | Optional condition label |
| `replicate` | no | Optional replicate label |
| `batch` | no | Optional batch label |

Relative FASTQ paths are resolved relative to the sample-sheet directory. The validator writes absolute normalized FASTQ paths into `validated_samplesheet.csv` and never rewrites sample identifiers.

## Global parameters

| Parameter | V0.1 behavior |
|---|---|
| `--input` | Sample-sheet CSV; when omitted, bootstrap smoke mode is used |
| `--outdir` | Output directory; default `results` |
| `--genome` | Required for the current reference-guided analysis path |
| `--annotation` | Optional at input-validation stage; later classification modules may require it |
| `--library_type` | Currently accepted: `ont_pcr_cdna` |
| `--transcript_backend` | Accepted interface values: `isoquant`, `flair`, `bambu` |

## Validated internal sample channel

After validation, each sample is emitted as:

```text
tuple(meta, fastq)
```

where `meta` is a map with stable keys:

```text
id
group
condition
replicate
batch
```

and `fastq` is a Nextflow path object created from the normalized absolute FASTQ path.

This contract is the input boundary for later QC/full-length modules. New optional metadata fields may be added, but existing keys should not be renamed without a versioned interface change.

## Validation failure policy

Validation must stop the workflow before biological tools run when any of the following are detected:

- missing required sample-sheet columns;
- empty or duplicate sample IDs;
- missing/empty FASTQ fields;
- unsupported FASTQ extension;
- missing/unreadable FASTQ;
- missing reference genome for the reference-guided path;
- missing/unreadable annotation when one is explicitly supplied;
- unsupported library type or transcript backend.
