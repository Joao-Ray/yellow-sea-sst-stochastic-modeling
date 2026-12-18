"""Read the entire Phase 10 analysis and test the pivotal observations."""
import hashlib,ast
from pathlib import Path
import pandas as pd
p=Path('../phase_10_integrated_manuscript')
for line in (p/'SHA256SUMS').read_text().splitlines():
    h,file=line.split('  ',1)
    raw=(p/file).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==h
    if file.endswith(('.md','.tex','.py','.csv')):
        text=raw.decode()
        if file.endswith('.py'): ast.parse(text)
        print(file,len(text.splitlines()),h)
for f in sorted((p/'results').glob('*.csv')):
    print(f.name,pd.read_csv(f).shape)
a=pd.read_csv(p/'results/catalogue.csv').query('shift==1.5').set_index('method')
print(a.to_string())
print('relative saving',1-a.loc['paired_adaptive','cost']/a.loc['paired_fixed','cost'])
print(pd.read_csv(p/'results/risk.csv').query('scenario=="coherent"').to_string())
