import concurrent.futures,subprocess,hashlib,pandas as pd,sys
from pathlib import Path
D=Path(__file__).resolve().parent
def get(t):
 f=Path(sys.argv[1])/t.url.split('/')[-1]
 if not f.exists():subprocess.run(['curl','-fsSL','--max-time','420','--retry','1',t.url,'-o',str(f)],check=True)
 print(f.name,f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest()==t.new_hash,flush=True)
df=pd.concat([pd.read_csv(D/(k+'_MANIFEST.csv')) for k in ['EXTERNAL','AMSR2']])
with concurrent.futures.ThreadPoolExecutor(8) as ex:list(ex.map(get,df[df.url.str.contains('2024-?(?:01|04|07|10)')].itertuples()))
