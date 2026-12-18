"""Read every tracked inherited artifact. Structural audit only."""
from pathlib import Path
import ast,hashlib,csv,io,subprocess,fitz,numpy as np
with open('inputs.csv','w') as out:
 w=csv.writer(out,lineterminator='\n')
 w.writerow(['path','bytes','sha256','contents'])
 for name in sorted(subprocess.check_output(['git','ls-files','--','../phase_11_optimal_sequential_theory','../phase_13_physics_sequential_validation'],text=True).splitlines()):
    f=Path(name)
    raw=f.read_bytes()
    ext=f.suffix
    desc='binary'
    if ext=='.pdf':
        with fitz.open(f) as d:desc=str(len(d))+' pages, '+str(sum(len(p.get_text()) for p in d))+' characters'
    if ext=='.npz':
        with np.load(f,allow_pickle=False) as data:
            desc=' '.join(k+str(data[k].shape) for k in data.files)
    if ext=='.csv':
        rows=list(csv.reader(io.StringIO(raw.decode())))
        desc=f'{len(rows)-1} rows, '+','.join(rows[0])
    if ext in ('.md','.tex','.py','.txt','.sh','.svg',''):
        lines=raw.decode().splitlines()
        desc=f'{len(lines)} lines'
        if ext=='.py':desc+=' '+','.join(n.name for n in ast.walk(ast.parse(raw)) if isinstance(n,ast.FunctionDef))
        if ext in ('.md','.tex'):desc+=' '+' | '.join(l for l in lines if l.startswith(('#',r'\section')))
    w.writerow([name,len(raw),hashlib.sha256(raw).hexdigest(),desc])
