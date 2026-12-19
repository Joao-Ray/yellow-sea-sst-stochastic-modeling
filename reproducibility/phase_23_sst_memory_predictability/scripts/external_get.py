import pandas as pd,subprocess,sys,hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
folder=Path(sys.argv[1])/'external';folder.mkdir(exist_ok=True)
df=pd.read_csv('../phase_01_audit/DATA_MANIFEST.csv',low_memory=False)
df=df[(df['product'].eq('AMSR2')&df.url.str.contains(r'202[345]-\d\d-15_')) | (df['product'].eq('iQuam')&df.date.astype(str).str.match('2024(01|04|07|10)$'))]
if len(sys.argv)>2:df=df[df['product']==sys.argv[2]]
def fetch(u):
 f=folder/u.split('/')[-1]
 if not f.exists():
  if subprocess.call(['curl','-fsSL','--max-time','150','--retry','1',u,'-o',str(f)+'.part']):return 'failed'
  Path(str(f)+'.part').rename(f)
 return hashlib.sha256(f.read_bytes()).hexdigest()
with ThreadPoolExecutor(3) as pool:df['new_hash']=list(pool.map(fetch,df.url))
df.to_csv((sys.argv[2] if len(sys.argv)>2 and sys.argv[2]!='iQuam' else 'EXTERNAL')+'_MANIFEST.csv',index=False)
