from core import *
import re

m = pd.read_csv(A / "DATA_MANIFEST.csv", dtype=str, keep_default_na=False)
assert m.url.is_unique
for k, n in [("OISST", 200), ("AMSR2", 1339), ("iQuam", 36), ("R1", 128)]:
    assert (m["product"] == k).sum() == n
g = m[m["product"] == "AMSR2"]
assert pd.DatetimeIndex(g.date).equals(pd.date_range("2023-01-01", "2026-08-31"))
assert list(m[m["product"] == "iQuam"].date) == list(
    pd.period_range("202301", "202512", freq="M").strftime("%Y%m")
)
resp = (
    read(P / "process_transfer/results/provenance.json")["forcing_files"]
    + read(P / "independent/provenance.json")["origin_fields"]
)
resp = {v["request_url"]: v["response_sha256"] for v in resp}
mask = m["product"] == "OISST"
stats = pd.read_csv(L / "sst.csv")
m.loc[mask, "subset_hash"] = stats.sha256.to_numpy()
m.loc[mask, "historical_comparison"] = np.where(
    stats.match, "match", "subset bytes differ"
)
m["response_expected"] = m.url.map(resp).fillna("")
mask = m["product"].isin(["4302", "ICOADS"])
m.loc[mask, "response_expected"] = m.loc[mask, "historical_hash"]
m["response_match"] = np.where(
    m.response_expected == "",
    "unknown",
    np.where(m.response_expected == m.download_sha256, "yes", "no"),
)
m["status"] = m.status.replace(
    {"RETRIEVED_CHECK_CONTENT": "retrieved, see integrity report"}
)
print(m.groupby(["product", "response_match", "historical_comparison"]).size())
assert (m.http == "200").all() and m.download_sha256.str.fullmatch("[a-f0-9]{64}").all()
m.to_csv(A / "DATA_MANIFEST.csv", index=False)
print("Historical completed retrieval dates")
for k, x in [
    ("AMSR2", read(P / "confirmation/results/provenance.json")[:1096]),
    ("iQuam", read(P / "insitu/results/provenance.json")),
]:
    stamps = [r["acquired_utc"] for r in x]
    print(k, min(stamps), max(stamps))
