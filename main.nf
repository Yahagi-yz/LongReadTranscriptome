nextflow.enable.dsl = 2

include { LRT_SMOKE } from './workflows/lrt_smoke'

workflow {
    log.info """
    LongReadTranscriptome
    ----------------------
    library_type      : ${params.library_type}
    transcript_backend: ${params.transcript_backend}
    outdir            : ${params.outdir}
    """.stripIndent()

    LRT_SMOKE()
}
