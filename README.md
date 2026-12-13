# Cotton Prime Editing Pipeline

[![Demo checks](https://github.com/AzureLency/cotton-prime-editing-pipeline/actions/workflows/demo.yml/badge.svg?branch=main)](https://github.com/AzureLency/cotton-prime-editing-pipeline/actions/workflows/demo.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-17695b)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-245781)](https://www.python.org/)

Turn a per-sample CSV from a cotton prime-editing study into an offline HTML report or a machine-readable JSON summary. The reporting command runs locally with **Python 3.10+** and uses only the standard library.

[Download the latest release](https://github.com/AzureLency/cotton-prime-editing-pipeline/releases/latest) · [Input format and examples](docs/report.md) · [Changelog](CHANGELOG.md)

## Generate a report

**With the portable ZIP**, extract the files and run `python report.py samples.csv -o summary.html` in the extracted directory. Open `summary.html` in a browser.

**With a source checkout**, run these commands from the repository root to generate an example table and report.

```bash
python pipeline/run_demo.py
python pipeline/report.py results/demo/tables/ngs_summary.csv -o results/summary.html
```

To summarize your own data, replace `samples.csv` with the path to your table.

```bash
python pipeline/report.py samples.csv -o results/study.html
python pipeline/report.py samples.csv -o results/study.json
```

Reports use new file names to protect existing results. Omit `-o` to print JSON to the terminal.

## Input and interpretation

Start with one row per sample and three required columns. The optional `data_source` column identifies the origin of the values. These two example rows are synthetic.

```csv
sample,editing_rate,indel_rate,data_source
S01,3.25,0.85,synthetic
S02,5.75,1.15,synthetic
```

| Metric | Minimum | Median | Mean | Maximum |
| --- | ---: | ---: | ---: | ---: |
| Editing rate | 3.25% | 4.50% | 4.50% | 5.75% |
| Indel rate | 0.85% | 1.00% | 1.00% | 1.15% |

The command takes precomputed percentages in the range 0–100. Each sample receives equal weight regardless of read depth. Input checks catch duplicate IDs, missing values, out-of-range percentages and mixed source labels. Reports omit sample identifiers and file paths.

## Additional tools

| Tool | Purpose |
| --- | --- |
| [Candidate table](pipeline/step01_design_pegRNA.py) | Validate and copy the [bundled metadata](data/pegRNA_library/pegRNA_candidates.csv), preserving IDs, targets and lengths. |
| [Example generator](pipeline/run_demo.py) | Write three independent tables to `results/demo/tables/`. Use `--seed 7 --output-dir results/alternate` to keep a separate run. |
| [RT notebook](notebooks/RT_screening_demo.ipynb) | Inspect source labels and the distribution of 50 synthetic values. |
| [R plot](pipeline/step04_efficiency_statistics.R) | Draw a histogram of 20 synthetic sample percentages with base R. |

The bundled RT and sample percentages are simulated. The report command reads summary tables directly. Raw read processing, guide design and activity prediction are outside the scope of this release.

After generating the default example, the optional R and Jupyter tools can be run independently.

```bash
Rscript --vanilla pipeline/step04_efficiency_statistics.R
```

```bash
python -m pip install -r requirements.txt
jupyter lab notebooks/RT_screening_demo.ipynb
```

For an environment with both R and Jupyter, use `conda env create -f environment.yml` and `conda activate cotton-pe`.

## Contributing

See the [contribution guide](CONTRIBUTING.md) for local checks, packaging and bug reports. Run the suite with `python -m unittest discover -s tests -v`.

Released under the [MIT License](LICENSE).
