from bs4 import BeautifulSoup
import requests,re,concurrent.futures as cf,pandas as pd,pathlib
base='https://www.hyxbocean.cn'
def fetch(u):
 p=pathlib.Path('/tmp/hy'+u.replace('/','_'))
 if not p.exists():
  import subprocess; r=subprocess.run(['curl','-fLsS','--max-time','110',base+u],capture_output=True)
  if r.returncode: raise IOError(r.stderr.decode().strip())
  p.write_bytes(r.stdout)
 return BeautifulSoup(p.read_bytes(),'html.parser',from_encoding='utf8')
def scan(u):
 try:
  s=fetch(u)
  a={t.get('href'):t.get_text(strip=True) for t in s.select('.article-list-title a[href]') if re.search(r'海温|海表温度|海面温度|渤海|混合层|层化|持续性|热通量|温跃层|黄海冷水团',t.get_text(strip=True))}
  return [(u,k,v) for k,v in a.items()] or [(u,'','no matching link')]
 except Exception as e:return [(u,'',str(e))]
issues=sorted({a['href'] for a in fetch('/archive_list.htm').select('a[href]') if re.fullmatch('/cn/article/202[2-6]/[0-9]+',a['href'])})
with cf.ThreadPoolExecutor(5) as pool:
 pd.DataFrame([r for part in pool.map(scan,issues) for r in part],columns=['issue','path','title']).to_csv('journal.csv',index=False)
