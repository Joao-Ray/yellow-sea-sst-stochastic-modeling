"""Fetch public products and metadata only, logging each attempt."""

from pathlib import Path
import sys, requests, hashlib, json, datetime
from concurrent.futures import ThreadPoolExecutor

D = Path(__file__).resolve().parents[1]
C = Path("/tmp/p3")
C.mkdir(exist_ok=True)


def fetch(arg):
    name, url = arg
    target = C / name
    if target.exists():
        return
    rec = dict(
        name=name, url=url, utc=datetime.datetime.now(datetime.timezone.utc).isoformat()
    )
    try:
        with requests.get(url, timeout=55, stream=True) as r:
            rec.update(
                http=r.status_code,
                modified=r.headers.get("Last-Modified"),
                content=r.headers.get("Content-Type"),
            )
            r.raise_for_status()
            with target.with_suffix(target.suffix + ".part").open("wb") as f:
                for b in r.iter_content(524288):
                    f.write(b)
                    if f.tell() > 140000000:
                        raise ValueError("size cap")
            f = target.with_suffix(target.suffix + ".part")
            rec.update(
                size=f.stat().st_size, sha256=hashlib.sha256(f.read_bytes()).hexdigest()
            )
            f.rename(target)
    except Exception as e:
        rec["error"] = type(e).__name__
    with (D / "logs/downloads.jsonl").open("a") as f:
        f.write(json.dumps(rec) + "\n")
    print(name, rec.get("http"), rec.get("size"), rec.get("error"), flush=True)


if __name__ == "__main__":
    for file in sys.argv[1:]:
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(fetch, json.loads(Path(file).read_text()).items()))
