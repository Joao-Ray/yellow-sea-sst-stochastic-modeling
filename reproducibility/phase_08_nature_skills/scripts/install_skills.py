"""Install or verify the pinned Nature Skills inside this research repository."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

PHASE = Path(__file__).resolve().parents[1]
ROOT = PHASE.parents[1]
UPSTREAM = "https://github.com/Yuan1z0825/nature-skills.git"
COMMIT = "53cecc0d65c9a0113bd34e00e1e0567c8c38f60e"
SKILLS_TREE = "bc9b9e46ac0bd8cc75e27220be86078e44fc945e"


def git(*args, cwd=ROOT):
    return subprocess.check_output(["git", *args], cwd=cwd).strip().decode()


def fingerprint(path):
    """Verify tracked content and executable mode, ignoring generated caches."""
    files = {}
    for file in path.rglob("*"):
        rel = file.relative_to(path)
        if set(rel.parts) & {"__pycache__", ".pytest_cache", ".DS_Store"}:
            continue
        if file.is_symlink():
            raise ValueError(f"Unexpected symlink: {file}")
        if file.is_file() and file.suffix not in {".pyc", ".pyo"}:
            files[rel.as_posix()] = [hashlib.sha256(file.read_bytes()).hexdigest(),
                                     bool(file.stat().st_mode & 0o111)]
    return files


def inspect(source, destination, check_only):
    if git("rev-parse", "HEAD", cwd=source) != COMMIT:
        raise ValueError("The source checkout must be at the pinned commit")
    if git("rev-parse", "HEAD:skills", cwd=source) != SKILLS_TREE:
        raise ValueError("Unexpected upstream skills Git tree")
    if git("status", "--porcelain", "--untracked-files=no", "--", "skills", cwd=source):
        raise ValueError("The upstream skills checkout has local changes")
    names = git("ls-tree", "--name-only", "HEAD:skills", cwd=source).splitlines()
    manifest = json.loads((source / ".codex-plugin/plugin.json").read_text())
    if destination.is_symlink() or destination.parent.is_symlink():
        raise ValueError("Project skills path must not be a symlink")
    destination.mkdir(parents=True, exist_ok=True)
    expected = {}
    for name in names:
        local = destination / name
        target = source / "skills" / name
        expected[name] = fingerprint(target)
        if local.is_symlink() or (local.exists() and (
            not local.is_dir() or fingerprint(local) != expected[name]
        )):
            raise ValueError(f"Existing skill differs and was preserved: {local}")
        if check_only and not local.exists():
            raise ValueError(f"Missing installed skill: {local}")
    if not check_only:
        missing = [name for name in names if not (destination / name).exists()]
        with TemporaryDirectory(prefix=".nature-install-", dir=destination) as stage:
            for name in missing:
                shutil.copytree(source / "skills" / name, Path(stage) / name, symlinks=True,
                                ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache",
                                                              "*.pyc", "*.pyo", ".DS_Store"))
                if fingerprint(Path(stage) / name) != expected[name]:
                    raise ValueError(f"Staging verification failed: {name}")
            for name in missing:
                (Path(stage) / name).rename(destination / name)
    rows = []
    for name in names:
        local = destination / name
        if fingerprint(local) != expected[name]:
            raise ValueError(f"Installed content differs: {name}")
        front = (local / "SKILL.md").read_text().split("---", 2)[1]
        meta = local / "manifest.yaml"
        match = re.search(r"^version:\s*([^\n]+)", meta.read_text(), re.M) if meta.exists() else None
        rows.append({"directory": name, "codex_name": re.search(r"^name:\s*(\S+)", front, re.M)[1],
                     "kind": "shared" if name == "nature-shared" else "skill",
                     "manifest_version": match[1].strip("\"' ") if match else None,
                     "files": len(expected[name]), "content": "MATCH",
                     "tree_object": git("rev-parse", f"HEAD:skills/{name}", cwd=source)})
    return {"upstream": UPSTREAM, "commit": COMMIT, "skills_tree_object": SKILLS_TREE,
            "plugin_version": manifest["version"], "destination": ".agents/skills",
            "preexisting_user_skills": sorted(str(p.parent.relative_to(Path.home() / ".codex/skills"))
                                                 for p in (Path.home() / ".codex/skills").rglob("SKILL.md")),
            "skills": rows}


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="reuse a clean checkout at the pin")
    parser.add_argument("--check", action="store_true", help="verify without copying")
    parser.add_argument("--json-out", type=Path, help="optional installation inventory")
    args = parser.parse_args()
    runtime = ROOT / ".nature-runtime"
    runtime.mkdir(exist_ok=True)
    destination = ROOT / ".agents/skills"
    if args.source:
        report = inspect(args.source.resolve(), destination, args.check)
    else:
        with TemporaryDirectory(prefix="source-", dir=runtime) as stage:
            source = Path(stage)
            git("init", "-q", cwd=source)
            git("fetch", "--depth=1", UPSTREAM, COMMIT, cwd=source)
            git("checkout", "--detach", "FETCH_HEAD", cwd=source)
            report = inspect(source, destination, args.check)
    result = json.dumps(report, indent=2) + "\n"
    if args.json_out:
        args.json_out.write_text(result)
    print(f"Verified {len(report['skills'])} complete directories at {COMMIT}")


if __name__ == "__main__":
    run()
