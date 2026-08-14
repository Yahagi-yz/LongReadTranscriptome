process NANOPLOT {
    tag "${meta.id}"
    label 'qc_medium'

    publishDir "${params.outdir}/01_qc/${meta.id}/raw", mode: 'copy'

    input:
    tuple val(meta), path(fastq)

    output:
    tuple val(meta), path("${meta.id}.nanoplot"), emit: report
    tuple val(meta), path("${meta.id}.nanoplot.version.txt"), emit: version

    script:
    def extraArgs = params.nanoplot_args ?: ''
    """
    mkdir -p ${meta.id}.nanoplot

    NanoPlot \
        --fastq ${fastq} \
        --outdir ${meta.id}.nanoplot \
        --threads ${task.cpus} \
        --tsv_stats \
        ${extraArgs}

    NanoPlot --version > ${meta.id}.nanoplot.version.txt 2>&1
    """
}
