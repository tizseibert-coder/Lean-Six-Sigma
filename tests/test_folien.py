"""Präsentationen: Zahlenabgleich, Widersprüche, Platz und Aufbau der Datei."""
import shutil
from pathlib import Path

import pytest
import yaml
from pptx import Presentation

from lss import folien
from lss.daten import DatenFehler

W = Path(__file__).resolve().parent.parent
BSP = W / "beispiele" / "ruestzeit"


@pytest.fixture
def projekt(tmp_path):
    shutil.copytree(BSP, tmp_path / "p")
    return tmp_path / "p"


def baue(ordner, folien_, tmp_path, **k):
    f = ordner / "praesentationen" / "t.yaml"
    f.write_text(yaml.safe_dump({"format": "gate", "phase": "control", "titel": "Titel als ganze Aussage", "folien": folien_, **k}, allow_unicode=True), encoding="utf-8")
    return folien.baue(f, tmp_path / "t.pptx")


ENTSCHEID = {"art": "entscheid", "titel": "Wir bitten um die Abnahme", "antrag": "Abnehmen", "punkte": [{"was": "Abnahme", "wer": "Leitung", "bis": "heute"}]}


@pytest.mark.parametrize("name,n", [("abschluss", 12), ("a3", 1)])
def test_beispiel_ohne_maengel(name, n, tmp_path):
    r = folien.baue(BSP / "praesentationen" / f"{name}.yaml", tmp_path / "x.pptx")
    assert r["maengel"] == [] and r["folien"] == n
    p = Presentation(tmp_path / "x.pptx")
    assert len(p.slides) == n and all(s.shapes.title.text_frame.text for s in p.slides)
    diagramme = [s.chart for f in p.slides for s in f.shapes if s.has_chart]
    assert len(diagramme) == 2  # bearbeitbar, nicht als Bild
    for f in p.slides:
        for s in f.shapes:
            assert s.left >= 0 and s.top >= 0 and s.left + s.width <= p.slide_width and s.top + s.height <= p.slide_height, s.name
    fuss = [s.text_frame.text for l in p.slide_layouts for s in l.shapes if s.name == "Fusszeile"]
    assert fuss and all("künstliche Daten" in t and "ENTWURF" not in t for t in fuss)


def test_regelkarte_traegt_die_rohdaten(tmp_path):
    folien.baue(BSP / "praesentationen" / "abschluss.yaml", tmp_path / "x.pptx")
    ch = next(s.chart for f in Presentation(tmp_path / "x.pptx").slides for s in f.shapes if s.has_chart and s.name == "Regelkarte")
    r = {s.name: list(s.values) for s in ch.plots[0].series}
    assert len(r["Messwert vorher"]) == 45 and len(r["Messwert nachher"]) == 35
    assert r["Messwert vorher"][0] == 38.7 and round(r["Mittelwert nachher"][0], 1) == 28.8


def test_unbelegte_zahl_wird_gemeldet(projekt, tmp_path):
    k = {"art": "karten", "titel": "Wir sparen damit 50'000 Franken pro Jahr", "karten": [{"titel": "A", "text": "42.3 Minuten vorher"}, {"titel": "B", "text": "Abnahme am 3. Mai 2029"}]}
    r = baue(projekt, [k, ENTSCHEID], tmp_path)
    m = " ".join(r["maengel"])
    assert "50'000" in m and "03.05.2029" in m and "42.3" not in m
    assert any("ENTWURF" in s.text_frame.text for l in Presentation(tmp_path / "t.pptx").slide_layouts for s in l.shapes if s.has_text_frame)


def test_widerspruch_zwischen_projektstand_und_daten(projekt, tmp_path):
    f = projekt / "projekt.yaml"
    f.write_text(f.read_text(encoding="utf-8").replace("basis: {wert: 42.3", "basis: {wert: 46.0"), encoding="utf-8")
    d = {"art": "diagramm", "titel": "Die Rüstzeit ist seit der Umstellung kürzer", "diagramm": {"art": "regelkarte", "datei": "ruestzeit.csv", "wert": "Ruestzeit_min", "phase": "Phase", "stuetzt": {"vorher": "basis", "nachher": "ergebnis"}, "quelle": "Q"}}
    r = baue(projekt, [d, ENTSCHEID], tmp_path)
    assert [m for m in r["maengel"] if "WIDERSPRUCH" in m and "46" in m and "42.29" in m] and len([m for m in r["maengel"] if "WIDERSPRUCH" in m]) == 1


