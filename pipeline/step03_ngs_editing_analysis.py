"""Generate synthetic sample summaries for the plotting example."""

from random import Random

from demo_io import DEFAULT_OUTPUT, write_table


def run(output=DEFAULT_OUTPUT, seed=42):
    rng = Random(f"samples:{seed}")
    rows = (
        (f"S{i}", f"{rng.uniform(5, 80):.2f}", f"{rng.uniform(0.1, 5):.2f}", "synthetic")
        for i in range(1, 21)
    )
    write_table(output, "ngs_summary.csv",
                ("sample", "editing_rate", "indel_rate", "data_source"), rows)


if __name__ == "__main__":
    run()
