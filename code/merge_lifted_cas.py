from __future__ import annotations

import argparse
import gzip
import json
from pathlib import Path

import pandas as pd


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Merge UCSC liftOver output back into CAS GWAS rows.")
    parser.add_argument("--original-table", type=Path, required=True, help="Prepared CAS table with row_id")
    parser.add_argument("--lifted-bed", type=Path, required=True, help="liftOver mapped BED output")
    parser.add_argument("--unmapped-bed", type=Path, required=True, help="liftOver unmapped BED output")
    parser.add_argument("--output", type=Path, required=True, help="Output CAS GRCh38 TSV.gz")
    parser.add_argument("--summary", type=Path, required=True, help="JSON summary output")
    return parser.parse_args()


def count_unmapped_rows(path: Path) -> int:
    count = 0
    with path.open("rt") as handle:
        for line in handle:
            if not line.startswith("#"):
                count += 1
    return count


def main() -> None:
    args = parse_args()

    original = pd.read_csv(args.original_table, sep="\t")
    lifted = pd.read_csv(
        args.lifted_bed,
        sep="\t",
        header=None,
        names=["new_chrom", "new_start", "new_end", "row_id"],
    )

    lifted["row_id"] = lifted["row_id"].astype(int)
    lifted["chromosome"] = lifted["new_chrom"].astype(str).str.replace("chr", "", regex=False)
    lifted["base_pair_location"] = lifted["new_end"].astype(int)
    lifted = lifted[["row_id", "chromosome", "base_pair_location"]].drop_duplicates(subset=["row_id"], keep="first")

    merged = original.drop(columns=["chromosome", "base_pair_location"]).merge(lifted, on="row_id", how="inner")
    ordered_columns = [
        "chromosome",
        "variant_id",
        "base_pair_location",
        "effect_allele",
        "other_allele",
        "N",
        "effect_allele_frequency",
        "T",
        "SE_T",
        "P_noSPA",
        "beta",
        "standard_error",
        "p_value",
        "CONVERGE",
    ]
    merged = merged[ordered_columns]

    with gzip.open(args.output, "wt") as handle:
        merged.to_csv(handle, sep="\t", index=False)

    total_rows = len(original)
    mapped_rows = len(merged)
    unmapped_rows = count_unmapped_rows(args.unmapped_bed)
    summary = {
        "total_rows": total_rows,
        "mapped_rows": mapped_rows,
        "unmapped_rows": unmapped_rows,
        "loss_fraction": unmapped_rows / total_rows if total_rows else 0.0,
        "coordinate_convention": {
            "input": "GWAS base_pair_location is 1-based inclusive",
            "liftover_input_bed": "BED uses 0-based start, 1-based end",
            "output": "Updated chromosome and base_pair_location are reported as 1-based GRCh38 coordinates",
        },
    }
    args.summary.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()