def test_zu_langer_text_und_schwache_titel(projekt, tmp_path):
    k = {"art": "karten", "titel": "Analyse", "karten": [{"titel": "A", "text": "Wort " * 300}, {"titel": "B", "text": "kurz"}]}
    m = " ".join(baue(projekt, [k], tmp_path)["maengel"])
    assert "zu lang" in m and "Thema, keine Aussage" in m and "endet mit einer Folie der Art «entscheid»" in m


def test_verfehltes_ziel_wird_nicht_beschoenigt():
    d = {"kennzahl": {"richtung": "kleiner", "zielwert": 25, "basis": {"wert": 42.3}, "ergebnis": {"wert": 28.8}}}
    a = folien.abgeleitet(d)
    assert a["erreicht"] is False and round(a["zielerreichung"]) == 78 and round(a["aenderung"], 1) == 13.5
    from lss.folien_entwurf import _ergebnissatz, _wirkung

    assert folien.setze_ein("{name}", {"name": "X"}) == "X"
    assert "nicht erreicht" in _ergebnissatz(d) and "zielerreichung" in _wirkung(d, None)["text"]


@pytest.mark.parametrize("text,erwartet", [
    ("Rund 16'200 Franken", [(16200.0, 0)]), ("Hypothese H1 und 5S", []), ("12.9 bis 13.5 Minuten", [(12.9, 1), (13.5, 1)]), ("95-%-Bereich 1.5 bis 3", [(1.5, 1), (3.0, 0)]), ("mit 95 % Sicherheit", []), ("bis 30. November 2026", [])])
def test_zahlen_lesen(text, erwartet):
    assert [(w, s) for w, s, _ in folien.lies_zahlen(text)[1]] == erwartet


def test_zahl_und_einheit_bleiben_zusammen():
    from lss.pptx_bau import halte

    assert halte("beim Rüsten 13.5 Minuten, n = 45, CHF 200") == "beim Rüsten 13.5\u00a0Minuten, n\u00a0=\u00a045, CHF\u00a0200"


def test_ohne_arial_gleiche_beurteilung(tmp_path, monkeypatch):
    from matplotlib import font_manager as fm

    from lss import pptx_bau

    dejavu = {g: fm.findfont(fm.FontProperties(family=["DejaVu Sans"], weight=g)) for g in ("bold", "normal")}
    monkeypatch.setattr(fm, "findfont", lambda p, *a, **k: dejavu["bold" if p.get_weight() == "bold" else "normal"])
    pptx_bau._schrift.cache_clear()
    try:
        assert folien.baue(BSP / "praesentationen" / "abschluss.yaml", tmp_path / "x.pptx")["maengel"] == []
        assert pptx_bau._schrift(False)[1] == 0.9
    finally:
        pptx_bau._schrift.cache_clear()


def test_rundung():
    assert folien._gedeckt(29, 0, [28.8]) and folien._gedeckt(16200, 0, [16171.4]) and not folien._gedeckt(28.9, 1, [28.8]) and not folien._gedeckt(17000, 0, [16171.4])


@pytest.mark.parametrize("fmt,phase", [("gate", p) for p in ("define", "measure", "analyze", "improve", "control")] + [("abschluss", None), ("zertifizierung", None), ("a3", None)])
def test_entwurf_laesst_sich_bauen(fmt, phase, tmp_path):
    for i, q in enumerate((W / "vorlagen" / "projekt.yaml", BSP / "projekt.yaml", W / "evals/uebungsprojekt-b/projekt.yaml", W / "evals/uebungsprojekt-c/projekt.yaml")):
        o = tmp_path / str(i)
        o.mkdir()
        shutil.copy(q, o / "projekt.yaml")
        y = folien.entwurf(o, fmt, phase)
        r = folien.baue(y)
        assert r["maengel"] and (o / "praesentationen" / f"{y.stem}.pptx").exists()
        with pytest.raises(DatenFehler, match="überschrieben"):
            folien.entwurf(o, fmt, phase)
        if fmt == "gate" and i:
            assert 5 <= r["folien"] <= 8


def test_fehler_sind_verstaendlich(projekt, tmp_path):
    with pytest.raises(DatenFehler, match="Platzhalter"):
        baue(projekt, [{**ENTSCHEID, "antrag": "{kennzahl.gibtsnicht}"}], tmp_path)
    with pytest.raises(DatenFehler, match="'art'"):
        baue(projekt, [{"art": "film"}], tmp_path)
    with pytest.raises(DatenFehler, match="projekt.yaml"):
        (tmp_path / "leer.yaml").write_text("format: gate\nfolien: []\n")
        folien.baue(tmp_path / "leer.yaml")
