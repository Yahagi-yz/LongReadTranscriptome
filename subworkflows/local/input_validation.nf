include { VALIDATE_INPUTS } from '../../modules/local/validate_inputs'

workflow LRT_INPUT_VALIDATION {
    take:
    samplesheet
    genome
    annotation
    library_type
    transcript_backend

    main:
    VALIDATE_INPUTS(samplesheet, genome, annotation, library_type, transcript_backend)

    sample_records = VALIDATE_INPUTS.out.validated_samplesheet
        .splitCsv(header: true)
        .map { row ->
            def meta = [
                id       : row.sample,
                group    : row.group,
                condition: row.condition ?: null,
                replicate: row.replicate ?: null,
                batch    : row.batch ?: null
            ]
            tuple(meta, file(row.fastq, checkIfExists: true))
        }

    emit:
    validated_samplesheet = VALIDATE_INPUTS.out.validated_samplesheet
    samples = sample_records
}
