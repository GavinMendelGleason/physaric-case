#!/usr/bin/env bash
set -euo pipefail

DEST="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/data/enron}"
URL="https://www.cs.cmu.edu/~./enron/enron_mail_20150507.tar.gz"
TAR="$DEST/enron_mail_20150507.tar.gz"

mkdir -p "$DEST"
if [[ ! -f "$TAR" ]]; then
  echo "Downloading Enron corpus from $URL"
  curl -L --fail --retry 3 -o "$TAR" "$URL"
fi
if [[ ! -d "$DEST/maildir" ]]; then
  echo "Extracting Enron corpus"
  tar -xzf "$TAR" -C "$DEST"
fi
echo "Maildir: $DEST/maildir"
