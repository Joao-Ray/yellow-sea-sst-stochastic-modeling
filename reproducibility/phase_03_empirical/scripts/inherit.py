from base import *
import subprocess, re, xml.etree.ElementTree as ET, h5py


def git(*args):
    return subprocess.check_output(["git", "-C", str(R), *args], text=True)


files = []
target = "bdda5877119b35b58b14412a4992ad9f55516d0108ce6d371fe7f1a5d6281472"
for f in git("ls-tree", "-r", "--name-only", "ad82735").splitlines():
    p = R / f
    buf = subprocess.check_output(["git", "-C", str(R), "show", "ad82735:" + f])
    txt = (
        subprocess.check_output(["pdftotext", "-", "-"], input=buf)
        if p.suffix == ".pdf"
        else buf
    )
    files.append(
        dict(
            path=f,
            size=len(buf),
            sha256=hashlib.sha256(buf).hexdigest(),
            lines=txt.count(b"\n"),
            pdf_match=hashlib.sha256(buf).hexdigest() == target,
        )
    )
save(files, "inherit")
ids = git("rev-list", "--objects", "--all").splitlines()
pdfs = [r for r in ids if r.lower().endswith(".pdf")]
print(
    "history candidates",
    len(pdfs),
    "target SHA matches",
    sum(
        hashlib.sha256(
            subprocess.check_output(
                ["git", "-C", str(R), "cat-file", "blob", p.split()[0]]
            )
        ).hexdigest()
        == target
        for p in pdfs
    ),
)
print("release list", read(P / "gh"))
print(
    "local public PDF matches",
    sum(
        digest(p) == target
        for folder in [R, H, Path("/workspace/attachments")]
        for p in folder.rglob("*.pdf")
    ),
)
print(
    "NDBC active in box",
    sum(
        31 <= float(x.get("lat")) <= 42 and 117 <= float(x.get("lon")) <= 128
        for x in ET.parse(P / "buoy").getroot()
    ),
)
c = []
for key in ["oisst", "Nov", "oisst2"]:
    for dt, pre, time in re.findall(
        r'oisst-avhrr-v02r01\.(\d{8})(_preliminary)?\.nc</a></td>\s*<td align="right">([^<]+)',
        (P / key).read_text(),
    ):
        c.append(
            dict(
                day=dt,
                pre=bool(pre),
                modified=time,
                lag=(pd.Timestamp(time) - pd.Timestamp(dt)).total_seconds() / 86400,
            )
        )
save(c, "availability")
print(pd.DataFrame(c).groupby("pre").lag.describe())
with h5py.File(P / "pre.nc") as g:
    print("preliminary date_created", g.attrs.get("date_created"))
q = pd.read_json(L / "downloads.jsonl", lines=True, convert_dates=False)


def label(name):
    for k, v in [
        ("argoML", "Holte"),
        ("arg", "Argo"),
        ("profile", "Argo"),
        ("cal", "AMSR2"),
        ("era", "ERA5"),
        ("cmp", "GLORYS"),
        ("ost", "OSTIA"),
        ("rain", "R1"),
        ("woa", "WOA"),
        ("etopo", "ETOPO"),
        ("gebco", "GEBCO"),
        ("buoy", "NDBC"),
        ("NDBC", "NDBC"),
        ("ndbc", "NDBC"),
        ("korea", "KHOA"),
        ("oisst", "OISST"),
        ("Nov", "OISST"),
        ("pre.nc", "OISST"),
        ("ncei", "OISST"),
    ]:
        if name.startswith(k):
            return v
    return "documentation"


q["product"] = q.name.map(label)
q["download_sha256"] = q.sha256
q["status"] = np.where(q.sha256.notna(), "response archived by hash only", "failed")
q["phase"] = 3
q["signature"] = [
    p.read_bytes()[:4].hex() if p.is_file() and digest(p) == sha else ""
    for p, sha in zip((P / k for k in q.name), q.sha256)
]
old = pd.read_csv(A / "DATA_MANIFEST.csv", dtype=str)
old["phase"] = 1
out = pd.concat([old, q.drop(columns=["sha256"])], ignore_index=True)
save(
    out.merge(
        pd.read_csv(D / "configs/catalog.csv", dtype=str),
        on="product",
        how="left",
        validate="many_to_one",
    ),
    "DATA_MANIFEST",
)
print("new attempts / responses", len(q), q.sha256.count())
print(
    "Argo downloads",
    q.name.str.match("arg[0-9]").sum(),
    len(list(P.glob("arg[0-9]*.nc"))),
)
print("failed", q.loc[q.sha256.isna(), ["name", "http"]].to_dict("records"))
print(
    "SSRN responses",
    [
        (f, digest(P / f)[:10], (P / f).read_bytes()[:4])
        for f in ["ssrn", "buc.pdf", "ssrn_pdf"]
    ],
)
