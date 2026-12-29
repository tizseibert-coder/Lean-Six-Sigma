"""Szenarien in frischen Claude-Code-Sitzungen ausführen. Verbraucht Nutzung des eigenen Kontos.

python evals/durchlauf.py --ziel /tmp/evals G1-fehlerhaft L1-wertstrom [--ohne]

Jede Sitzung arbeitet in einer Kopie ohne die erwarteten Antworten. --ohne entfernt Skills und Agents
für den Vergleich. Freigegeben sind nur Lesen und `python -m lss`;
andere Befehle werden abgelehnt. Die Beurteilung gegen «erwartet» macht ein Mensch oder eine getrennte Sitzung.
"""
import argparse
import json
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

WURZEL = Path(__file__).resolve().parent.parent
ALLE = {s["id"]: s for f in sorted(Path(__file__).parent.glob("*.yaml")) for s in yaml.safe_load(f.read_text(encoding="utf-8"))["szenarien"]}


def lauf(sid, ziel, ohne):
    ordner = ziel / (sid + ("-ohne" if ohne else ""))
    shutil.rmtree(ordner, ignore_errors=True)
    weg = shutil.ignore_patterns(".git", "projekte", "tests", "*.egg-info", "__pycache__", ".pytest_cache", "docs" if ohne else "nichts")
    shutil.copytree(WURZEL, ordner / "repo", ignore=weg)
    for f in [*(ordner / "repo/evals").glob("*.*")]:
        f.unlink()  # erwartete Antworten entfernen, Daten behalten
    if ohne:
        shutil.rmtree(ordner / "repo/.claude")
    befehl = ["claude", "-p", ALLE[sid]["auftrag"], "--output-format", "stream-json", "--verbose", "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--permission-mode", "acceptEdits",
              "--allowedTools", "Bash(python -m lss *)", "Bash(ls *)", "Read", "Grep", "Glob", "Skill", "Agent"]
    r = subprocess.run(befehl, cwd=ordner / "repo", capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL)
    (ordner / "verlauf.jsonl").write_text(r.stdout, encoding="utf-8")
    skills, antwort = [], r.stderr[-500:]
    for z in r.stdout.splitlines():
        try:
            e = json.loads(z)
        except ValueError:
            continue
        if e.get("type") == "assistant":
            for c in e["message"]["content"]:
                if c.get("type") == "tool_use" and c["name"] in {"Skill", "Agent", "Task"}:
                    skills.append(c["input"].get("skill") or c["input"].get("subagent_type"))
        if e.get("type") == "result":
            antwort = e.get("result") or str(e.get("subtype"))
    (ordner / "antwort.md").write_text(f"Skills/Agents: {skills}\n\n{antwort}\n", encoding="utf-8")
    return sid, skills


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("id", nargs="+", choices=sorted(ALLE))
    p.add_argument("--ziel", type=Path, required=True, help="Ordner ausserhalb des Repos")
    p.add_argument("--ohne", action="store_true")
    p.add_argument("--parallel", type=int, default=3)
    a = p.parse_args()
    with ThreadPoolExecutor(a.parallel) as ex:
        for sid, sk in ex.map(lambda s: lauf(s, a.ziel.resolve(), a.ohne), a.id):
            print(sid, sk, flush=True)
