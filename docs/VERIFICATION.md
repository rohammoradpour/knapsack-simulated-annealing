# Release verification

The following checks were performed during preparation of this repository:

- All six standard-library unit tests passed, including a complete replay of the 110,851-event animation.
- A full default SA run on the supplied 50-item dataset (seed 42) returned weight 100, objective 1,182 and 1,379 temperature levels.
- The separate four-algorithm benchmark executed to completion and every solution passed its built-in feasibility and DP-bound checks.
- Every notebook code cell parsed successfully. The complete multi-trial notebook was not rerun, so its original saved experimental output remains the source of the historical measurements.
- The generated animation embedded exactly the original canonical JSON. Its JavaScript passed a syntax check.
- All five extracted PNG charts passed image verification.
- Text sources and report text/metadata were screened for common credential formats, email addresses, and machine-local paths. This was a targeted check, not a guarantee against all possible hidden information.

The published values distinguish the current notebook results from older checkpoint CSVs and supplementary report-only experiments.
