"""Generate synthetic rows for an RT table formatting example."""

from random import Random

from demo_io import DEFAULT_OUTPUT, write_table


def run(output=DEFAULT_OUTPUT, seed=42):
    rng = Random(seed)
    rows = (
        (f"RTv{i}", f"{rng.uniform(12, 48):.2f}", "synthetic")
        for i in range(1, 51)
    )
    write_table(output, "rt_variant_scores.csv",
                ("RT_variant", "editing_efficiency", "data_source"), rows)


if __name__ == "__main__":
    run()
