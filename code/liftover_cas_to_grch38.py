from __future__ import annotations

import gzip
import json
import subprocess
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path("/workspaces/responsible-ai/OBiWoW-2026-responsible-ai")
DATA_DIR = PROJECT_ROOT / "data"
GWAS_DIR = DATA_DIR / "gwas"
LIFTOVER_DIR = DATA_DIR / "liftover"
CODE_BIN_DIR = PROJECT_ROOT / "code" / "bin"
TASK2_DIR = PROJECT_ROOT / "task2"

CAS_INPUT = GWAS_DIR / "CAS.tsv.gz"
CHAIN_FILE = LIFTOVER_DIR / "hg19ToHg38.over.chain.gz"
LIFTOVER_BIN = CODE_BIN_DIR / "liftOver"

CAS_BED = TASK2_DIR / "CAS.hg19.bed"
CAS_LIFTED_BED = TASK2_DIR / "CAS.hg38.bed"
CAS_UNMAPPED = TASK2_DIR / "CAS.unmapped.bed"
CAS_LIFTED_TSV = TASK2_DIR / "CAS_lifted_GRCh38.tsv.gz"
CAS_LIFTOVER_SUMMARY = TASK2_DIR / "CAS_liftover_summary.json"


def load_cas() -> pd.DataFrame:
    with gzip.open(CAS_INPUT, "rt") as handle:
        df = pd.read_csv(handle, sep="\t")
    df = df.reset_index(names="row_id")
    df["chromosome"] = df["chromosome"].astype(str)
    df["base_pair_location"] = pd.to_numeric(df["base_pair_location"], errors="coerce")
    df = df.dropna(subset=["base_pair_location"]).copy()
    df["base_pair_location"] = df["base_pair_location"].astype(int)
    return df


def write_bed(df: pd.DataFrame) -> None:
    bed_df = pd.DataFrame(
        {
            "chrom": "chr" + df["chromosome"],
            "start": df["base_pair_location"] - 1,
            "end": df["base_pair_location"],
            "row_id": df["row_id"],
        }
    )
    bed_df.to_csv(CAS_BED, sep="\t", header=False, index=False)


def run_liftover() -> None:
    subprocess.run(
        [
            str(LIFTOVER_BIN),
            str(CAS_BED),
            str(CHAIN_FILE),
            str(CAS_LIFTED_BED),
            str(CAS_UNMAPPED),
        ],
        check=True,
    )


def load_lifted_coordinates() -> pd.DataFrame:
    lifted = pd.read_csv(
        CAS_LIFTED_BED,
        sep="\t",
        header=None,
        names=["new_chrom", "new_start", "new_end", "row_id"],
    )
    lifted["row_id"] = lifted["row_id"].astype(int)
    lifted["chromosome"] = lifted["new_chrom"].astype(str).str.replace("chr", "", regex=False)
    lifted["base_pair_location"] = lifted["new_end"].astype(int)
    lifted = lifted[["row_id", "chromosome", "base_pair_location"]]
    lifted = lifted.drop_duplicates(subset=["row_id"], keep="first")
    return lifted


def load_unmapped_count() -> int:
    unmapped_count = 0
    with open(CAS_UNMAPPED, "rt") as handle:
        for line in handle:
            if not line.startswith("#"):
                unmapped_count += 1
    return unmapped_count


def main() -> None:
    TASK2_DIR.mkdir(parents=True, exist_ok=True)

    cas = load_cas()
    total_rows = len(cas)

    write_bed(cas)
    run_liftover()

    lifted = load_lifted_coordinates()
    cas_lifted = cas.drop(columns=["chromosome", "base_pair_location"]).merge(lifted, on="row_id", how="inner")

    cas_lifted = cas_lifted[[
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
        "row_id",
    ]]

    with gzip.open(CAS_LIFTED_TSV, "wt") as handle:
        cas_lifted.to_csv(handle, sep="\t", index=False)

    mapped_rows = len(cas_lifted)
    unmapped_rows = load_unmapped_count()
    lost_rows = total_rows - mapped_rows

    summary = {
        "input_file": str(CAS_INPUT),
        "target_build": "GRCh38",
        "total_rows": total_rows,
        "mapped_rows": mapped_rows,
        "unmapped_rows_reported_by_liftover": unmapped_rows,
        "lost_rows": lost_rows,
        "loss_fraction": lost_rows / total_rows if total_rows else 0.0,
        "output_file": str(CAS_LIFTED_TSV),
    }

    CAS_LIFTOVER_SUMMARY.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()