# Cotton Prime Editing Pipeline

[![Demo checks](https://github.com/AzureLency/cotton-prime-editing-pipeline/actions/workflows/demo.yml/badge.svg?branch=main)](https://github.com/AzureLency/cotton-prime-editing-pipeline/actions/workflows/demo.yml)

Small, reproducible examples for working with tables from cotton prime-editing studies.
Use Python to check candidate metadata, Jupyter to inspect an RT table, and R to plot a sample summary.

**Data status** — All percentages are synthetic. The examples cover file handling and visualization only. They do not design guides, predict RT activity, or process sequencing reads.

## Quick start

From the repository root, run the following command with Python 3.10 or newer.
The CSV examples use only the standard library.

```bash
python pipeline/run_demo.py
```

Open `results/demo/tables/` to inspect the three CSVs.

| Output | Rows | Where the values come from |
| --- | ---: | --- |
| `pegRNA_design.csv` | 3 | IDs, targets and lengths copied from the [example CSV](data/pegRNA_library/pegRNA_candidates.csv) after validation |
| `rt_variant_scores.csv` | 50 | Synthetic RT labels and percentages for the notebook |
| `ngs_summary.csv` | 20 | Synthetic sample IDs and percentages for the R plot |

The tables are independent. The first table carries `data_source=example`, and both generated tables carry `data_source=synthetic`. The short [FASTA example](data/reference/Gh_D03_reference.fa) is unused.

The default seed is `42`. Rerunning replaces the demo tables in the selected directory.
Use a separate directory to compare runs or keep the default example intact.

```bash
python pipeline/run_demo.py --seed 7 --output-dir results/alternate
```

## Explore the output

### Plot the sample summary with base R

```bash
Rscript --vanilla pipeline/step04_efficiency_statistics.R
```

The script checks the synthetic labels and writes `results/demo/figures/editing_rate_hist.png`.
For a custom directory, pass the same directory as the last argument, for example `Rscript --vanilla pipeline/step04_efficiency_statistics.R results/alternate`.

### Inspect the RT table in Jupyter

After the default run, open the [RT example notebook](notebooks/RT_screening_demo.ipynb).
It checks the source labels, previews three rows and counts values in ten-point bins.

```bash
python -m pip install -r requirements.txt
jupyter lab notebooks/RT_screening_demo.ipynb
```

For an environment with both R and Jupyter, use `conda env create -f environment.yml` and `conda activate cotton-pe`.

## Maintenance

```bash
python -m unittest discover -s tests -v
```

Tests run in temporary directories. They check input validation, preservation of the example rows, reproducibility and output labels. The PNG test skips when `Rscript` is missing. [GitHub Actions](.github/workflows/demo.yml) runs the suite with R and executes the notebook on pull requests and updates to `main`.

**For users of earlier scripts** — The individual script names still work. Generated files now live under `results/demo/` to keep them separate from older results. The candidate table preserves `pegRNA_ID` and the lengths in the input file. All three tables now include `data_source`.
