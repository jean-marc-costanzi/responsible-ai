from __future__ import annotations

import argparse
import gzip
from pathlib import Path

import pandas as pd


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare CAS GWAS rows for UCSC liftOver.")
    parser.add_argument("--input", type=Path, required=True, help="Input CAS.tsv.gz file")
    parser.add_argument("--bed-output", type=Path, required=True, help="Output BED file for liftOver")
    parser.add_argument("--table-output", type=Path, required=True, help="Output TSV with row_id and original GWAS columns")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    with gzip.open(args.input, "rt") as handle:
        df = pd.read_csv(handle, sep="\t")

    df = df.reset_index(names="row_id")
    df["chromosome"] = df["chromosome"].astype(str)
    df["base_pair_location"] = pd.to_numeric(df["base_pair_location"], errors="coerce")
    df = df.dropna(subset=["base_pair_location"]).copy()
    df["base_pair_location"] = df["base_pair_location"].astype(int)

    bed_df = pd.DataFrame(
        {
            "chrom": "chr" + df["chromosome"],
            "start": df["base_pair_location"] - 1,
            "end": df["base_pair_location"],
            "row_id": df["row_id"],
        }
    )
    bed_df.to_csv(args.bed_output, sep="\t", header=False, index=False)
    df.to_csv(args.table_output, sep="\t", index=False)


if __name__ == "__main__":
    main()