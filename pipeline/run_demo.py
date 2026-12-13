"""Run the three CSV examples with only the Python standard library."""

import argparse
from pathlib import Path

import step01_design_pegRNA as candidates
import step02_rt_variant_analysis as variants
import step03_ngs_editing_analysis as samples
from demo_io import DEFAULT_OUTPUT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT,
                        help="demo directory (default: results/demo in the repository)")
    parser.add_argument("--seed", type=int, default=42, help="synthetic data seed (default: 42)")
    args = parser.parse_args()
    print(f"Demo only: example metadata and synthetic percentages (seed {args.seed}).")
    candidates.run(args.output_dir)
    variants.run(args.output_dir, args.seed)
    samples.run(args.output_dir, args.seed)


if __name__ == "__main__":
    main()
