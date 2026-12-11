from __future__ import annotations

import argparse
import gzip
import math
import re
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


DEFAULT_PROJECT_ROOT = Path("/workspaces/responsible-ai/OBiWoW-2026-responsible-ai")
DEFAULT_TASK3_DIR = DEFAULT_PROJECT_ROOT / "task3"
DEFAULT_TASK4_DIR = DEFAULT_PROJECT_ROOT / "task4"
DEFAULT_DATA_DIR = DEFAULT_PROJECT_ROOT / "data"

DEFAULT_CAS_PATH = DEFAULT_TASK3_DIR / "CAS_GRCh38.tsv.gz"
DEFAULT_IHD_PATH = DEFAULT_DATA_DIR / "gwas" / "IHD.tsv.gz"
DEFAULT_GTF_PATH = DEFAULT_DATA_DIR / "annotation" / "gencode.v50.primary_assembly.genes.gtf.gz"

DEFAULT_OUTPUT_ALL = DEFAULT_TASK3_DIR / "miami_grch38.png"
DEFAULT_OUTPUT_CHR19 = DEFAULT_TASK3_DIR / "miami_grch38_chr19.png"
DEFAULT_OUTPUT_ANNOTATED = DEFAULT_TASK4_DIR / "miami_grch38_annotated.png"

MAX_LABELS_PER_STUDY = 6
MIN_PEAK_SPACING_BP = 1_000_000

GENE_NAME_PATTERN = re.compile(r'gene_name "([^"]+)"')
GENE_TYPE_PATTERN = re.compile(r'gene_type "([^"]+)"')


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
    chrom = str(chrom).strip().replace("chr", "")
    if chrom == "23":
        return "X"
    if chrom == "24":
        return "Y"
    return chrom


def load_gwas_table(path: Path) -> pd.DataFrame:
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
    df = df[(df["position"] > 0) & (df["p_value"] > 0) & (df["p_value"] <= 1)].copy()
    df["position"] = df["position"].astype(int)
    df["chrom_order"] = df["chrom"].map(chromosome_sort_key)
    df = df.dropna(subset=["chrom_order"]).copy()
    df["chrom_order"] = df["chrom_order"].astype(int)
    df["minus_log10_p"] = -np.log10(df["p_value"])
    df = df.sort_values(["chrom_order", "position"], kind="mergesort").reset_index(drop=True)
    return df


def parse_gtf_attributes(attributes: str) -> tuple[str | None, str | None]:
    gene_name_match = GENE_NAME_PATTERN.search(attributes)
    gene_type_match = GENE_TYPE_PATTERN.search(attributes)
    gene_name = gene_name_match.group(1) if gene_name_match else None
    gene_type = gene_type_match.group(1) if gene_type_match else None
    return gene_name, gene_type


def load_protein_coding_genes(path: Path) -> pd.DataFrame:
    records: list[dict[str, object]] = []
    with gzip.open(path, "rt") as handle:
        for line in handle:
            if not line or line.startswith("#"):
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) != 9:
                continue
            chrom, _source, feature, start, end, _score, _strand, _frame, attributes = fields
            if feature != "gene":
                continue
            gene_name, gene_type = parse_gtf_attributes(attributes)
            if gene_type != "protein_coding" or not gene_name:
                continue
            normalized_chrom = normalize_chromosome(chrom)
            chrom_order = chromosome_sort_key(normalized_chrom)
            if chrom_order is None:
                continue
            records.append(
                {
                    "chrom": normalized_chrom,
                    "start": int(start),
                    "end": int(end),
                    "gene_name": gene_name,
                    "chrom_order": chrom_order,
                }
            )

    genes = pd.DataFrame.from_records(records)
    if genes.empty:
        return genes
    genes = genes.sort_values(["chrom_order", "start", "end", "gene_name"], kind="mergesort").reset_index(drop=True)
    return genes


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


def select_top_peaks(df: pd.DataFrame, max_labels: int = MAX_LABELS_PER_STUDY, min_spacing_bp: int = MIN_PEAK_SPACING_BP) -> pd.DataFrame:
    ranked = df.sort_values(["p_value", "chrom_order", "position"], kind="mergesort").reset_index(drop=True)
    selected_rows: list[pd.Series] = []
    selected_by_chrom: dict[str, list[int]] = {}

    for _, row in ranked.iterrows():
        chrom = str(row["chrom"])
        position = int(row["position"])
        existing = selected_by_chrom.setdefault(chrom, [])
        if any(abs(position - prior_position) < min_spacing_bp for prior_position in existing):
            continue
        selected_rows.append(row)
        existing.append(position)
        if len(selected_rows) >= max_labels:
            break

    if not selected_rows:
        return pd.DataFrame(columns=list(df.columns))
    selected = pd.DataFrame(selected_rows).reset_index(drop=True)
    return selected


