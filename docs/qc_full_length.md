# Raw-read QC and full-length classification

## Raw-read QC

Each validated sample is processed independently by NanoPlot. The module uses the input FASTQ directly and publishes its report directory under:

```text
01_qc/<sample>/raw/
```

`--tsv_stats` is enabled so a machine-readable statistics file is retained in addition to the normal NanoPlot report outputs. Extra NanoPlot options can be supplied through `params.nanoplot_args`.

## Pychopper policy

Pychopper is used to identify/orient/trim full-length ONT cDNA reads. V0.1 uses these defaults:

```text
pychopper_kit      = PCS109
pychopper_method   = phmm
pychopper_min_qual = 7.0
pychopper_min_len  = 50
```

All defaults are externally configurable. Custom primer FASTA, profile HMM, and primer configuration files can be supplied with:

```text
--pychopper_primers
--pychopper_phmm
--pychopper_config
```

When any custom primer/configuration input is supplied, the module does not also inject the default kit argument.

## Main downstream read set

The primary downstream channel contains only:

```text
<sample>.full_length.fastq.gz
```

Rescued reads are published separately as:

```text
<sample>.rescued.fastq.gz
```

They are **not concatenated into the main full-length dataset by default**.

## Count semantics

`<sample>.pychopper.summary.tsv` reports read counts obtained by counting FASTQ records in the input and output files. Therefore `rescued_fastq_reads` is explicitly a read-level FASTQ count.

The native Pychopper statistics file is retained unchanged as `<sample>.pychopper.stats.tsv`. Native rescue statistics may use segment-level semantics and therefore are not forced to reconcile with the read-level FASTQ count. Strand/orientation-specific statistics should be taken from the native Pychopper statistics/report until a version-aware parser is implemented.

## Provenance

NanoPlot and Pychopper version outputs are saved per sample. Container/executable selection is intentionally left to external Nextflow profiles so the core workflow does not embed site-specific software paths.
