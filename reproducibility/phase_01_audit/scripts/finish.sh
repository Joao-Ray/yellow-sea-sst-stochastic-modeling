#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
python scripts/sources.py
python scripts/check_manifest.py >logs/manifest.txt
python scripts/external.py 2023 >logs/satellite.txt
python scripts/rank.py
python scripts/expanded.py external >logs/expanded_external.txt
python scripts/inference.py >logs/inference.txt
python scripts/claims.py >logs/claims.txt
