"""Vorzeigeprojekt: Projektstand, Auswertungen und Folien müssen zu den Rohdaten passen."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml
from pptx import Presentation

from lss import diagramme, folien, msa, projekt, regelkarten
from lss.daten import DatenFehler

R = Path(__file__).resolve().parent.parent / "beispiele" / "rohmaterial"
lies = lambda n: pd.read_csv(R / n, sep=";")
D = projekt.lade(R)


def text(n):
    return (R / "auswertungen" / n).read_text(encoding="utf-8")


def test_projekt_ist_als_uebung_vollstaendig():
    r = projekt.pruefe(D, "control")
    assert D["uebung"] is True and r["bereit"], r["offen"]


def test_termine_sind_stimmig():
    g = [D["gates"][p]["datum"] for p in projekt.PHASEN]
    b = pd.to_datetime(lies("bestand.csv").groupby("Phase").Datum.last(), format="%d.%m.%Y")
    assert g == sorted(g) and D["charter"]["start"] < g[0] and g[-1] <= D["charter"]["ende"]
    assert b["nachher"].date() < g[-1] and b["vorher"].date() < g[1]


def test_kpi_1_und_zusammenhang_mit_kpi_2():
    b, g = lies("bestand.csv"), lies("sollgewichte.csv")
    v, n = (b[b.Phase == p] for p in ("vorher", "nachher"))
    for x, k in ((v, "basis"), (n, "ergebnis")):
        assert round(x.Abweichung_pct.mean(), 1) == D["kennzahl"][k]["wert"] and len(x) == D["kennzahl"][k]["n"]
    assert ((b.System_kg - b.Zaehlung_kg) == b.Differenz_kg).all()
    assert (v.Abweichung_pct > 5).sum() == 29 and (v.Differenz_kg > 0).all() and (n.Abweichung_pct.abs() <= 5).all()
    assert regelkarten.imr(b.Abweichung_pct, b.Phase.to_numpy()).stabil
    gv = g[g.Phase == "vorher"]
    kg = (gv.Verbrauch_kg * gv.Abweichung_pct / 100).sum()
    assert round(kg) == 6977 and v.Differenz_kg.sum() == 8236 and round(100 * kg / 8236) == 85
    gesunken = 100 * (1 - n.Abweichung_pct.mean() / v.Abweichung_pct.mean())
    assert round(gesunken) == 83  # Wirkung passt zur erklärten Ursache
    assert round(100 * gv.Verbrauch_kg.sum() / v.Gebucht_kg.sum()) == 92
    assert [(x.Abweichung_pct.abs() > 2).sum() for x in (v, n)] == [30, 3]


def test_kpi_2_und_stratifizierung():
    g = lies("sollgewichte.csv")
    v, n = (g[g.Phase == p] for p in ("vorher", "nachher"))
    assert set(v.Artikel) == set(n.Artikel) and [(x.Ausserhalb == "ja").sum() for x in (v, n)] == [61, 0]
    assert (v[v.Ausserhalb == "ja"].groupby("Werkzeug").size()).to_dict() == {"umgebaut": 60, "unverändert": 1}
    a = v.Abweichung_pct
    anteil = {m: round(100 * ((v.groupby(m).Abweichung_pct.transform("mean") - a.mean()) ** 2).sum() / ((a - a.mean()) ** 2).sum(), 1) for m in ("Maschine", "Schicht", "Werkzeug")}
    assert anteil == {"Maschine": 2.7, "Schicht": 0.9, "Werkzeug": 74.8}
    assert all(f"{w} %" in text("ursachen.md") for w in anteil.values())


@pytest.mark.parametrize("datei,wert", [("messsystem_vorher.csv", 23.2), ("messsystem_nachher.csv", 8.7)])
def test_messsystem(datei, wert):
    d = lies(datei)
    r = msa.gage_rr(d, "Teil", "Person", "Gewicht_g")
    assert round(r["prozent_streuung"]["gage_rr"], 1) == wert and f"{wert} %" in text("messsystem.md")


def test_folien_ohne_maengel(tmp_path):
    r = folien.baue(R / "praesentationen" / "zertifizierung.yaml", tmp_path / "x.pptx")
    assert r["maengel"] == [] and r["folien"] == 24
    p = Presentation(tmp_path / "x.pptx")
    assert all(s.has_notes_slide and s.notes_slide.notes_text_frame.text for s in p.slides)
    assert any("ausgeschaltet" in h for h in r["warnungen"])


def test_beispiele_im_charter_stehen_in_den_daten():
    b, g = lies("bestand.csv").iloc[0], lies("sollgewichte.csv").query("Artikel == 'A062' and Phase == 'vorher'").iloc[0]
    assert (b.Datum, b.System_kg, b.Zaehlung_kg, b.Differenz_kg) == ("05.01.2026", 4162, 3883, 279) and round(100 * 279 / 3883, 1) == 7.2
    assert (g.Soll_g, g.Ist_g) == (30.86, 34.11) and round(100 * (g.Ist_g / g.Soll_g - 1), 1) == 10.5 and round((g.Ist_g - g.Soll_g) * 10, 1) == 32.5


def test_kennzeichnung_steht_ohne_ausdruecklichen_verzicht_auf_den_folien(tmp_path):
    import shutil

    shutil.copytree(R, tmp_path / "p")
    f = tmp_path / "p" / "praesentationen" / "zertifizierung.yaml"
    f.write_text(f.read_text(encoding="utf-8").replace("kennzeichnung: false\n", ""), encoding="utf-8")
    folien.baue(f, tmp_path / "x.pptx")
    assert any("künstliche Daten" in s.text_frame.text for l in Presentation(tmp_path / "x.pptx").slide_layouts for s in l.shapes if s.name == "Fusszeile")


def test_charter_meldet_luecken(tmp_path):
    f = tmp_path / "praesentationen" / "t.yaml"
    f.parent.mkdir()
    (tmp_path / "projekt.yaml").write_text((R / "projekt.yaml").read_text(encoding="utf-8"), encoding="utf-8")
    c = {"art": "charter", "titel": "Der Bestand im System stimmt nicht", "problem": "P", "auftrag": "A", "kpi": [{"titel": "KPI 1", "frage": "F"}], "team": [["Sponsor", "Werkleitung"]]}
    f.write_text(yaml.safe_dump({"format": "abschluss", "titel": "Titel als ganze Aussage", "folien": [c]}, allow_unicode=True), encoding="utf-8")
    m = " ".join(folien.baue(f, tmp_path / "t.pptx")["maengel"])
    assert "zeitplan" in m and "kpi 1: ziel" in m and "frage" not in m.split("ergänzen")[0]


def test_histogramm_kante_liegt_auf_der_toleranz():
    x = np.random.default_rng(3).normal(3, 5, 150)
    k = diagramme._kanten(x, -5, 5)
    for g in (-5, 5):
        assert np.isclose(k, g).any()
    assert k[0] <= x.min() and k[-1] >= x.max() and np.allclose(np.diff(k), k[1] - k[0])
    assert np.isclose(diagramme._kanten(x, osg=4), 4).any()


def test_boxplots_nebeneinander(tmp_path):
    f = tmp_path / "praesentationen" / "t.yaml"
    f.parent.mkdir()
    (tmp_path / "projekt.yaml").write_text((R / "projekt.yaml").read_text(encoding="utf-8"), encoding="utf-8")
    (tmp_path / "s.csv").write_text((R / "sollgewichte.csv").read_text(encoding="utf-8"), encoding="utf-8")

    def baue(gruppe):
        d = {"art": "boxplot", "datei": "s.csv", "wert": "Abweichung_pct", "gruppe": gruppe, "quelle": "Q"}
        f.write_text(yaml.safe_dump({"format": "abschluss", "titel": "Titel als ganze Aussage", "folien": [{"art": "diagramm", "titel": "Das Werkzeug macht den Unterschied", "diagramm": d}]}, allow_unicode=True), encoding="utf-8")
        return folien.baue(f, tmp_path / "t.pptx")

    assert baue(["Schicht", "Werkzeug"])["maengel"] == []
    with pytest.raises(DatenFehler, match="2 bis 4 Merkmale"):
        baue(["Schicht"])
    with pytest.raises(DatenFehler):
        baue(["Schicht", "Gibtsnicht"])


def test_ishikawa_auf_folie_verkleinert_statt_abzubrechen():
    lang = {"A": ["Korrektur ohne jede Suche nach der Ursache"], "B": ["b"], "C": ["c"], "D": ["d"], "E": ["e"], "F": ["f"]}
    fig = diagramme.ishikawa("P", lang, "")
    assert any("Korrektur" in t.get_text() for t in fig.axes[0].texts)
