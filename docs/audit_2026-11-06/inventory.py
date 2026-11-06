"""Capture input evidence before manuscript edits; no model outputs are modified."""
from pathlib import Path
import csv, hashlib, json, subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/audit_2026-11-06'
if (OUT / 'initial_inventory.csv').exists():
    raise SystemExit('Initial evidence snapshot already exists; do not overwrite it.')
remote = json.loads((OUT / 'remote_tree_4a1fcf.json').read_text())
rows = []
for area in ['src', 'configs', 'tests', 'paper', 'data/raw', 'data/processed']:
    for p in sorted((ROOT / area).rglob('*')):
        if not p.is_file() or any(x in p.parts for x in ['__pycache__', '.matplotlib']):
            continue
        b = p.read_bytes()
        rows.append({'path':str(p.relative_to(ROOT)), 'bytes':len(b),
                     'sha256':hashlib.sha256(b).hexdigest(),
                     'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()})
with (OUT/'initial_inventory.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader();w.writerows(rows)
lookup={r['path']:r for r in rows}
comparison=[]
for r in remote['tree']:
    if r['type']!='blob': continue
    p=ROOT/r['path']; local=lookup.get(r['path'])
    digest=local['git_blob_sha1'] if local else None
    if not local and p.is_file():
        b=p.read_bytes();digest=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
    comparison.append({'path':r['path'],'remote_blob':r['sha'],'local_blob':digest,
                       'equal':digest==r['sha']})
(OUT/'version_comparison.json').write_text(json.dumps({
    'audit_date':'2026-11-06','local_HEAD':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
    'remote_branch':'codex/phase2-reproducible-experiment',
    'remote_commit':'4a1fcf02e14f8c56d19136080b68ed38819c630a',
    'remote_tree_truncated':remote['truncated'],
    'all_remote_blobs_match_local_before_audit':all(r['equal'] for r in comparison),
    'comparison':comparison},indent=2)+'\n')
before=OUT/'before';before.mkdir(exist_ok=True)
for name in ['manuscript_en.md','supplement_en.md','manuscript_en.template.md','supplement_en.template.md']:
    (before/name).write_bytes((ROOT/'paper/submission'/name).read_bytes())
print(json.dumps({'inventoried_files':len(rows),'remote_files':len(comparison),'remote_mismatches':[r['path'] for r in comparison if not r['equal']]}))
