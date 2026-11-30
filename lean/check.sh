#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
nix develop -c lake build
values="$(nix develop -c lake env lean FixtureEval.lean | tail -7)"
printf '%s\n' "$values"
( cd .. && uv run python scripts/check_lean_fixture.py "$values" )
