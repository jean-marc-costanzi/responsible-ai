from __future__ import annotations

import gzip
import math
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


PROJECT_ROOT = Path("/workspaces/responsible-ai/OBiWoW-2026-responsible-ai")
TASK2_DIR = PROJECT_ROOT / "task2"
DATA_DIR = PROJECT_ROOT / "data" / "gwas"

CAS_PATH = TASK2_DIR / "CAS_lifted_GRCh38.tsv.gz"
IHD_PATH = DATA_DIR / "IHD.tsv.gz"

OUTPUT_ALL = TASK2_DIR / "miami_grch38_p001.png"
OUTPUT_CHR19 = TASK2_DIR / "miami_grch38_p001_chr19.png"

COMMON_P_THRESHOLD = 0.01


def chromosome_sort_key(chrom: str) -> int | None:
    if chrom.isdigit():
        value = int(chrom)
        if 1 <= value <= 22:
            return value
    if chrom in {"23", "X"}:
        return 23
    if chrom in {"24", "Y"}:
        return 24
    return None


def normalize_chromosome(chrom: str) -> str:
    chrom = str(chrom).replace("chr", "")
    if chrom == "23":
        return "X"
    if chrom == "24":
        return "Y"
    return chrom


def load_gwas_table(path: Path, p_threshold: float) -> pd.DataFrame:
    with gzip.open(path, "rt") as handle:
        df = pd.read_csv(
            handle,
            sep="\t",
            usecols=["chromosome", "base_pair_location", "p_value"],
            dtype={"chromosome": "string"},
        )

    df = df.rename(columns={"chromosome": "chrom", "base_pair_location": "position"})
    df["chrom"] = df["chrom"].map(normalize_chromosome)
    df["position"] = pd.to_numeric(df["position"], errors="coerce")
    df["p_value"] = pd.to_numeric(df["p_value"], errors="coerce")
    df = df.dropna(subset=["chrom", "position", "p_value"])
    df = df[(df["position"] > 0) & (df["p_value"] > 0) & (df["p_value"] < p_threshold)].copy()
    df["chrom_order"] = df["chrom"].map(chromosome_sort_key)
    df = df.dropna(subset=["chrom_order"]).copy()
    df["chrom_order"] = df["chrom_order"].astype(int)
    df["minus_log10_p"] = -np.log10(df["p_value"])
    df = df.sort_values(["chrom_order", "position"], kind="mergesort").reset_index(drop=True)
    return df


def build_genome_axis(datasets: Iterable[pd.DataFrame], chromosomes: list[str] | None = None) -> tuple[dict[str, int], list[tuple[str, float]]]:
    chromosome_lengths: dict[str, int] = {}
    for df in datasets:
        working_df = df if chromosomes is None else df[df["chrom"].isin(chromosomes)]
        if working_df.empty:
            continue
        maxima = working_df.groupby("chrom", sort=False)["position"].max()
        for chrom, max_pos in maxima.items():
            chromosome_lengths[chrom] = max(chromosome_lengths.get(chrom, 0), int(max_pos))

    ordered_chromosomes = sorted(chromosome_lengths, key=lambda chrom: chromosome_sort_key(chrom) or math.inf)
    offsets: dict[str, int] = {}
    tick_positions: list[tuple[str, float]] = []
    current_offset = 0
    spacing = 1_000_000

    for chrom in ordered_chromosomes:
        offsets[chrom] = current_offset
        chrom_length = chromosome_lengths[chrom]
        tick_positions.append((chrom, current_offset + chrom_length / 2))
        current_offset += chrom_length + spacing

    return offsets, tick_positions


def add_plot_positions(df: pd.DataFrame, offsets: dict[str, int]) -> pd.DataFrame:
    plot_df = df[df["chrom"].isin(offsets)].copy()
    plot_df["plot_x"] = plot_df["position"] + plot_df["chrom"].map(offsets)
    return plot_df


def draw_miami_plot(cas_df: pd.DataFrame, ihd_df: pd.DataFrame, output_path: Path, title: str, chromosomes: list[str] | None = None) -> None:
    offsets, tick_positions = build_genome_axis([cas_df, ihd_df], chromosomes)
    cas_plot = add_plot_positions(cas_df if chromosomes is None else cas_df[cas_df["chrom"].isin(chromosomes)], offsets)
    ihd_plot = add_plot_positions(ihd_df if chromosomes is None else ihd_df[ihd_df["chrom"].isin(chromosomes)], offsets)

    fig, ax = plt.subplots(figsize=(16, 8), constrained_layout=True)
    ax.scatter(cas_plot["plot_x"], cas_plot["minus_log10_p"], s=5, c="#1f77b4", alpha=0.65, linewidths=0, rasterized=True, label="CAS (lifted to GRCh38)")
    ax.scatter(ihd_plot["plot_x"], -ihd_plot["minus_log10_p"], s=5, c="#d62728", alpha=0.65, linewidths=0, rasterized=True, label="IHD (GRCh38)")

    for chrom, _ in tick_positions:
        ax.axvline(offsets[chrom], color="#d9d9d9", linewidth=0.8, zorder=0)

    ax.axhline(0, color="black", linewidth=1)
    max_y = max(float(cas_plot["minus_log10_p"].max()) if not cas_plot.empty else 0.0,
                float(ihd_plot["minus_log10_p"].max()) if not ihd_plot.empty else 0.0)
    y_limit = max(2.0, math.ceil(max_y) + 0.5)

    ax.set_ylim(-y_limit, y_limit)
    ax.set_ylabel("-log10(p-value)")
    ax.set_xlabel("Chromosome")
    ax.set_xticks([x for _, x in tick_positions])
    ax.set_xticklabels([c for c, _ in tick_positions])
    ax.set_title(title)
    ax.legend(loc="upper right")
    ax.text(0.01, 0.98, "CAS", transform=ax.transAxes, ha="left", va="top", fontsize=11, color="#1f77b4")
    ax.text(0.01, 0.02, "IHD", transform=ax.transAxes, ha="left", va="bottom", fontsize=11, color="#d62728")

    fig.savefig(output_path, dpi=300)
    plt.close(fig)


def main() -> None:
    cas = load_gwas_table(CAS_PATH, COMMON_P_THRESHOLD)
    ihd = load_gwas_table(IHD_PATH, COMMON_P_THRESHOLD)
    draw_miami_plot(cas, ihd, OUTPUT_ALL, "Miami plot of CAS and IHD on GRCh38 (p < 0.01)")
    draw_miami_plot(cas, ihd, OUTPUT_CHR19, "Miami plot of CAS and IHD on GRCh38 (chromosome 19, p < 0.01)", chromosomes=["19"])


if __name__ == "__main__":
    main()