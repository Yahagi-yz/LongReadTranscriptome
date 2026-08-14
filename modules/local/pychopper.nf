process PYCHOPPER {
    tag "${meta.id}"
    label 'qc_medium'

    publishDir "${params.outdir}/02_full_length/${meta.id}", mode: 'copy'

    input:
    tuple val(meta), path(fastq)
    val kit
    val primer_fasta
    val phmm_file
    val primer_config

    output:
    tuple val(meta), path("${meta.id}.full_length.fastq.gz"), emit: full_length
    tuple val(meta), path("${meta.id}.rescued.fastq.gz"), emit: rescued
    tuple val(meta), path("${meta.id}.unclassified.fastq.gz"), emit: unclassified
    tuple val(meta), path("${meta.id}.length_fail.fastq.gz"), emit: length_fail
    tuple val(meta), path("${meta.id}.qc_fail.fastq.gz"), emit: qc_fail
    tuple val(meta), path("${meta.id}.pychopper.stats.tsv"), emit: native_stats
    tuple val(meta), path("${meta.id}.pychopper.summary.tsv"), emit: summary
    tuple val(meta), path("${meta.id}.pychopper.report.pdf"), emit: report
    tuple val(meta), path("${meta.id}.pychopper.version.txt"), emit: version

    script:
    def customConfigured = primer_fasta || phmm_file || primer_config
    def kitArg = (!customConfigured && kit) ? "-k '${kit}'" : ''
    def primerArg = primer_fasta ? "-b '${primer_fasta}'" : ''
    def phmmArg = phmm_file ? "-g '${phmm_file}'" : ''
    def configArg = primer_config ? "-c '${primer_config}'" : ''
    def cutoffArg = params.pychopper_cutoff != null ? "-q '${params.pychopper_cutoff}'" : ''
    def methodArg = params.pychopper_method ? "-m '${params.pychopper_method}'" : ''
    def extraArgs = params.pychopper_args ?: ''

    """
    pychopper \
        ${kitArg} \
        ${primerArg} \
        ${phmmArg} \
        ${configArg} \
        ${cutoffArg} \
        ${methodArg} \
        -Q '${params.pychopper_min_qual}' \
        -z '${params.pychopper_min_len}' \
        -t ${task.cpus} \
        -r ${meta.id}.pychopper.report.pdf \
        -u ${meta.id}.unclassified.fastq \
        -l ${meta.id}.length_fail.fastq \
        -w ${meta.id}.rescued.fastq \
        -S ${meta.id}.pychopper.stats.tsv \
        -K ${meta.id}.qc_fail.fastq \
        ${extraArgs} \
        ${fastq} \
        ${meta.id}.full_length.fastq

    for fq in \
        ${meta.id}.full_length.fastq \
        ${meta.id}.rescued.fastq \
        ${meta.id}.unclassified.fastq \
        ${meta.id}.length_fail.fastq \
        ${meta.id}.qc_fail.fastq
    do
        [[ -f "\${fq}" ]] || : > "\${fq}"
        gzip -f "\${fq}"
    done

    python3 ${projectDir}/bin/summarize_pychopper_outputs.py \
        --input ${fastq} \
        --full-length ${meta.id}.full_length.fastq.gz \
        --rescued ${meta.id}.rescued.fastq.gz \
        --unclassified ${meta.id}.unclassified.fastq.gz \
        --length-fail ${meta.id}.length_fail.fastq.gz \
        --qc-fail ${meta.id}.qc_fail.fastq.gz \
        --output ${meta.id}.pychopper.summary.tsv

    pychopper --version > ${meta.id}.pychopper.version.txt 2>&1 || \
        python3 -c 'import pychopper; print(getattr(pychopper, "__version__", "unknown"))' > ${meta.id}.pychopper.version.txt 2>&1
    """
}
