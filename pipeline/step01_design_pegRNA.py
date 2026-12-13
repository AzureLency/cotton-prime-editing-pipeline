"""Validate and copy the example metadata. This step does no sequence design."""

import csv

from demo_io import DEFAULT_OUTPUT, ROOT, write_table

EXAMPLE = ROOT / "data" / "pegRNA_library" / "pegRNA_candidates.csv"
FIELDS = ("pegRNA_ID", "PBS_length", "RTT_length", "target")


def read_candidates(path):
    rows = []
    ids = set()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if sorted(reader.fieldnames or []) != sorted(FIELDS):
            raise ValueError(f"Expected exactly these columns: {', '.join(FIELDS)}")
        for row in reader:
            if None in row or not all((row[key] or "").strip() for key in FIELDS):
                raise ValueError(f"Line {reader.line_num}: missing or extra values")
            identifier, pbs, rtt, target = (row[key].strip() for key in FIELDS)
            if identifier in ids:
                raise ValueError(f"Line {reader.line_num}: duplicate ID {identifier}")
            for key, value in (("PBS_length", pbs), ("RTT_length", rtt)):
                if not value.isdecimal() or int(value) < 1:
                    raise ValueError(f"Line {reader.line_num}: {key} must be a positive integer")
            ids.add(identifier)
            rows.append((identifier, int(pbs), int(rtt), target, "example"))
    if not rows:
        raise ValueError("Expected at least one candidate row")
    return rows


def run(output=DEFAULT_OUTPUT, source=EXAMPLE):
    write_table(output, "pegRNA_design.csv", (*FIELDS, "data_source"), read_candidates(source))


if __name__ == "__main__":
    run()
