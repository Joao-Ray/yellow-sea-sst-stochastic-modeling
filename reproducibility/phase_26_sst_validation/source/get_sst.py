"""Recover annual subsets in a dedicated directory. Compare extracted cell hashes."""
from concurrent.futures import ThreadPoolExecutor
import csv, subprocess, sys, tempfile, shutil
from pathlib import Path
D=Path(__file__).resolve().parent
dest=Path(sys.argv[1]).resolve()
dest.mkdir(exist_ok=True,parents=True)
def fetch(row):
    year,url=row[:2]
    f=dest/(year+'.nc')
    if not f.exists():
        part=f.with_suffix('.part')
        subprocess.run(['curl','-fsSL','--retry','3','--max-time','150',url,'-o',str(part)],check=True)
        part.replace(f)
with ThreadPoolExecutor(4) as pool:
    list(pool.map(fetch,list(csv.reader((D/'DATA_MANIFEST.csv').open()))[2:]))
def hashes(p):
    return {r['year']:r['cell_float32_sha256'] for r in csv.DictReader(p.open())}
with tempfile.TemporaryDirectory(dir=D) as tmp:
    t=Path(tmp)
    (t/'results').mkdir()
    for f in ['extract.py','results/link_grid.csv']:
        shutil.copyfile(D/f,t/f)
    subprocess.run([sys.executable,str(t/'extract.py'),str(dest)],check=True)
    if hashes(t/'download.csv')!=hashes(D/'download.csv'):
        raise ValueError('Extracted data changed. Check NOAA versions before replacing the archive.')
    (t/'daily.npz').replace(D/'daily.npz')
    shutil.copyfile(t/'download.csv',dest/'download_observed.csv')
