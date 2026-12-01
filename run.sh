#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_DIR="${ENRON_DATA_DIR:-$ROOT/data/enron}"
OUT_DIR="${ARGUS_OUT:-$ROOT/outputs}"

if [[ ! -d "$DATA_DIR/maildir" ]]; then
  echo "Enron maildir not found at $DATA_DIR; downloading."
  "$ROOT/scripts/download_enron.sh" "$DATA_DIR"
fi

mkdir -p "$OUT_DIR"
uv sync --frozen --quiet
PYTHONPATH="$ROOT/src" uv run python -m argus_case.pipeline \
  --maildir "$DATA_DIR/maildir" \
  --out "$OUT_DIR" \
  --key-file "$ROOT/data/private/pseudonym.key"

echo "Building presentation PDFs"
uv run python "$ROOT/scripts/make_presentation.py"
