"""Six bounded, read-only checks. Launch one distinct process per review topic."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import pymupdf
from PIL import Image
mode=sys.argv[1]
if mode=='identification':
    M=np.array([[1.,1.]])
    assert np.allclose(M@np.array([1.,-1.]),0)
    J=np.vstack([M,[0.,1.]])
    assert np.allclose(np.array([1,-1])@J,[1,0])
    print('Confounded design rank',np.linalg.matrix_rank(M),'with reference',np.linalg.matrix_rank(J))
elif mode=='risk':
    for name in ['catalogue','risk']:
        z=pd.read_csv(f'results/{name}.csv')
        assert (z.n>=5000).all() and np.allclose(z.correct+z.wrong+z.abstain,1)
        assert ((z.error_lo<=z.wrong)&(z.error_hi>=z.wrong)).all()
        print(name,len(z),'cells, largest wrong fraction',z.wrong.max())
elif mode=='fairness':
    z=pd.read_csv('results/catalogue.csv')
    assert (z.worst<=32).all()
    z=pd.read_csv('results/risk.csv')
    a,b=[z[z.method==m] for m in ('paired_fixed','paired_adaptive')]
    assert np.allclose(a[['correct','wrong','cost']],b[['correct','wrong','cost']])
    print('Matched price ceiling 32. Single-direction paired results coincide.')
elif mode=='physics':
    a=pd.read_csv('results/ocean.csv')
    assert len(a)==8 and (a.abstain==1).all()
    for f in Path('source_data').glob('*_0?.npz'):
        z=np.load(f)
        assert len(z['T'])==len(z['q'])==len(z['path'])
        print(f.name,[(k,int(np.isfinite(z[k]).any(axis=(1,2)).sum())) for k in ['T','U','V','sub','S']])
elif mode=='independence':
    z=pd.read_csv('../phase_08_sequential_observation/results/argo_profile_audit.csv')
    print('Argo records',len(z),'status',z.use_in_products.value_counts().to_dict())
    assert hashlib.sha256(Path('protocol.json').read_bytes()).hexdigest()==Path('logs/lock.txt').read_text().split()[0]
elif mode=='presentation':
    for f in ['MANUSCRIPT','MATHEMATICAL_SUPPLEMENT']:
        doc=pymupdf.open(f+'.pdf')
        assert all(p.get_text().strip() for p in doc)
        print(f,len(doc),'pages')
    for i in range(1,8):
        assert json.load(open(f'logs/align{i}.json'))['verdict']=='PASS'
        im=Image.open(f'figures/F{i}.png')
        assert abs(im.info['dpi'][0]-600)<1
        assert '<text' in Path(f'figures/F{i}.svg').read_text()
        print(i,im.size)
else: raise ValueError(mode)
