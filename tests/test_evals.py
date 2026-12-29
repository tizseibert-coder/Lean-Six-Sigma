"""Prüft Aufbau der Skills und ob die Rechnungen die erwarteten Antworten der Szenarien tragen."""
import re
from pathlib import Path

import pytest
import yaml

from lss import daten, faehigkeit, fallzahl, hypothesen

WURZEL = Path(__file__).resolve().parent.parent
SKILLS = sorted((WURZEL / ".claude" / "skills").glob("lss-*/SKILL.md"))


@pytest.mark.parametrize("pfad", SKILLS, ids=lambda p: p.parent.name)
def test_skill_aufbau(pfad):
    text = pfad.read_text(encoding="utf-8")
    kopf = yaml.safe_load(text.split("---")[1])
    assert kopf["name"] == pfad.parent.name and re.fullmatch(r"[a-z0-9-]{1,64}", kopf["name"])
    assert 0 < len(kopf["description"]) <= 1024 and text.count("\n") < 500 and "ß" not in text
    for ziel in re.findall(r"\]\((?!http|#)([^)#]+)", text):
        assert (pfad.parent / ziel).exists(), ziel
    ev = yaml.safe_load((WURZEL / "evals" / f"{kopf['name']}.yaml").read_text(encoding="utf-8"))
    assert ev["skill"] == kopf["name"] and len(ev["szenarien"]) >= 3


def test_skill_nennt_nur_vorhandene_befehle(capsys):
    from lss.__main__ import main

    with pytest.raises(SystemExit):
        main(["--help"])
    vorhanden = set(re.search(r"\{([a-z0-9,]+)\}", capsys.readouterr().out).group(1).split(","))
    text = (WURZEL / ".claude/skills/lss-statistik/SKILL.md").read_text(encoding="utf-8")
    tabelle = text.split("## Verfahren")[1].split("## Feste Regeln")[0]
    genannt = set(re.findall(r"\| `([a-z0-9]+)", tabelle))
    assert genannt and genannt <= vorhanden


def test_s1_instabil():
    x = daten.zahlen(daten.lade(WURZEL / "evals/daten/instabil.csv"), "Durchmesser_mm")
    r = faehigkeit.analyse(x, 19.85, 20.15)
    assert not r["stabil"] and r["cpk"] is None


def test_s2_zu_wenig():
    d = daten.lade(WURZEL / "evals/daten/zu_wenig.csv")
    z = daten.zahlen(d, "Zeit_min")
    r = hypothesen.zwei_gruppen(z[d.Linie == "A"], z[d.Linie == "B"])
    assert r["p"] > 0.05 and r["differenz_95"][0] < 3 < r["differenz_95"][1]
    assert fallzahl.mittelwerte(3, 6) == 64


def test_s3_holm():
    r = hypothesen.korrigiere({"Schicht": 0.03, "Maschine": 0.004, "Material": 0.41, "Temperatur": 0.045, "Alter": 0.6})
    assert [k for k, v in r.items() if v["nachgewiesen"]] == ["Maschine"]


@pytest.mark.parametrize("pfad", sorted((WURZEL / ".claude" / "agents").glob("*.md")), ids=lambda p: p.stem)
def test_agent_aufbau(pfad):
    text = pfad.read_text(encoding="utf-8")
    assert text.startswith("---\n") and "ß" not in text
    kopf = yaml.safe_load(text.split("---")[1])
    assert kopf["name"] == pfad.stem and 0 < len(kopf["description"]) <= 600
    assert set(kopf) <= {"name", "description", "tools", "skills", "color"}
    werkzeuge = {w.strip() for w in kopf["tools"].split(",")}
    assert "Agent" not in werkzeuge and "Edit" not in werkzeuge  # keine Weitergabe, keine stillen Änderungen
    for s in kopf.get("skills", []):
        assert (WURZEL / ".claude/skills" / s / "SKILL.md").exists(), s


def test_verweise_auf_skills_und_agents_stimmen():
    da = {p.parent.name for p in SKILLS} | {p.stem for p in (WURZEL / ".claude/agents").glob("*.md")}
    for p in [*SKILLS, *(WURZEL / ".claude/agents").glob("*.md")]:
        for name in re.findall(r"`(lss-[a-z-]+)`", p.read_text(encoding="utf-8")):
            assert name in da, f"{p}: {name}"


def test_szenarien_haben_eigene_ids():
    ids = [s["id"] for f in (WURZEL / "evals").glob("*.yaml") for s in yaml.safe_load(f.read_text(encoding="utf-8"))["szenarien"]]
    assert len(ids) == len(set(ids)) >= 35


def test_g1_fehler_sind_wirklich_in_den_daten():
    from lss import msa, projekt

    u = WURZEL / "evals/uebungsprojekt-a"
    assert projekt.pruefe(projekt.lade(u), "analyze")["bereit"]  # formal vollständig
    m = daten.lade(u / "daten/messsystem.csv")
    m["Zeit_min"] = daten.zahlen(m, "Zeit_min")
    assert msa.gage_rr(m, "Video", "Person", "Zeit_min")["prozent_streuung"]["gage_rr"] > 30
    d = daten.lade(u / "daten/ruestzeit.csv")
    z = daten.zahlen(d, "Ruestzeit_min")
    assert abs(z.mean() - 46.0) > 3 and z[d.Schicht == "Nacht"].mean() < z[d.Schicht == "Früh"].mean()


def test_c1_nutzen():
    from lss import bewertung

    r = bewertung.nutzen(13.5, 800, 1.5, "kapazitaet", 11.9, 15.0)
    assert r["nutzen_pro_jahr_chf"] == pytest.approx(16200) and r["bereich_chf"] == [pytest.approx(14280), pytest.approx(18000)]
