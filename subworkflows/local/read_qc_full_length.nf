include { NANOPLOT } from '../../modules/local/nanoplot'
include { PYCHOPPER } from '../../modules/local/pychopper'

workflow LRT_READ_QC_FULL_LENGTH {
    take:
    samples

    main:
    def primerPath = params.pychopper_primers ? file(params.pychopper_primers, checkIfExists: false).toString() : null
    def phmmPath = params.pychopper_phmm ? file(params.pychopper_phmm, checkIfExists: false).toString() : null
    def configPath = params.pychopper_config ? file(params.pychopper_config, checkIfExists: false).toString() : null

    NANOPLOT(samples)
    PYCHOPPER(
        samples,
        params.pychopper_kit,
        primerPath,
        phmmPath,
        configPath
    )

    emit:
    primary_full_length = PYCHOPPER.out.full_length
    rescued = PYCHOPPER.out.rescued
    unclassified = PYCHOPPER.out.unclassified
    length_fail = PYCHOPPER.out.length_fail
    qc_fail = PYCHOPPER.out.qc_fail
    pychopper_stats = PYCHOPPER.out.native_stats
    pychopper_summary = PYCHOPPER.out.summary
    nanoplot_report = NANOPLOT.out.report
}
