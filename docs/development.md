# Development workflow

## Principle

Every meaningful implementation change starts from a GitHub Issue. Avoid mixing unrelated modules in the same branch or pull request.

## Standard lifecycle

```text
Issue
  -> issue/<number>-<short-name>
  -> implementation
  -> local/static checks
  -> draft PR to main
  -> HPC validation
  -> feedback/fix
  -> merge
```

## Branch naming

Use:

```text
issue/<issue-number>-<short-description>
```

Example:

```text
issue/4-qc-pychopper-full-length
```

## Pull requests

Each PR should:

- reference its source Issue;
- describe changed files and I/O contracts;
- document validation performed;
- list unresolved HPC or biological assumptions;
- avoid closing the Issue until required checks are complete.

## HPC feedback

When an HPC run fails or produces suspicious biological output, create or update a focused Issue containing:

- pipeline commit/PR;
- Nextflow version;
- executed command;
- relevant config/profile;
- failing process name;
- `.command.sh` / `.command.err` / key log excerpt;
- expected behavior;
- observed behavior;
- minimal paths/metadata needed to reproduce the problem.

Do not apply undocumented one-off fixes directly to `main`.

## Configuration boundary

Core source code must remain portable. Site-specific scheduler settings, absolute filesystem paths, queues, Singularity bind paths, and cluster options belong in external or profile config files.

## V0.1 validation order

1. bootstrap smoke test;
2. input validation;
3. single-sample QC/full-length classification;
4. single-sample alignment;
5. transcript discovery;
6. cohort annotation freeze;
7. cross-sample quantification;
8. differential modules;
9. full HPC integration run.
