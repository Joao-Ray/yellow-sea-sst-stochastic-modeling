from pathlib import Path
import json,hashlib,pandas as pd,xarray as xr
P=Path('docs/audit_2026-11-06/provenance')
rows=[]
for root in ['data/raw/research','data/raw/validation']:
 for side in sorted(Path(root).glob('oisst-psl-region-*.json')):
  m=json.loads(side.read_text());f=side.with_suffix('.nc');actual=hashlib.sha256(f.read_bytes()).hexdigest()
  with xr.open_dataset(f,engine='netcdf4') as d:
   dates=pd.DatetimeIndex(d.time.values)
   rows.append({'path':str(f),'sha256':actual,'matches_saved_sha256':actual==m.get('sha256'),'date_start':str(dates.min()),'date_end':str(dates.max()),'n_dates':len(dates),'n_lat':d.sizes['lat'],'n_lon':d.sizes['lon'],'request_url':m['request_url'],'acquired_utc':m['acquired_utc'],'title':d.attrs.get('title'),'version_note':m.get('source_version_note'),'source':d.attrs.get('source'),'comment':d.attrs.get('comment'),'level':'L4 blended analyzed SST; product lineage classification, not a per-cell depth measurement','availability':'historical snapshots acquired after period; per-issue vintage not stored'})
pd.DataFrame(rows).to_csv(P/'oisst_file_trace.csv',index=False)
q=pd.read_csv(P/'platform_trace.csv',dtype={'platform_id':str});registry=json.loads((P/'kma_stations.txt').read_text());maps=[]
for f in registry['features']:
 p=f['properties'];ident=str(p.get('traditional_station_identifier'))
 if ident not in set(q.platform_id):continue
 maps.append({'platform_id':ident,'station_name':p.get('name'),'wigos_id':f.get('id'),'longitude_current':f['geometry']['coordinates'][0],'latitude_current':f['geometry']['coordinates'][1],'provider_registry':'Korea Meteorological Administration WIS2','registry_topic':p.get('topic'),'url':'https://wis2box.kma.go.kr/oapi/collections/stations/items/'+f['id']+'?f=json','temporal_scope':'registry retrieved 2026-11-06; historical deployment and OISST admission not established'})
pd.DataFrame(maps).to_csv(P/'kma_platform_registry.csv',index=False)
print('OISST files',len(rows),'all hashes',all(x['matches_saved_sha256'] for x in rows),'KMA platform maps',len(maps))