def annotate_with_nearest_gene(peaks: pd.DataFrame, genes: pd.DataFrame) -> pd.DataFrame:
    if peaks.empty:
        annotated = peaks.copy()
        annotated["gene_name"] = pd.Series(dtype="string")
        annotated["gene_distance_bp"] = pd.Series(dtype="int64")
        return annotated

    gene_groups = {chrom: group.reset_index(drop=True) for chrom, group in genes.groupby("chrom", sort=False)}
    annotated_records: list[dict[str, object]] = []

    for _, peak in peaks.iterrows():
        chrom = str(peak["chrom"])
        position = int(peak["position"])
        chrom_genes = gene_groups.get(chrom)
        gene_name = None
        distance = None

        if chrom_genes is not None and not chrom_genes.empty:
            overlaps = chrom_genes[(chrom_genes["start"] <= position) & (chrom_genes["end"] >= position)]
            if not overlaps.empty:
                best = overlaps.sort_values(["start", "gene_name"], kind="mergesort").iloc[0]
                gene_name = str(best["gene_name"])
                distance = 0
            else:
                starts_after = chrom_genes[chrom_genes["start"] > position].copy()
                starts_after["distance"] = starts_after["start"] - position
                ends_before = chrom_genes[chrom_genes["end"] < position].copy()
                ends_before["distance"] = position - ends_before["end"]
                candidates = pd.concat([starts_after, ends_before], ignore_index=True)
                if not candidates.empty:
                    best = candidates.sort_values(["distance", "start", "gene_name"], kind="mergesort").iloc[0]
                    gene_name = str(best["gene_name"])
                    distance = int(best["distance"])

        record = peak.to_dict()
        record["gene_name"] = gene_name if gene_name is not None else "NA"
        record["gene_distance_bp"] = int(distance) if distance is not None else -1
        annotated_records.append(record)

    return pd.DataFrame.from_records(annotated_records)


