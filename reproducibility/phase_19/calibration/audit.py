"""Read public upstream copies. Do not redistribute third-party records."""
import csv, datetime as dt, hashlib, pathlib, urllib.request, time, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np

here=pathlib.Path(__file__).resolve().parent
data=here/'sources.csv'
base='https://raw.githubusercontent.com/'
urls=[base+'castelao/seabird/0e847017aed80bf8928cae447dd7f323b711e3fd/sampledata/CTD/'+f+'.cnv'
      for f in ['PIRA001','dPIRX003','dPIRX010']]
urls += [base+'oceanobservatories/asset-management/dc3de8c3ff1188de280ebbc523bb5ddef0036eab/calibration/CTDBPC/CGINS-CTDBPC-06841__'+d+'.csv'
         for d in '20110518 20151215 20161214 20171230 20190618 20210603 20240607'.split()]

def fetch(url):
    name=url.split('/')[-1]
    if 'CTD_CACHE' in os.environ:
        body=(pathlib.Path(os.environ['CTD_CACHE'])/name).read_bytes()
    else:
        for k in range(3):
            try:
                with urllib.request.urlopen(url,timeout=20) as f:
                    body=f.read()
                break
            except OSError:
                if k==2: raise
                time.sleep(k+1)
    return [url,hashlib.sha256(body).hexdigest(),len(body),dt.datetime.now(dt.timezone.utc).isoformat()],body.decode('latin1')

def save(name,fields,rows):
    with open(here/name,'w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)

with ThreadPoolExecutor(6) as ex:
    metas,bodies=zip(*ex.map(fetch,urls))
if data.exists():
    assert [(r['url'],r['sha256']) for r in csv.DictReader(data.open())]==[tuple(r[:2]) for r in metas]
else:
    assert 'CTD_CACHE' not in os.environ
    save(data,'url sha256 bytes runtime_utc',metas)
results=[]
for j,body in enumerate(bodies[:3]):
    header,body=body.split('*END*')
    raw=np.loadtxt(body.splitlines())
    assert raw.shape==[(282,11),(349,11),(1014,11)][j]
    i=2 if j else 4
    a,b=raw[:,i:i+2].T
    diff=(a-b)*1000
    valid=(raw[:,-1]==0)&(a>=-2)&(a<=40)&(b>=-2)&(b<=40)&(a!=-9.99e-29)&(b!=-9.99e-29)
    axis=raw[:,1 if j else 0]
    assert np.all(np.diff(axis)==1)
    print(urls[j].split('/')[-1],axis[[0,-1]],raw[:,9 if not j else 1].min(),raw[:,9 if not j else 1].max(),np.sum(raw[:,-1]!=0))
    for label,mask in [('all',np.ones(len(a),bool)),('range_flag',valid),('agreement_50mK',valid&(abs(diff)<=50.0000001))]:
        d=diff[mask]
        pairs=mask[:-1]&mask[1:]
        corr=np.corrcoef(diff[:-1][pairs],diff[1:][pairs])[0,1]
        results.append([urls[j].split('/')[-1],label,len(d),pairs.sum(),*['%.8f'%x for x in (d.mean(),np.median(d),d.std(),d.min(),d.max(),corr)]])
    if j==0:
        save('scan_contrast.csv','scan elapsed_s difference_mK',[(int(n),'%.6f'%((n-axis[0])/24),'%.1f'%d) for n,d in zip(axis,diff)])
save('summary.csv','file screen n adjacent_pairs mean_mK median_mK sd_population_mK min_mK max_mK adjacent_r',results)
coeff=[]
for url,body in zip(urls[3:],bodies[3:]):
    rows=list(csv.DictReader(body.splitlines()))
    serial=sorted(set(r['serial'] for r in rows))
    m={r['name']:float(r['value']) for r in rows if r['name'].startswith('CC_a')}
    coeff.append([url[-12:-4],','.join(serial),*[m['CC_a'+str(i)] for i in range(4)]])
save('coefficients.csv','file_date serial a0 a1 a2 a3',coeff)
x=np.loadtxt(here/'scan_contrast.csv',delimiter=',',skiprows=1)[:,2]
save('sensitivity.csv','selection n mean_mK sd_population_mK adjacent_r',
     [[label,len(d),*['%.8f'%v for v in (d.mean(),d.std(),np.corrcoef(d[1:],d[:-1])[0,1])]]
      for label,d in [('first_half',x[:141]),('last_half',x[141:]),('increments',np.diff(x)),('every_24th_from_first',x[::24])]])
