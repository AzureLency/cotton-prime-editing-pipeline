"""Summarize per-sample percentages from a CSV as JSON or a standalone HTML file."""

import argparse
import csv
import json
import math
import statistics
from pathlib import Path

VERSION = "0.1.0"
METRICS = {"editing_rate": "Editing rate", "indel_rate": "Indel rate"}
SOURCES = {"synthetic", "example", "user-provided", "unspecified"}


def summarize(path):
    """Validate one row per sample and give every sample equal weight."""
    values = {key: [] for key in METRICS}
    seen = set()
    source = None
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        header = reader.fieldnames or []
        if len(set(header)) != len(header) or any(not name.strip() for name in header):
            raise ValueError("Column names must be unique and nonempty")
        missing = {"sample", *METRICS} - set(header)
        if missing:
            raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
        for row in reader:
            line = f"Line {reader.line_num}"
            if None in row or None in row.values():
                raise ValueError(f"{line}: column count differs from header")
            sample = row["sample"].strip()
            if not sample or sample in seen:
                raise ValueError(f"{line}: empty or duplicate sample ID")
            seen.add(sample)
            label = row.get("data_source", "unspecified").strip().lower()
            if label not in SOURCES:
                raise ValueError(f"{line}: invalid data_source. Choose from {', '.join(sorted(SOURCES))}")
            if source is not None and label != source:
                raise ValueError(f"{line}: mixed data_source labels. Report each source separately")
            source = label
            for key in METRICS:
                try:
                    value = float(row[key])
                except ValueError:
                    raise ValueError(f"{line}: {key} must be numeric") from None
                if not math.isfinite(value) or not 0 <= value <= 100:
                    raise ValueError(f"{line}: {key} must be between 0 and 100")
                values[key].append(value)
    if not seen:
        raise ValueError("Expected at least one sample")
    return {
        "version": VERSION,
        "data_source": source,
        "sample_count": len(seen),
        "unit": "percent",
        "weighting": "equal per sample",
        "metrics": {
            key: {
                "min": min(series),
                "median": statistics.median(series),
                "mean": statistics.fmean(series),
                "max": max(series),
            }
            for key, series in values.items()
        },
    }


def html_report(report):
    """Render only aggregate numbers and controlled labels, with no external assets."""
    rows = []
    for key, label in METRICS.items():
        stats = report["metrics"][key]
        cells = "".join(f"<td>{stats[name]:.2f}%</td>" for name in ("min", "median", "mean", "max"))
        rows.append(f'<tr><th scope="row">{label}</th>{cells}</tr>')
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cotton PE | Sample summary</title>
<style>
body {{margin:0; background:#f2f5f4; color:#163832; font:16px/1.6 system-ui,sans-serif}}
main {{max-width:780px; margin:6vh auto; background:white; padding:clamp(1rem,5vw,3rem);
       border-top:6px solid #146858}}
header, footer {{font-size:.85rem; color:#41635f}}
h1 {{font-size:clamp(1.5rem,5vw,2.3rem); line-height:1.2; margin:1rem 0}}
strong {{background:#def3e8; padding:.2rem .5rem; border-radius:.25rem}}
div {{overflow:auto; margin:2rem 0 1rem}}
table {{width:100%; border-collapse:collapse; text-align:right; font-variant-numeric:tabular-nums}}
th,td {{padding:.8rem; border-bottom:1px solid #d6e4e1; white-space:nowrap}}
th:first-child {{text-align:left}}
thead {{background:#edf6f3}}
@media print {{main {{margin:0; padding:0}}}}
</style>
<main>
<header>COTTON PRIME EDITING PIPELINE &nbsp; / &nbsp; v{VERSION}</header>
<h1>Sample summary</h1>
<p>Samples &nbsp;<b>{report['sample_count']}</b> &emsp; Data source &nbsp;<strong>{report['data_source']}</strong></p>
<div><table aria-label="Percentages across samples">
<thead><tr><th>Metric</th><th>Minimum</th><th>Median</th><th>Mean</th><th>Maximum</th></tr></thead>
<tbody>{''.join(rows)}</tbody>
</table></div>
<footer>Each sample has equal weight. Values are rounded to two decimal places.
The report omits sample IDs and file paths.</footer>
</main>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    parser.add_argument("csv", type=Path, help="UTF-8 CSV with sample, editing_rate and indel_rate")
    parser.add_argument("-o", "--output", type=Path, help="new .html or .json file (default: JSON to stdout)")
    args = parser.parse_args()
    suffix = args.output.suffix.lower() if args.output else ".json"
    if suffix not in (".html", ".json"):
        parser.error("Output must end in .html or .json")
    try:
        report = summarize(args.csv)
        if suffix == ".html":
            rendered = html_report(report)
        else:
            rendered = json.dumps(report, indent=2, allow_nan=False) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as handle:
                handle.write(rendered)
        else:
            print(rendered, end="")
    except FileExistsError:
        parser.error("Output already exists. Choose another file name")
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
