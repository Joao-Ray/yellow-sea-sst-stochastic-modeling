from sources import *
import re, ast, io, gzip, collections
from PIL import Image
import pandas as pd


def git(*args):
    return subprocess.check_output(["git", *args], cwd=A.parents[1])


refs = [
    "bb9c2671b7231ed0ab3f4bd94d125ade558f137d",
    "99aaaec4fee5c34b41f60ef784875830dbf44a1a",
]
history = git(
    "log", "--reverse", "--topo-order", "--format=%H%x09%cI%x09%s", *refs
).decode()
(A / "logs/history.tsv").write_text(history)
assets = {}
tips = {}
errors = []
for line in history.splitlines():
    rev, t, _ = line.split("\t", 2)
    for raw in git("ls-tree", "-rz", rev).split(b"\0")[:-1]:
        head, path = raw.decode().split("\t", 1)
        oid = head.split()[-1]
        row = assets.setdefault((path, oid), [rev, t, [], []])
        row[2].append(rev[:7])
        if rev in refs:
            row[3].append(rev[:7])
            tips[rev, path] = oid
rows = []
for (path, oid), (rev, t, versions, active) in assets.items():
    data = git("cat-file", "blob", oid)
    suffix = Path(path).suffix
    integrity = "Git blob OK"
    assert (
        hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        == oid
    )
    try:
        if suffix == ".py":
            ast.parse(data)
        elif suffix in [".ipynb", ".json"]:
            json.loads(data)
        elif suffix == ".png":
            Image.open(io.BytesIO(data)).verify()
        elif suffix in [".csv", ".gz"]:
            pd.read_csv(io.BytesIO(gzip.decompress(data) if suffix == ".gz" else data))
        elif suffix in [".md", ".txt", ".log", ".svg"]:
            data.decode()
        if not data:
            integrity = "EMPTY"
    except Exception as e:
        integrity = str(e)[:120]
    role = (
        "code"
        if suffix == ".py"
        else (
            "design/config"
            if "protocol" in path or "config" in path
            else (
                "figure"
                if suffix in [".png", ".svg"]
                else (
                    "results/records"
                    if suffix in [".json", ".csv", ".gz", ".log"]
                    else (
                        "manuscript"
                        if "manuscript" in path
                        or "Revision" in path
                        or "supplement" in path
                        else "notebook" if suffix == ".ipynb" else "metadata/docs"
                    )
                )
            )
        )
    )
    rows.append(
        [
            path,
            role,
            rev,
            t,
            ",".join(active) or "historical",
            oid,
            len(data),
            hashlib.sha256(data).hexdigest(),
            integrity,
            (
                "superseded snapshot"
                if not active
                else (
                    "see test logs"
                    if path.startswith("tests/")
                    else "tracked; execution assessed at claim level"
                )
            ),
            len(versions),
        ]
    )
df = pd.DataFrame(
    rows,
    columns="Path Purpose FirstSeen CommitTime Tips GitBlob Bytes SHA256 Integrity Reproducibility Snapshots".split(),
)
df["IdenticalPathCount"] = df.groupby("SHA256").Path.transform("nunique")
df.to_csv(A / "ASSET_INVENTORY.csv", index=False)
print(
    len(df),
    len(history.splitlines()),
    len(tips),
    df.Integrity.value_counts().head(),
    sum(df.IdenticalPathCount > 1),
)
checks = []
for file in P.rglob("checksums.json"):
    for k, v in read(file).items():
        if not isinstance(v, str):
            continue
        p = file.parent / k
        checks.append(
            [
                str(file.relative_to(H)),
                k,
                v,
                (
                    "absent"
                    if not p.is_file()
                    else (
                        "ok"
                        if hashlib.sha256(p.read_bytes()).hexdigest() == v
                        else "mismatch"
                    )
                ),
            ]
        )
for file in P.rglob("frozen_protocol.json"):
    for key, v in read(file).items():
        if not isinstance(v, dict) or "sha256" not in key:
            continue
        for k, digest in v.items():
            p = H / k
            if not isinstance(digest, str) or not re.fullmatch("[a-f0-9]{64}", digest):
                continue
            checks.append(
                [
                    str(file.relative_to(H)),
                    k,
                    digest,
                    (
                        "absent"
                        if not p.is_file()
                        else (
                            "ok"
                            if hashlib.sha256(p.read_bytes()).hexdigest() == digest
                            else "changed since freeze"
                        )
                    ),
                ]
            )
t = pd.DataFrame(checks, columns=["record", "path", "declared", "at_99aaaec"])
t.to_csv(A / "logs/checksums.csv", index=False)
print(t.at_99aaaec.value_counts())
links = []
for root in [H, A.parents[1]]:
    for file in root.rglob("*.md"):
        if A in file.parents:
            continue
        for name in re.findall(r"\]\(([^)\n]+)\)", file.read_text()):
            if ":" not in name and not (file.parent / name.split("#")[0]).exists():
                links.append([root.name, str(file.relative_to(root)), name])
pd.DataFrame(links, columns=["root", "path", "unresolved_relative_link"]).to_csv(
    A / "logs/links.csv", index=False
)
text = next((A.parents[1] / "paper").glob("*.txt")).read_text()
pages = re.split(r"<PARSED TEXT FOR PAGE: \d+ / 28>", text)[1:]
assert len(pages) == 28
out = []
for i, page in enumerate(pages, 1):
    for j, par in enumerate(re.split(r"\n\s*\n", page), 1):
        par = " ".join(par.split())
        if par:
            out.append([i, j, par, "|".join(re.findall(r"[−+-]?\d+(?:\.\d+)?%?", par))])
pd.DataFrame(out, columns=["page", "block", "text", "tokens"]).to_csv(
    A / "logs/manuscript_index.csv", index=False
)
