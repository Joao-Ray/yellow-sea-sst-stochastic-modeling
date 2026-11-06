import json,h5py
from src.data.download_amsr2 import HTTPRangeFile,readable_attributes
from src.data.download_oisst import build_session
from pathlib import Path
r=json.loads(Path("data/raw/insitu/iquam-202301.json").read_text())
with build_session(retries=1) as s, HTTPRangeFile(r["source_url"],s,block_size=1048576) as stream:
 with h5py.File(stream,"r") as f:
  q={"source_url":r["source_url"],"etag":stream.identity,"attributes":readable_attributes(f.attrs),"variables":{k:{"shape":list(f[k].shape),"dtype":str(f[k].dtype),"attributes":readable_attributes(f[k].attrs)} for k in f}}
 Path("docs/audit_2026-11-06/provenance/probe_202301_metadata.json").write_text(json.dumps(q,indent=2))
 print(json.dumps(q,indent=2))