def add_peak_labels(ax: plt.Axes, peaks: pd.DataFrame, study_label: str, sign: int, y_limit: float) -> None:
    if peaks.empty:
        return

    peaks = peaks.sort_values(["chrom_order", "plot_x"], kind="mergesort").reset_index(drop=True)
    n = len(peaks)
    vertical_base = y_limit * 0.11
    vertical_step = y_limit * 0.055
    horizontal_step = max(1.5e6, float(peaks["plot_x"].max() - peaks["plot_x"].min()) * 0.012 if n > 1 else 1.5e6)

    for idx, (_, peak) in enumerate(peaks.iterrows(), start=1):
        peak_x = float(peak["plot_x"])
        peak_y = float(peak["minus_log10_p"]) * sign
        level = (idx - 1) % 3
        direction = -1 if idx % 2 == 0 else 1
        label_x = peak_x + direction * horizontal_step * (1 + (idx - 1) // 3)
        label_y = peak_y + sign * (vertical_base + level * vertical_step)
        distance_text = "overlap" if int(peak["gene_distance_bp"]) == 0 else (f"{int(peak['gene_distance_bp']):,} bp" if int(peak["gene_distance_bp"]) > 0 else "no gene")
        label = f"{study_label}{idx}: {peak['gene_name']}\nchr{peak['chrom']}:{int(peak['position']):,} ({distance_text})"

        ax.annotate(
            label,
            xy=(peak_x, peak_y),
            xytext=(label_x, label_y),
            textcoords="data",
            ha="left" if direction > 0 else "right",
            va="bottom" if sign > 0 else "top",
            fontsize=8,
            color="black",
            arrowprops={"arrowstyle": "-", "color": "#4d4d4d", "lw": 0.8, "shrinkA": 2, "shrinkB": 2},
            bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": "#7f7f7f", "lw": 0.6, "alpha": 0.9},
            clip_on=False,
            zorder=5,
        )


def draw_miami_plot(cas_df: pd.DataFrame, ihd_df: pd.DataFrame, output_path: Path, title: str, chromosomes: list[str] | None = None) -> None:
    offsets, tick_positions = build_genome_axis([cas_df, ihd_df], chromosomes)
    cas_plot = add_plot_positions(cas_df if chromosomes is None else cas_df[cas_df["chrom"].isin(chromosomes)], offsets)
    ihd_plot = add_plot_positions(ihd_df if chromosomes is None else ihd_df[ihd_df["chrom"].isin(chromosomes)], offsets)

    fig, ax = plt.subplots(figsize=(16, 8), constrained_layout=True)
    ax.scatter(cas_plot["plot_x"], cas_plot["minus_log10_p"], s=5, c="#1f77b4", alpha=0.65, linewidths=0, rasterized=True, label="CAS (GRCh38)")
    ax.scatter(ihd_plot["plot_x"], -ihd_plot["minus_log10_p"], s=5, c="#d62728", alpha=0.65, linewidths=0, rasterized=True, label="IHD")

    for chrom, _ in tick_positions:
        ax.axvline(offsets[chrom], color="#d9d9d9", linewidth=0.8, zorder=0)

    ax.axhline(0, color="black", linewidth=1)
    max_y = max(
        float(cas_plot["minus_log10_p"].max()) if not cas_plot.empty else 0.0,
        float(ihd_plot["minus_log10_p"].max()) if not ihd_plot.empty else 0.0,
    )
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


def draw_annotated_miami_plot(
    cas_df: pd.DataFrame,
    ihd_df: pd.DataFrame,
    genes: pd.DataFrame,
    output_path: Path,
    title: str,
) -> None:
    offsets, tick_positions = build_genome_axis([cas_df, ihd_df])
    cas_plot = add_plot_positions(cas_df, offsets)
    ihd_plot = add_plot_positions(ihd_df, offsets)

    cas_peaks = add_plot_positions(annotate_with_nearest_gene(select_top_peaks(cas_df), genes), offsets)
    ihd_peaks = add_plot_positions(annotate_with_nearest_gene(select_top_peaks(ihd_df), genes), offsets)

    fig, ax = plt.subplots(figsize=(20, 10), constrained_layout=True)
    ax.scatter(cas_plot["plot_x"], cas_plot["minus_log10_p"], s=5, c="#1f77b4", alpha=0.55, linewidths=0, rasterized=True, label="CAS (GRCh38)")
    ax.scatter(ihd_plot["plot_x"], -ihd_plot["minus_log10_p"], s=5, c="#d62728", alpha=0.55, linewidths=0, rasterized=True, label="IHD")

    if not cas_peaks.empty:
        ax.scatter(cas_peaks["plot_x"], cas_peaks["minus_log10_p"], s=28, c="#0b4f8a", edgecolors="white", linewidths=0.5, zorder=4)
    if not ihd_peaks.empty:
        ax.scatter(ihd_peaks["plot_x"], -ihd_peaks["minus_log10_p"], s=28, c="#a61d1d", edgecolors="white", linewidths=0.5, zorder=4)

    for chrom, _ in tick_positions:
        ax.axvline(offsets[chrom], color="#d9d9d9", linewidth=0.8, zorder=0)

    ax.axhline(0, color="black", linewidth=1)
    max_y = max(
        float(cas_plot["minus_log10_p"].max()) if not cas_plot.empty else 0.0,
        float(ihd_plot["minus_log10_p"].max()) if not ihd_plot.empty else 0.0,
    )
    y_limit = max(2.0, math.ceil(max_y) + 2.5)

    ax.set_ylim(-y_limit, y_limit)
    ax.set_ylabel("-log10(p-value)")
    ax.set_xlabel("Chromosome")
    ax.set_xticks([x for _, x in tick_positions])
    ax.set_xticklabels([c for c, _ in tick_positions])
    ax.set_title(title)
    ax.legend(loc="upper right")
    ax.text(0.01, 0.98, "CAS", transform=ax.transAxes, ha="left", va="top", fontsize=11, color="#1f77b4")
    ax.text(0.01, 0.02, "IHD", transform=ax.transAxes, ha="left", va="bottom", fontsize=11, color="#d62728")

    add_peak_labels(ax, cas_peaks, study_label="CAS-", sign=1, y_limit=y_limit)
    add_peak_labels(ax, ihd_peaks, study_label="IHD-", sign=-1, y_limit=y_limit)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=300)
    plt.close(fig)


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate GRCh38 Miami plots and an annotated Miami plot with nearest gene labels.")
    parser.add_argument("--cas", type=Path, default=DEFAULT_CAS_PATH, help="Path to the GRCh38 CAS GWAS TSV.gz file.")
    parser.add_argument("--ihd", type=Path, default=DEFAULT_IHD_PATH, help="Path to the IHD GWAS TSV.gz file.")
    parser.add_argument("--gtf", type=Path, default=DEFAULT_GTF_PATH, help="Path to the GENCODE gene annotation GTF.gz file.")
    parser.add_argument("--output-all", type=Path, default=DEFAULT_OUTPUT_ALL, help="Path for the genome-wide Miami plot.")
    parser.add_argument("--output-chr19", type=Path, default=DEFAULT_OUTPUT_CHR19, help="Path for the chromosome 19 Miami plot.")
    parser.add_argument("--output-annotated", type=Path, default=DEFAULT_OUTPUT_ANNOTATED, help="Path for the annotated genome-wide Miami plot.")
    return parser


def main() -> None:
    args = build_argument_parser().parse_args()
    args.output_all.parent.mkdir(parents=True, exist_ok=True)
    args.output_chr19.parent.mkdir(parents=True, exist_ok=True)
    args.output_annotated.parent.mkdir(parents=True, exist_ok=True)

    cas = load_gwas_table(args.cas)
    ihd = load_gwas_table(args.ihd)
    genes = load_protein_coding_genes(args.gtf)

    draw_miami_plot(cas, ihd, args.output_all, "Miami plot of CAS (GRCh38) and IHD")
    draw_miami_plot(cas, ihd, args.output_chr19, "Miami plot of CAS (GRCh38) and IHD (chromosome 19)", chromosomes=["19"])
    draw_annotated_miami_plot(cas, ihd, genes, args.output_annotated, "Annotated Miami plot of CAS (GRCh38) and IHD with nearest protein-coding genes")


if __name__ == "__main__":
    main()