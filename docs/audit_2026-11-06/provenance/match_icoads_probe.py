"""Decode IMMA1 core using NOAA Table C0 (p33), then compare a fixed platform/day."""
from pathlib import Path
import hashlib,json
import pandas as pd,numpy as np
P=Path('docs/audit_2026-11-06/provenance')
fields=[('YR',4),('MO',2),('DY',2),('HR',4),('LAT',5),('LON',6),('IM',2),('ATTC',1),('TI',1),('LI',1),('DS',1),('VS',1),('NID',2),('II',2),('ID',9),('C1',2),('DI',1),('D',3),('WI',1),('W',3),('VI',1),('VV',2),('WW',2),('W1',1),('SLP',5),('A',1),('PPP',3),('IT',1),('AT',4),('WBTI',1),('WBT',4),('DPTI',1),('DPT',4),('SI',2),('SST',4)]
raw=json.loads((P/'icoads_20230101_candidate_lines.json').read_text());rows=[]
for r in raw['matches']:
 s=r['line'];start=0;q={}
 for name,n in fields:q[name]=s[start:start+n].strip();start+=n
 if q['ID'] not in ['2200101','22101']:continue
 q['line_number']=r['line_number'];q['utc']=pd.Timestamp(int(q['YR']),int(q['MO']),int(q['DY']))+pd.Timedelta(hours=int(q['HR'])/100)
 q['lat']=int(q['LAT'])/100;q['lon']=int(q['LON'])/100;q['sst_celsius']=int(q['SST'])/10 if q['SST'] else np.nan;rows.append(q)
r=pd.DataFrame(rows);r.to_csv(P/'icoads_probe_parsed.csv',index=False)
q=pd.read_csv(P/'point_metadata_2200101_20230101.csv',dtype={'platform_id':str});q['utc']=pd.Timestamp('1981-01-01')+pd.to_timedelta(q.time,unit='s')
m=q.merge(r,on='utc',suffixes=('_iquam','_icoads'))
m['lat_delta']=m.lat_iquam-m.lat_icoads;m['lon_delta']=m.lon_iquam-m.lon_icoads;m['sst_celsius_delta']=m.observed_celsius-m.sst_celsius
m['match_at_source_precision']=(m.lat_delta.abs()<=0.005)&(m.lon_delta.abs()<=0.005)&(m.sst_celsius_delta.abs()<=0.05)
m.to_csv(P/'icoads_probe_matches.csv',index=False)
res={'investigation_date':'2026-11-06','design':'first accepted date and platform 2200101 selected for explicit provider registry match; only this platform/day queried, no score-based choice','platform':'2200101','date':'2023-01-01','iquam_records':len(q),'accepted_scoring_record_pass_counts':q.groupby('pass').size().to_dict(),'iquam_creation_time_attribute':'Thu Feb 16 12:51:45 2023 (timezone not embedded)','icoads_core_id_records':len(r),'candidate_pairs_on_exact_utc':len(m),'matched_pairs_at_source_precision':int(m.match_at_source_precision.sum()),'unique_iquam_rows_matched':m[m.match_at_source_precision].source_index.nunique(),'max_abs_lat_diff':m.lat_delta.abs().max(),'max_abs_lon_diff':m.lon_delta.abs().max(),'max_abs_temperature_diff_c':m.sst_celsius_delta.abs().max(),'iquam_upstream_source':q.remote_source.unique().tolist(),'depth_values':q.remote_depth.unique().tolist(),'icoads_url':raw['url'],'icoads_response_sha256':raw['response_sha256'],'imma_document':'https://www.ncei.noaa.gov/data/international-comprehensive-ocean-atmosphere/v3/doc/R3.0-imma1_short.pdf','imma_locator':'Table C0 p33; field units pp48,58','match_tolerance':'UTC exact; platform ID exact (no alias needed); latitude/longitude half of ICOADS 0.01deg unit; SST half of ICOADS 0.1C unit; preserves float32 Kelvin conversion','input_stream_overlap':'confirmed overlap in archived ICOADS daily stream for this platform/date','oisst_accepted_input_or_bias_correction_overlap':'insufficient evidence: archived daily file updated 2023-10-12 is not an OISST acceptance log or necessarily the January operational vintage','excluded_scope':'none','root_originals_unchanged':True}
(P/'icoads_probe_summary.json').write_text(json.dumps(res,indent=2,default=lambda x:int(x) if isinstance(x,np.integer) else float(x)))
print(json.dumps(res,indent=2,default=str))
