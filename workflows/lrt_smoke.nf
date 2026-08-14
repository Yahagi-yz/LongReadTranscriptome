process BOOTSTRAP_SMOKE {
    tag 'bootstrap'

    publishDir "${params.outdir}/pipeline_info", mode: 'copy'

    output:
    path 'bootstrap.txt', emit: bootstrap

    script:
    """
    cat > bootstrap.txt <<'TXT'
    LongReadTranscriptome bootstrap OK
    TXT
    """
}

workflow LRT_SMOKE {
    main:
    BOOTSTRAP_SMOKE()

    emit:
    bootstrap = BOOTSTRAP_SMOKE.out.bootstrap
}
