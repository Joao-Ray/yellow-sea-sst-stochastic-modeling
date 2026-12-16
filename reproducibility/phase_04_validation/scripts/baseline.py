import ast, hashlib, os, csv
from pathlib import Path
from pypdf import PdfReader
from PIL import Image
import pandas as pd

w = Path(os.environ["W"])
rows = []
for p in (
    sorted(Path("..").glob("phase_0[123]*/*"))
    + sorted(Path("..").glob("phase_0[123]*/*/**/*"))
    + sorted(Path("../../src").rglob("*.py"))
    + sorted(Path("../../tests").rglob("*.py"))
):
    if not p.is_file() or "__pycache__" in str(p):
        continue
    b = p.read_bytes()
    kind = p.suffix
    desc = ""
    if kind == ".py":
        desc = " ".join(
            n.name
            for n in ast.walk(ast.parse(b))
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        )
    if kind == ".pdf":
        f = PdfReader(p)
        desc = str(len(f.pages))
        (w / (p.stem + ".txt")).write_text(
            "\n".join(z.extract_text() or "" for z in f.pages)
        )
    if kind == ".png":
        with Image.open(p) as f:
            desc = str(f.size)
            f.verify()
    if kind == ".csv":
        desc = str(sum(1 for _ in csv.reader(p.open())) - 1)
    rows.append((p, hashlib.sha256(b).hexdigest(), len(b), desc))
pd.DataFrame(
    rows, columns=["path", "sha256", "bytes", "functions_or_dimensions_or_records"]
).to_csv("logs/baseline.csv", index=False)
