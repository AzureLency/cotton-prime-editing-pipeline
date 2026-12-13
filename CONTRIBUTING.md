# Contributing

For a bug report, include your operating system, Python version, exact command, expected behavior and the error message. Replace private identifiers and data with a minimal synthetic CSV that reproduces the problem. Remove local paths from logs.

## Local checks

Run from the repository root with Python 3.10 or newer.

```bash
python -m unittest discover -s tests -v
python scripts/build_release.py
```

The plot check uses base R and skips when `Rscript` is unavailable. The bundle check runs the report command from an extracted archive and compares the generated HTML and JSON with the example files.

For changes to the notebook or generated tables, also run the following commands in a clean environment.

```bash
python -m pip install -r requirements.txt
python pipeline/run_demo.py
jupyter nbconvert --to notebook --execute notebooks/RT_screening_demo.ipynb --output-dir results/demo
```

## Pull requests

Keep each change focused. Include a regression test for fixes, update the input or output documentation when formats change, and describe which checks you ran. Keep the standalone report compatible with the Python standard library. Leave generated reports, credentials and unpublished data out of commits.
