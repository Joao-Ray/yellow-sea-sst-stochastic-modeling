"""Package reviewed sources and aggregate evidence; never include provider raw data."""
from pathlib import Path
import hashlib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[2]
AUDIT = Path(__file__).resolve().parent
PREFIX = str(AUDIT.relative_to(ROOT)) + '/'
TREE = json.loads((AUDIT / 'remote_tree_4a1fcf.json').read_text())

def metadata(p):
    b = p.read_bytes()
    return {'path': str(p.relative_to(ROOT)), 'bytes': len(b),
            'sha256': hashlib.sha256(b).hexdigest(),
            'git_blob_sha1': hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest()}

explicit = set()
for line in (AUDIT / 'provenance/package_exclusions.txt').read_text().splitlines():
    if line and not line.startswith('#'):
        explicit.add(line)
explicit |= {PREFIX + 'numerics/' + name for name in [
    'paired_predictions.csv.gz', 'extreme_dates.csv', 'spatial_extreme_dates.csv']}
bulk_zip_only = {PREFIX + name for name in [
    'numerics/tree_array_hashes.json', 'numerics/spatial_daily_losses.csv.gz',
    'numerics/spatial_trace.json', 'preservation_check.json']}
self_outputs = {'public_manifest.json', 'local_evidence_manifest.json', 'github_upload_manifest.json',
                'github_sync.json', 'package_verification.json'}

def exclusion(p):
    rel = str(p.relative_to(ROOT))
    if rel in bulk_zip_only:
        return 'Bulky non-observation review evidence included in the ZIP; not duplicated on GitHub.'
    if rel in explicit:
        return 'Local source records or full prediction values; public column projection where appropriate.'
    if p.suffix in {'.npz', '.npy', '.joblib'}:
        return 'Local numerical/training arrays or fitted objects; regenerate from separately obtained inputs.'
    if p.is_relative_to(AUDIT / 'pdf/review'):
        return 'Local duplicate PDF page/contact-sheet render; final PDF and review record supplied separately.'
    if p.is_relative_to(AUDIT / 'before'):
        return 'Historical draft copies; starting GitHub commit identifies original version.'
    if '__pycache__' in p.parts or p.name.endswith('.pyc'):
        return 'Runtime cache.'
    if p.name in self_outputs or p.name == 'revise_manuscript.py':
        return 'Self-generated manifest or one-off editorial migration; current templates and assembly supplied.'
    if p.suffix == '.pdf':
        return 'Included in the local source-review ZIP, not duplicated on the GitHub branch.'
    return None

existing = {r['path']: r for r in TREE['tree'] if r['type'] == 'blob'}
selected = set()
for rel in existing:
    if rel.startswith('data/') and rel != 'data/README.md':
        raise RuntimeError('Existing remote tree unexpectedly contains data files: ' + rel)
    p = ROOT / rel
    if not p.is_file():
        raise FileNotFoundError(p)
    selected.add(p)
excluded = []
local = []
for p in sorted(AUDIT.rglob('*')):
    if not p.is_file():
        continue
    why = exclusion(p)
    if p.name not in self_outputs and not p.is_relative_to(AUDIT/'pdf/review') and '__pycache__' not in p.parts:
        local.append(metadata(p))
    if why:
        excluded.append({'path': str(p.relative_to(ROOT)), 'reason': why})
    else:
        selected.add(p)

# A bounded credential signature check, not a claim of comprehensive secret detection.
patterns = [rb'gh[pousr]_[A-Za-z0-9]{30,}', rb'github_pat_[A-Za-z0-9_]{30,}',
            rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----', rb'AKIA[0-9A-Z]{16}']
for p in selected:
    data = p.read_bytes()
    if any(re.search(pattern, data) for pattern in patterns):
        raise RuntimeError('Potential credential signature in selected file: ' + str(p))

local_manifest = AUDIT / 'local_evidence_manifest.json'
local_manifest.write_text(json.dumps({'scope': 'Local audit evidence excluding recursive manifests and PDF page renders',
    'files': local}, indent=2) + '\n')
selected.add(local_manifest)
public = [metadata(p) for p in sorted(selected)]
manifest = AUDIT / 'public_manifest.json'
manifest.write_text(json.dumps({'audit_date': '2026-11-06', 'base_commit': '4a1fcf02e14f8c56d19136080b68ed38819c630a',
    'scope': 'Source, manuscript figures and aggregate review evidence; no complete empirical dataset',
    'files': public, 'local_files_excluded_from_github': excluded,
    'manifest_self_hash': 'Excluded to avoid a recursive hash; outer ZIP/Git object identifies it.'}, indent=2) + '\n')
selected.add(manifest)
upload = [metadata(p) for p in sorted(selected)
          if str(p.relative_to(ROOT)) not in existing
          or metadata(p)['git_blob_sha1'] != existing[str(p.relative_to(ROOT))]['sha']]
(AUDIT / 'github_upload_manifest.json').write_text(json.dumps(upload, indent=2) + '\n')

zpath = ROOT.parent / 'yellow-sea-audit-2026-11-06-source-review.zip'
zip_files = selected | {ROOT / p for p in bulk_zip_only} | {AUDIT/'pdf/manuscript_en.pdf', AUDIT/'pdf/supplement_en.pdf'}
with zipfile.ZipFile(zpath, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for p in sorted(zip_files):
        z.write(p, str(p.relative_to(ROOT)))
    z.writestr('PACKAGE_NOTE.txt', 'Source and aggregate review package, not full empirical data. '
               'Start with docs/audit_2026-11-06/DELIVERY_README_zh.md. '
               'The two PDFs and four bulky hash/daily-loss evidence files are additional ZIP deliverables; their SHA256 values are in the local/PDF manifests.\n')
with zipfile.ZipFile(zpath) as z:
    assert z.testzip() is None
    for p in zip_files:
        assert hashlib.sha256(z.read(str(p.relative_to(ROOT)))).hexdigest() == metadata(p)['sha256']
record = {'zip': str(zpath), 'zip_bytes': zpath.stat().st_size,
          'zip_sha256': hashlib.sha256(zpath.read_bytes()).hexdigest(), 'zip_files': len(zip_files) + 1,
          'all_members_crc_and_source_sha256_verified': True, 'github_files_to_update': len(upload),
          'github_bytes_to_upload': sum(x['bytes'] for x in upload),
          'no_selected_provider_raw_data': True, 'credential_signature_check': 'passed; bounded patterns listed in script'}
(AUDIT / 'package_verification.json').write_text(json.dumps(record, indent=2) + '\n')
zpath.with_suffix('.zip.sha256').write_text(record['zip_sha256'] + '  ' + zpath.name + '\n')
print(json.dumps(record, indent=2))
