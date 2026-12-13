# Changelog

## [0.1.0](https://github.com/AzureLency/cotton-prime-editing-pipeline/releases/tag/v0.1.0) — 2026-12-13

First public release of Cotton Prime Editing Pipeline.

- Validate per-sample CSV files and export offline HTML reports or JSON summaries with Python 3.10+.
- Check sample identifiers, percentage ranges and source labels before writing output.
- Preserve candidate metadata and generate reproducible synthetic examples with an explicit seed.
- Inspect example tables in Jupyter and plot a synthetic distribution with base R.
- Provide a portable report bundle with an example CSV, both reports, documentation and an MIT license.

Users of the original scripts can find generated examples under `results/demo/`. Example tables now include a `data_source` column.
