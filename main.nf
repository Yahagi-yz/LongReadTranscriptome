nextflow.enable.dsl = 2

include { LRT_SMOKE } from './workflows/lrt_smoke'
include { LRT_INPUT_VALIDATION } from './subworkflows/local/input_validation'

workflow {
    log.info """
    LongReadTranscriptome
    ----------------------
    library_type      : ${params.library_type}
    transcript_backend: ${params.transcript_backend}
    outdir            : ${params.outdir}
    """.stripIndent()

    if (params.input) {
        def inputPath = file(params.input, checkIfExists: false).toString()
        def genomePath = params.genome ? file(params.genome, checkIfExists: false).toString() : null
        def annotationPath = params.annotation ? file(params.annotation, checkIfExists: false).toString() : null

        LRT_INPUT_VALIDATION(
            inputPath,
            genomePath,
            annotationPath,
            params.library_type,
            params.transcript_backend
        )
    } else {
        log.info 'No --input supplied; running bootstrap smoke workflow.'
        LRT_SMOKE()
    }
}
