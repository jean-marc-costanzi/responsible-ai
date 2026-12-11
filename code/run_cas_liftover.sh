#!/usr/bin/env bash
set -euo pipefail

ROOT="/workspaces/responsible-ai/OBiWoW-2026-responsible-ai"
CODE_DIR="$ROOT/code"
TASK_DIR="$ROOT/task3"
DATA_DIR="$ROOT/data"

INPUT_CAS="$DATA_DIR/gwas/CAS.tsv.gz"
CHAIN="$DATA_DIR/liftover/hg19ToHg38.over.chain.gz"
LIFTOVER_BIN="$CODE_DIR/bin/liftOver"

PREP_TABLE="$TASK_DIR/CAS_prepared.tsv"
BED_IN="$TASK_DIR/CAS_input_hg19.bed"
BED_MAPPED="$TASK_DIR/CAS_mapped_hg38.bed"
BED_UNMAPPED="$TASK_DIR/CAS_unmapped.bed"
OUTPUT_TSV="$TASK_DIR/CAS_GRCh38.tsv.gz"
SUMMARY_JSON="$TASK_DIR/CAS_GRCh38_summary.json"

mkdir -p "$TASK_DIR"

python "$CODE_DIR/prepare_cas_for_liftover.py" \
  --input "$INPUT_CAS" \
  --bed-output "$BED_IN" \
  --table-output "$PREP_TABLE"

"$LIFTOVER_BIN" "$BED_IN" "$CHAIN" "$BED_MAPPED" "$BED_UNMAPPED"

python "$CODE_DIR/merge_lifted_cas.py" \
  --original-table "$PREP_TABLE" \
  --lifted-bed "$BED_MAPPED" \
  --unmapped-bed "$BED_UNMAPPED" \
  --output "$OUTPUT_TSV" \
  --summary "$SUMMARY_JSON"