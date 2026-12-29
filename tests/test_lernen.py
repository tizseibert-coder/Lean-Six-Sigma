"""Lernprogramm: Aufbau der Fragen, Handrechnungen und Lernstand."""
import random
import re

import pytest
import yaml

from lss import faehigkeit, lernen
from lss.__main__ import main
from lss.daten import DatenFehler


def test_bank_vollstaendig():
    b = lernen.bank()
    assert len(b) >= 70 and all(sum(q["thema"] == t for q in b) >= 5 for t in lernen.THEMEN)
    assert len({q["frage"] for q in b}) == len(b)
    text = lernen.BANK.read_text(encoding="utf-8")
    assert "ß" not in text and not re.search(r"\b(ASQ|AIAG|IASSC|inspire)\b", text)


def test_richtige_antwort_nicht_an_laenge_erkennbar():
    b = lernen.bank()
    laengste = sum(len(str(q["richtig"])) > max(len(str(x)) for x in q["falsch"]) for q in b) / len(b)
    assert 0.1 < laengste < 0.45, laengste


@pytest.mark.parametrize("name", lernen.AUFGABEN)
def test_rechenaufgaben_eindeutig(name):
    for s in range(150):
        q = lernen.rechenaufgabe(name, random.Random(s))
        assert len({q["richtig"], *q["falsch"]}) == 4 and len(q["falsch"]) == 3
        assert not re.search(r"\b(nan|inf)\b", q["frage"] + q["richtig"]) and "-" not in q["richtig"][:1]


def _zahlen(t):
    return [float(x.replace("'", "")) for x in re.findall(r"\d[\d']*(?:\.\d+)?", t)]


@pytest.mark.parametrize("s", range(25))
def test_unabhaengig_nachgerechnet(s):
    """Antworten aus den Zahlen im Aufgabentext neu rechnen."""
    r = random.Random(s)
    q = {n: lernen.rechenaufgabe(n, r) for n in lernen.AUFGABEN}
    w = {n: _zahlen(x["frage"]) for n, x in q.items()}
    a = {n: (_zahlen(x["richtig"]) or [None])[0] for n, x in q.items()}
    t = w["taktzeit"]; assert a["taktzeit"] == pytest.approx((t[0] - t[1]) * 60 / t[2], abs=0.5)
    t = w["little"]; assert a["little"] == pytest.approx((t[0] + t[1]) / t[2], abs=0.05) and t[1] > 0
    t = w["wertschoepfung"]; assert a["wertschoepfung"] == pytest.approx(100 * t[2] / (t[0] * t[1] * 60), abs=0.005)
    t = w["engpass"]; assert a["engpass"] == pytest.approx(3600 / max(t), abs=0.05)
    t = w["werker"]; assert a["werker"] - 1 < t[0] / t[1] <= a["werker"]
    t = w["maschinentakt"]; assert a["maschinentakt"] == pytest.approx(t[0] + t[1] + t[2] * 60 / t[3], abs=0.05)
    t = w["ruesten"]; assert a["ruesten"] == t[0] - t[1] - t[2] > 0
    t = w["dpmo"]; assert a["dpmo"] == pytest.approx(faehigkeit.dpmo(int(t[2] + 3 * t[3]), int(t[0]), int(t[1])), abs=0.5)
    t = w["ppm"]; assert a["ppm"] == pytest.approx((t[1] + t[2]) / t[0] * 1e6, abs=0.5)
    t = w["ausbeute"]; assert a["ausbeute"] == pytest.approx(t[0] * t[1] * t[2] / 1e4, abs=0.05)
    t = w["cp"]; assert a["cp"] == pytest.approx((t[1] - t[0]) / 6 / t[3], abs=0.006)
    t = w["cpk"]; assert a["cpk"] == pytest.approx(min(t[1] - t[2], t[2] - t[0]) / 3 / t[3], abs=0.006)
    t = w["einzelwertkarte"]; assert a["einzelwertkarte"] == pytest.approx(t[0] + 2.66 * t[1], abs=0.05)
    t = w["vertrauensbereich"]; assert a["vertrauensbereich"] == pytest.approx(t[1] - t[4] * t[2] / t[0] ** 0.5, abs=0.006)
    t = w["rpz"]; assert a["rpz"] == t[0] * t[1] * t[3] and t[3] < t[2]
    t = w["gage"]; assert a["gage"] == pytest.approx(100 * (t[0] / t[1]) ** 0.5, abs=0.5)
    t = w["median"]; assert a["median"] == sorted(t)[3] and len(t) == 7


