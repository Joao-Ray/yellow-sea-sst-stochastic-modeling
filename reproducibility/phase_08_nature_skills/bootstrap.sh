#!/usr/bin/env bash
# Restore the pinned complete skill trees and isolated research Python runtime.
set -euo pipefail
phase_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$phase_dir/../.." && pwd)"
runtime="$repo/.nature-runtime"
mkdir -p "$runtime"

python "$phase_dir/scripts/install_skills.py" "$@"
export UV_CACHE_DIR="${UV_CACHE_DIR:-$runtime/uv-cache}"
if [[ ! -x "$runtime/venv/bin/python" ]]; then
    uv venv --python 3.12 "$runtime/venv"
fi
uv pip sync --python "$runtime/venv/bin/python" "$phase_dir/requirements.lock"
uv pip check --python "$runtime/venv/bin/python"
NATURE_FIGURE_CONFIG="$runtime/nature-figure.json" "$runtime/venv/bin/python" \
    "$repo/.agents/skills/nature-figure/scripts/nature_figure_backend.py" set python
