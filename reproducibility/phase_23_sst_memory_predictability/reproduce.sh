#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root=${1:?Specify absolute writable data cache path}
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 XDG_CACHE_HOME=$(mktemp -d)
export MPLCONFIGDIR="$XDG_CACHE_HOME/mpl"
mkdir -p "$root"
if [[ "${2:-}" == fetch ]];then
 python scripts/get.py "$root/ocean"
 python scripts/ice.py "$root/ice"
 python scripts/flux.py "$root/forcing"
 python scripts/external_get.py "$root" iQuam
 python scripts/external_get.py "$root" AMSR2
 git diff --exit-code -- '*MANIFEST.csv'
fi
for i in data memory forecast robust sensitivity external pairs horizons check;do
 python "scripts/$i.py" "$root"
done
bash qa.sh
bash paper.sh
