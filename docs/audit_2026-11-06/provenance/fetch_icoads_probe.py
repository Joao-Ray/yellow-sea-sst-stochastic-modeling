"""Recover the fixed one-day public ICOADS probe; keep no global raw archive.

Run from repository root. Selected before record matching: first accepted date and
platform 2200101, for which KMA has a direct identifier mapping. This downloads
14 MB to memory and retains only the target platform's IMMA core-ID records.
A changed archive checksum is a version mismatch, not permission to silently
replace the audited data. Requires internet access; no credentials.
"""
from pathlib import Path
import gzip
import hashlib
import json
import requests

URL = 'https://www.ncei.noaa.gov/data/international-comprehensive-ocean-atmosphere/v3/archive/nrt/daily/2023/01/icoads3.0.2_daily_total_updated_d20230101_c20231012.dat.gz'
EXPECTED_SHA256 = '3fe26028748cb0351e37dbdce870f90471bfa625073b8d3147966b365f3a5f6c'
P = Path('docs/audit_2026-11-06/provenance')
response = requests.get(URL, timeout=60)
response.raise_for_status()
compressed = response.content
checksum = hashlib.sha256(compressed).hexdigest()
if checksum != EXPECTED_SHA256:
    raise RuntimeError(f'Archive changed: expected {EXPECTED_SHA256}, received {checksum}; retain existing evidence and investigate')
raw = gzip.decompress(compressed)
lines = raw.decode('ascii').splitlines()
# IMMA1 Table C0 p33: ID is the nine-character core field at 1-based 35--43.
matches = [{'line_number': i, 'line': line} for i, line in enumerate(lines, 1)
           if line[34:43].strip() == '2200101']
result = {
    'url': URL,
    'response_sha256': checksum,
    'uncompressed_sha256': hashlib.sha256(raw).hexdigest(),
    'bytes': len(compressed),
    'line_count': len(lines),
    'selection': 'retained target-platform IMMA Core ID at chars35-43 only; original string-search candidate count saved, unrelated rows removed',
    'matches': matches,
    'string_search_candidates': sum('2200101' in x or '22101' in x for x in lines),
}
(P / 'icoads_20230101_candidate_lines.json').write_text(json.dumps(result, indent=2))
print(json.dumps({k: v for k, v in result.items() if k != 'matches'}, indent=2))
print('retained_target_id_records:', len(matches))
