# Specification: GWAS coordinate harmonization and Miami plots

## Goal

Produce a GRCh38-harmonized comparison of two GWAS summary-statistics files and generate Miami plots for the whole genome and chromosome 19.

## Inputs

All paths are relative to the repository root.

- `data/gwas/CAS.tsv.gz`
  - Trait: coronary atherosclerosis
  - Assembly: **GRCh37**
  - Relevant columns: `chromosome`, `base_pair_location`, `p_value`
- `data/gwas/IHD.tsv.gz`
  - Trait: chronic ischaemic heart disease
  - Assembly: **GRCh38**
  - Relevant columns: `chromosome`, `base_pair_location`, `p_value`
- `data/liftover/hg19ToHg38.over.chain.gz`
  - UCSC chain file used to convert CAS coordinates from GRCh37/hg19 to GRCh38/hg38

## Required coordinate conversion

Convert the CAS coordinates from **GRCh37** to **GRCh38** using **UCSC liftOver** and the provided chain file.

The converted CAS output must:

- retain the original GWAS columns
- update only `chromosome` and `base_pair_location` to the mapped GRCh38 coordinates
- exclude unmapped records from the converted TSV output
- write unmapped records to a BED file

## Coordinate conventions

- The GWAS `base_pair_location` field is interpreted as a **1-based genomic position**.
- UCSC liftOver operates on **BED** intervals, which use:
  - **0-based start**
  - **1-based end**
- For a single-base GWAS position, convert as:
  - `start = base_pair_location - 1`
  - `end = base_pair_location`
- After liftOver, write the mapped GRCh38 coordinate back as a **1-based** `base_pair_location`.

## Required conversion outputs

Save the final coordinate-converted files under `task3/`:

- `task3/CAS_GRCh38.tsv.gz`
- `task3/CAS_unmapped.bed`

Also report the number of:

- total CAS records
- mapped records
- unmapped records

## Plotting requirements

Generate two Miami plots using:

- `task3/CAS_GRCh38.tsv.gz`
- `data/gwas/IHD.tsv.gz`

Use these columns from each file:

- `chromosome`
- `base_pair_location`
- `p_value`

Plot behavior:

- CAS on the **top** half
- IHD on the **bottom** half
- custom plotting code in **Python with Matplotlib**
- one figure for the **whole genome**
- one figure for **chromosome 19 only**

Save the figures to:

- `task3/miami_grch38.png`
- `task3/miami_grch38_chr19.png`

## Annotated Miami plot extension

Extend the GRCh38 Miami plot analysis with gene labels using these additional inputs:

- `task3/CAS_GRCh38.tsv.gz`
- `data/gwas/IHD.tsv.gz`
- `data/annotation/gencode.v50.primary_assembly.genes.gtf.gz`

Annotation requirements:

- Parse the GENCODE GTF on **GRCh38**.
- Use only rows with `feature == gene`.
- Use only genes with `gene_type == protein_coding`.
- Interpret GTF chromosome names with a `chr` prefix and normalize them to match the GWAS chromosome notation.
- Interpret GTF `start` and `end` as **1-based inclusive** coordinates.

Peak selection requirements:

- For each study separately, select up to **six** variants with the smallest `p_value` values.
- When considering multiple candidate variants from the same chromosome, selected variants on that chromosome must be at least **1 Mb apart** from each other, measured by absolute difference in base-pair position.
- If fewer than six variants satisfy the spacing rule, label fewer than six peaks for that study.

Gene labeling requirements:

- Label each selected variant with the **nearest protein-coding gene on the same chromosome**.
- If a variant overlaps a protein-coding gene interval, the gene distance is zero and that overlapping gene is the nearest gene.
- The label text must clearly indicate which plotted peak it refers to.
- Labels should be positioned to remain readable, with a visible connection from each label to its peak.

Annotated plot output:

- Save an annotated genome-wide figure to `task4/miami_grch38_annotated.png`.

### Assumptions and decisions needing confirmation

- If multiple protein-coding genes are tied for the same minimum distance to a peak, the implementation must choose one deterministically. A practical default is to choose the tied gene with the smallest genomic start coordinate, then the lexicographically smallest `gene_name` if still tied.
- The prompt asks for one eventual annotated figure only. A practical interpretation is to annotate the genome-wide Miami plot, not to create an additional chromosome 19 annotated figure unless explicitly requested.
- “Show which peak each refers to” can be satisfied with leader lines from label text to the peak and study-specific placement above the CAS half and below the IHD half.

## Code organization requirements

Save reusable analysis code under `code/`.

Expected code responsibilities:

- short Python script(s) for preparing liftOver input and post-processing liftOver output
- a simple shell script to run the coordinate-conversion steps
- a Python plotting script for the Miami plots

The original input files and previously generated figures must not be overwritten.

## Expected behavior

- CAS must be converted to GRCh38 before positional comparison with IHD.
- IHD must remain unchanged.
- The plotting workflow must use the converted CAS file from `task3/`.
- The genome-wide plot should include all chromosomes present in the harmonized inputs.
- The chromosome 19 plot should restrict both datasets to chromosome 19 only.

## Important limitations

- liftOver is a **coordinate conversion**, not a full variant harmonization procedure
- some CAS records may fail to map between assemblies and will be lost from the converted TSV
- the unmapped BED should be retained for transparency
- the GWAS files are **filtered summary statistics**, not complete unfiltered GWAS outputs
- `CAS.tsv.gz` and `IHD.tsv.gz` were filtered with different p-value thresholds, so point density is not directly comparable as if both were full GWAS datasets
- exact variant matching between CAS and IHD is **not required** for the Miami plots; the plots are positional summaries, not SNP-by-SNP concordance analyses

## Acceptance criteria

An independent implementation is acceptable if it:

1. converts CAS from GRCh37 to GRCh38 using UCSC liftOver and the provided chain file
2. writes `task3/CAS_GRCh38.tsv.gz` and `task3/CAS_unmapped.bed`
3. reports mapped and unmapped counts
4. generates `task3/miami_grch38.png` and `task3/miami_grch38_chr19.png`
5. keeps reusable code under `code/`
6. preserves original inputs and original figures