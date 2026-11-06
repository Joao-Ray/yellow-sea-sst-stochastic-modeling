import json,h5py,numpy as np,pandas as pd
from pathlib import Path
from src.data.download_amsr2 import HTTPRangeFile,readable_attributes
from src.data.download_oisst import build_session
r=json.loads(Path("data/raw/insitu/iquam-202301.json").read_text())
q=pd.read_csv("data/processed/insitu/collocations.csv",dtype={"platform_id":str})
q=q[q.date.eq("2023-01-01") & q.platform_id.eq("2200101")].copy()
ix=q.source_index.to_numpy(int)
with build_session(retries=1) as s, HTTPRangeFile(r["source_url"],s,block_size=1048576) as stream:
 with h5py.File(stream,"r") as f:
  if stream.identity != r["source_etag"]: raise ValueError("ETag changed; cannot trust saved indices")
  for k in ["source","depth","platform_id","lat","lon","time","sst","quality_level","iquam_flags"]:
   vals=f[k][ix]
   if vals.dtype.kind in "OS": vals=np.array([x.decode() if isinstance(x,bytes) else str(x) for x in vals])
   q["remote_"+k]=vals
 q.to_csv("docs/audit_2026-11-06/provenance/point_metadata_2200101_20230101.csv",index=False)
 Path("docs/audit_2026-11-06/provenance/point_metadata_request.json").write_text(json.dumps({"url":r["source_url"],"etag":stream.identity,"bytes":sum(map(len,stream.blocks.values())),"range_records":stream.records},indent=2))
print(q.to_string(index=False))
