# Cotton PE Report

A standalone command for summarizing editing and indel percentages across samples.
Requires Python 3.10 or later. All processing happens locally with the standard library.

## Start with the downloadable bundle

Extract the ZIP and open a terminal in the extracted directory. Open `example.html` in a browser for a preview, or generate new reports from the included synthetic CSV.

```bash
python report.py samples.csv -o summary.html
python report.py samples.csv -o summary.json
```

From a source checkout, use `python pipeline/report.py` in place of `python report.py`.
Omit `-o` to print JSON to standard output. Use a new file name on each run. The command creates missing output directories and refuses to overwrite files.

## Bring your own table

Save a comma-separated UTF-8 file with a header and one row per sample. The following two rows are synthetic.

```csv
sample,editing_rate,indel_rate,data_source
S01,3.25,0.85,synthetic
S02,5.75,1.15,synthetic
```

| Column | Rule |
| --- | --- |
| `sample` | Required. Nonempty unique ID after trimming whitespace. Case matters. |
| `editing_rate` | Required. Numeric percentage from 0 to 100 inclusive. |
| `indel_rate` | Required. Same units and bounds as editing rate. |
| `data_source` | Optional. Use one label throughout the file. Allowed values are `user-provided`, `synthetic`, `example` and `unspecified`. The default when omitted is `unspecified`. |

A value of `0.5` means 0.5%. Use a decimal point and omit the percent sign.
Columns may appear in any order. Extra metadata columns are ignored. Each row must have the same number of fields as the header. Missing rates are rejected. Report sources separately when they differ.

## Read the results

The mean gives each sample equal weight regardless of read depth. For the two rows above, the mean editing rate is 4.50%. The median is the middle value after sorting, or the average of the two middle values for an even number of samples.

The HTML table shows the minimum, median, mean and maximum rounded to two decimal places. JSON retains numeric values under `metrics.editing_rate` and `metrics.indel_rate` with keys `min`, `median`, `mean` and `max`. Both outputs include the input source label and sample count. Neither includes sample IDs, paths or additional metadata.

The command exits with status 0 on success and 2 for input or output errors. For a row-level error, check the line number in the message before rerunning.

[Source and issue tracker](https://github.com/AzureLency/cotton-prime-editing-pipeline) · MIT License
