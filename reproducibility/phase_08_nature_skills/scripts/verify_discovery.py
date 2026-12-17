"""Query the installed Codex app server for project-scoped skill discovery."""

import argparse
from collections import Counter
import json
import os
from pathlib import Path
from queue import Empty, Queue
import subprocess
from threading import Thread

PHASE = Path(__file__).resolve().parents[1]
ROOT = PHASE.parents[1]


def skills_list():
    state = ROOT / ".nature-runtime/codex-discovery"
    state.mkdir(parents=True, exist_ok=True)
    app = subprocess.Popen(["codex", "app-server", "--listen", "stdio://"],
                           cwd=ROOT, env={**os.environ, "CODEX_SQLITE_HOME": str(state)},
                           stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    lines = Queue()

    def read():
        for line in app.stdout:
            lines.put(json.loads(line))
        lines.put(None)

    Thread(target=read, daemon=True).start()

    def send(message):
        app.stdin.write(json.dumps(message) + "\n")
        app.stdin.flush()

    def receive(identifier):
        try:
            while response := lines.get(timeout=12):
                if response.get("id") == identifier:
                    if "error" in response:
                        raise RuntimeError(response["error"])
                    return response["result"]
        except Empty:
            pass
        raise RuntimeError(f"Codex app-server produced no response for request {identifier}")

    try:
        send({"id": 0, "method": "initialize", "params": {
            "clientInfo": {"name": "nature-skills-project-verifier", "version": "1.0"}}})
        receive(0)
        send({"method": "initialized"})
        send({"id": 1, "method": "skills/list",
              "params": {"cwds": [str(ROOT)], "forceReload": True}})
        return receive(1)["data"][0]
    finally:
        app.terminate()
        app.wait(timeout=10)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--json-out", type=Path)
    args = cli.parse_args()
    discovered = skills_list()
    inventory = json.loads((PHASE / "INSTALL_MANIFEST.json").read_text())
    expected = {item["codex_name"]: item for item in inventory["skills"]}
    location = ROOT / ".agents/skills"
    checked = {}
    for skill in discovered["skills"]:
        path = Path(skill["path"])
        if path.is_relative_to(location):
            name = skill["name"]
            if name not in expected:
                continue
            correct = path == location / expected[name]["directory"] / "SKILL.md"
            checked[name] = {"enabled": skill["enabled"], "scope": skill["scope"],
                             "path": str(path.relative_to(ROOT)), "path_matches": correct}
    missing = set(expected) - checked.keys() - {"nature-shared"}
    bad = {name for name, item in checked.items() if not item["enabled"] or not item["path_matches"]}
    counts = Counter(skill["name"] for skill in discovered["skills"])
    duplicates = {name: counts[name] for name in expected if counts[name] > 1}
    version_result = subprocess.run(["codex", "--version"], check=True, capture_output=True, text=True)
    result = {"codex_version": version_result.stdout.strip(), "method": "skills/list forceReload",
              "discovered": checked, "missing": sorted(missing), "invalid": sorted(bad),
              "duplicates": duplicates, "scanner_errors": discovered.get("errors", [])}
    output = json.dumps(result, indent=2) + "\n"
    if args.json_out:
        args.json_out.write_text(output)
    print(output, end="")
    if missing or bad or duplicates:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