def test_quiz_auswerten_und_stand(tmp_path):
    e = lernen.quiz(13, seed=5, ablage=tmp_path)
    assert {q["thema"] for q in e["fragen"]} == set(lernen.THEMEN)
    richtig = [q["loesung"] for q in e["fragen"]]
    richtig[0] = "-"
    r = lernen.auswerten(e["datei"], " ".join(f"{i}{a}" for i, a in enumerate(richtig, 1)))
    assert "12 von 13" in r["aussage"] and r["gezaehlt"]
    assert not lernen.auswerten(e["datei"], "a" * 13)["gezaehlt"]  # zählt nur einmal
    s = lernen.stand(tmp_path)
    assert sum(x["beantwortet"] for x in s["themen"]) == 13 and s["naechste"][0] == e["fragen"][0]["thema"]
    assert all(x["stufe"] != "sicher" for x in s["themen"])
    with pytest.raises(DatenFehler):
        lernen.quiz(5, seed=5, ablage=tmp_path)


def test_gleicher_seed_gleiches_quiz(tmp_path):
    a, b = (lernen.quiz(20, seed=9, ablage=tmp_path / x)["fragen"] for x in "ab")
    assert a == b and len({q["frage"] for q in a}) == 20
    stellen = [q["loesung"] for q in lernen.quiz(90, seed=3, ablage=tmp_path / "c")["fragen"]]
    assert all(10 < stellen.count(x) < 40 for x in "abcd")


def test_antworten_lesen():
    assert lernen.lies_antworten("1a 3C", 3) == ["a", "-", "c"]
    assert lernen.lies_antworten("a, c -", 3) == ["a", "c", "-"]
    for falsch in ("ab", "1a 4b", "1a 1b", "1a hallo", "abx"):
        with pytest.raises(DatenFehler):
            lernen.lies_antworten(falsch, 3)


def test_zusatzfragen_und_befehl(tmp_path, capsys):
    z = tmp_path / "eigene.yaml"
    z.write_text(yaml.safe_dump({"fragen": [{"thema": "control", "frage": "F?", "richtig": "r", "falsch": ["x", "y", "z"], "erklaerung": "e"}]}), encoding="utf-8")
    assert any(q["frage"] == "F?" for q in lernen.quiz(6, ["control"], 1, tmp_path / "q", [z])["fragen"])
    main(["lernen", "quiz", "--thema", "lean", "--anzahl", "3", "--seed", "2", "--ablage", str(tmp_path / "l")])
    aus = capsys.readouterr().out
    assert "1. " in aus and "loesung" not in aus and "erklaerung" not in aus
    main(["lernen", "auswerten", str(tmp_path / "l" / "quiz-2.yaml"), "--antworten=- - -"])
    assert "0 von 3" in capsys.readouterr().out
    main(["lernen", "stand", "--ablage", str(tmp_path / "l")])
    assert "nicht voraus" in capsys.readouterr().out


def test_beispiel_einzelstueckfluss():
    """Fünf Teile, vier Schritte zu 2 Minuten: Los 40, Einzelstück 16 Minuten."""
    fertig = [0.0] * 4
    for _ in range(5):
        t = 0.0
        for k in range(4):
            fertig[k] = t = max(t, fertig[k]) + 2
    assert t == 16 and 5 * 2 * 4 == 40
