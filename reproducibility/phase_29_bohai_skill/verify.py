"""Offline, non-destructive release audit. Run in the Phase 29 directory."""
from pathlib import Path
import hashlib,subprocess,sys,tempfile,shutil,json
import pandas as pd,numpy as np,fitz
from docx import Document
here=Path(__file__).resolve().parent
p=here.parent/'phase_28_bohai_validation'
def read(name):return pd.read_csv(here/name)
def same(a,b):np.testing.assert_allclose(a,b,atol=1e-8,rtol=1e-7)
def verify():
 for line in (here/'SHA256SUMS').read_text().splitlines():
  digest,f=line.split('  ',1)
  assert hashlib.sha256((here/f).read_bytes()).hexdigest()==digest,f
 subprocess.run(['sha256sum','-c','--quiet','SHA256SUMS'],cwd=p,check=True)
 subprocess.run([sys.executable,'-W','ignore','verify.py'],cwd=p,check=True)
 with tempfile.TemporaryDirectory() as tmp:
  root=Path(tmp);wd=root/'new';wd.mkdir()
  (root/p.name).symlink_to(p,target_is_directory=True)
  for f in ['layers.csv.gz','stress.csv']:shutil.copyfile(here/f,wd/f)
  for script in ['pairs','physics','checks']:
   subprocess.run([sys.executable,str(here/(script+'.py'))],cwd=wd,check=True,stdout=subprocess.DEVNULL)
  for f in ['annual','pairs','spatial','shallow','delete_one','sensitivity','satellite18']:
   pd.testing.assert_frame_equal(read(f+'.csv'),pd.read_csv(wd/(f+'.csv')),atol=1e-7,rtol=1e-7)
 st=read('station_sources.csv')
 assert len(st)==21 and st.sha256.str.len().eq(64).all() and st.shelf_records.sum()==53235
 assert not st.bohai_records.sum() and read('in_situ.csv').empty
 assert read('journal.csv').issue.nunique()==55
 assert len(read('wind_sources.csv'))==20
 old=json.loads((p/'slstr_sources.json').read_text())['sha256']
 new=json.loads((here/'audit_sources.json').read_text())['sha256']
 assert all(old[k]==v for k,v in new.items())
 v=read('raw_match.csv')
 assert not v.duplicated(['date','cell']).any() and len(v)==561
 assert v.cell.nunique()==18 and v.pixels.min()>=5
 assert v.groupby('cell').date.nunique().min()>=30
 assert v.groupby('cell').date.apply(lambda x:x.str[:7].nunique()).eq(3).all()
 same(v.difference,v.sst-v.oisst.astype("float32").astype(float))
 same(v.groupby('cell').difference.mean().loc[[507,586]].round(2),[-.31,.07])
 b=pd.read_csv(p/'baseline.csv')
 doc=Document(here/'Phase29_CN.docx')
 assert len(doc.inline_shapes)==5 and len(doc.tables)==1
 for row,k in zip(doc.tables[0].rows[1:],['H','T','I','direct'],strict=True):
  assert [c.text.replace('−','-') for c in row.cells[1:]]==[x for z in b[b.model==k].itertuples() for x in (f'{z.rmse:.4f}',f'{z.rho:.3f}')]
 with fitz.open(here/'Phase29_CN.pdf') as pdf:
  assert len(pdf)==11 and all(len(pg.get_text())>500 for pg in pdf)
  assert [pg.number+1 for pg in pdf if pg.get_image_info()]==[4,5,6,7,10]
  txt=''.join(''.join(pg.get_text().split()) for pg in pdf)
  for num in ['39.90%','40.72%','26.70%','0.2813','0.2434','0.174','0.024','0.491','0.299','0.09','3.20','41.42%']:assert num in txt,num
 for k in ['1','2','3','4','S1']:
  with fitz.open(here/('Fig'+k+'.pdf')) as fig:assert len(fig)==1 and fig[0].get_drawings()
 print('PASS Phase 29: hashes, refits, all paired losses, physical diagnostics, sensitivity, coverage, table, 11 pages, 5 figures')
if __name__=='__main__':verify()
