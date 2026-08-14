# LongReadTranscriptome

A modular, Issue-driven long-read transcriptome analysis pipeline built with Nextflow DSL2.

## V0.1 focus

The first validated path targets **bulk ONT PCR-cDNA** data with a reference genome. The planned core path is:

1. sample-sheet validation
2. raw-read QC
3. full-length read classification/orientation/primer trimming
4. optional poly(A) trimming while preserving the original classified reads
5. splice-aware genome alignment
6. transcript discovery using a pluggable backend
7. transcript structural QC/classification
8. cohort-level frozen transcript annotation
9. gene/transcript quantification
10. downstream differential-analysis modules

The transcript-discovery layer is designed to be replaceable. V0.1 reserves `isoquant`, `flair`, and `bambu` style backends rather than coupling downstream workflow logic to one implementation.

## Repository layout

```text
LongReadTranscriptome/
├── main.nf
├── nextflow.config
├── conf/
│   ├── base.config
│   └── test.config
├── modules/
├── subworkflows/
├── workflows/
│   └── lrt_smoke.nf
├── bin/
├── assets/
│   └── samplesheet.example.csv
├── tests/
├── docs/
│   └── development.md
└── README.md
```

## Bootstrap smoke test

The bootstrap workflow intentionally does **not** require sequencing data. It verifies that the DSL2 entrypoint, config loading, workflow inclusion, and output publication are wired correctly.

```bash
nextflow run main.nf -profile test
```

Expected file:

```text
results_test/pipeline_info/bootstrap.txt
```

Expected content:

```text
LongReadTranscriptome bootstrap OK
```

## Reserved command-line parameters

These parameters are defined now so later Issues can implement validation and biological behavior without repeatedly changing the public CLI.

```text
--input
--outdir
--genome
--annotation
--library_type
--transcript_backend
```

Current defaults:

```text
--outdir results
--library_type ont_pcr_cdna
--transcript_backend isoquant
```

## Input validation

When `--input` is supplied, the workflow validates the sample sheet and reference inputs before biological modules are introduced. The current reference-guided path requires `--genome`.

```bash
nextflow run main.nf \
  --input samples.csv \
  --genome genome.fa \
  --annotation annotation.gtf
```

The normalized sample sheet is published to:

```text
results/pipeline_info/validated_samplesheet.csv
```

See [`docs/io_contracts.md`](docs/io_contracts.md) for the stable sample metadata/channel contract.

## Configuration principles

- Core workflow code must not contain site-specific absolute HPC paths.
- CPU, memory, queue, executor, container, and cluster options belong in config/profile layers.
- Biological tool parameters should remain externally overrideable.
- Per-sample outputs must retain stable sample identifiers.
- Cohort quantification will use one frozen transcript annotation shared by all samples.

## Development workflow

Development follows:

```text
Issue -> issue branch -> implementation -> checks -> PR -> HPC validation -> feedback Issue/fix -> merge
```

See [`docs/development.md`](docs/development.md) for details.

## Status

V0.1 is under active development. Issue #1 is the architecture/acceptance umbrella; implementation work is split into focused Issues.
