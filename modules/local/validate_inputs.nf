process VALIDATE_INPUTS {
    tag 'input-validation'

    publishDir "${params.outdir}/pipeline_info", mode: 'copy'

    input:
    val samplesheet
    val genome
    val annotation
    val library_type
    val transcript_backend

    output:
    path 'validated_samplesheet.csv', emit: validated_samplesheet

    script:
    def annotationArg = annotation ? "--annotation '${annotation}'" : ''
    """
    python3 ${projectDir}/bin/validate_samplesheet.py \
        --input '${samplesheet}' \
        --output validated_samplesheet.csv \
        --genome '${genome ?: ''}' \
        ${annotationArg} \
        --library-type '${library_type}' \
        --transcript-backend '${transcript_backend}'
    """
}
