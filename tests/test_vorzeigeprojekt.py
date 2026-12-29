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


@pytest.mark.parametrize("name,n", [("zertifizierung", 14), ("zertifizierung_anhang", 10)])
def test_folien_ohne_maengel(name, n, tmp_path):
    r = folien.baue(R / "praesentationen" / f"{name}.yaml", tmp_path / "x.pptx")
    assert r["maengel"] == [] and r["folien"] == n
    assert not any("Minuten" in h or "ohne Anhang" in h for h in r["warnungen"])
    p = Presentation(tmp_path / "x.pptx")
    assert all(s.has_notes_slide and s.notes_slide.notes_text_frame.text for s in p.slides)
    assert any("ausgeschaltet" in h for h in r["warnungen"])


def test_messsystem_erklaert_das_schlechte_ergebnis():
    t, m = text("messsystem.md"), lies("messsystem_vergleich.csv")
    for spalte, abstand, spanne in (("Vor der Schulung", 0.22, 0.41), ("Nach der Schulung", 0.05, 0.18)):
        d = m[m[spalte].notna()]
        p = d.groupby("Person").Abweichung_g.mean()
        assert round(p["P1"] - p["P2"], 2) == abstand and f"{abstand:.2f} g" in t
        assert round(d.groupby(["Teil", "Person"]).Gewicht_g.agg(np.ptp).max(), 2) == spanne and f"{spanne:.2f} g" in t
    leicht = lies("sollgewichte.csv").Soll_g.min()
    assert leicht == 4.19 and 0.22 > 0.05 * leicht  # darum musste zuerst das Wägen besser werden
    w = lies("pruefgewicht.csv")
    assert round((w.Anzeige_g - w.Pruefgewicht_g).abs().max(), 2) == 0.02
    z = lies("doppelzaehlung.csv")
    assert z.Unterschied_pct.abs().max() == 0.5 and (z.Person_A_kg.sum(), z.Person_B_kg.sum()) == (3720, 3718)


def test_geschichte_in_define():
    f = yaml.safe_load((R / "praesentationen" / "zertifizierung.yaml").read_text(encoding="utf-8"))["folien"]
    titel = [x.get("titel", "") for x in f]
    lage = [next(i for i, t in enumerate(titel) if s in t) for s in ("Charter v1.0", "(VOC)", "SIPOC", "Charter v2.0", "Gage R&R 8.7", "Ausgangslage", "KPI 1:", "KPI 2:", "Stratifizierung", "Lösung", "Wirkung", "Kontrollen", "Auf einen Blick")]
    assert lage == sorted(lage)
    v1 = {k: v for k, v in f[lage[0]].items() if k != "notiz"}
    assert "gewicht" not in str(v1).lower() and "Vermutung" not in str(v1)  # Ursache und KPI 2 kommen erst mit der Befragung


def test_beispiele_im_charter_stehen_in_den_daten():
    b = lies("bestand.csv").iloc[0]
    assert (b.Datum, b.System_kg, b.Zaehlung_kg, b.Differenz_kg) == ("05.01.2026", 4162, 3883, 279) and round(100 * 279 / 3883, 1) == 7.2
    assert "Rechenbeispiel" in text("kpi.md") and 33 / 30 == 1.1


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


def _mit_folien(tmp_path, folien_, fmt="zertifizierung", **k):
    f = tmp_path / "praesentationen" / "t.yaml"
    f.parent.mkdir(exist_ok=True)
    (tmp_path / "projekt.yaml").write_text((R / "projekt.yaml").read_text(encoding="utf-8"), encoding="utf-8")
    f.write_text(yaml.safe_dump({"format": fmt, "titel": "Titel als ganze Aussage", "folien": folien_, **k}, allow_unicode=True), encoding="utf-8")
    return folien.baue(f, tmp_path / "t.pptx")


def test_jede_phase_hat_deckblatt_und_zusammenfassung(tmp_path):
    inhalt = {"art": "karten", "phase": "measure", "titel": "Das Messsystem ist gut genug", "karten": [{"titel": "A", "text": "a"}, {"titel": "B", "text": "b"}]}
    schluss = {"art": "mitnehmen", "phase": "measure", "titel": "Wir können den Zahlen trauen", "gemacht": ["Messsystem geprüft", "Bestand gezählt"], "merksatz": "Zuerst das Messen prüfen"}
    fehlt = _mit_folien(tmp_path, [inhalt])["maengel"]
    assert any("Deckblatt fehlt" in m for m in fehlt) and any("Zusammenfassung fehlt" in m for m in fehlt)
    assert _mit_folien(tmp_path, [{"art": "phase", "phase": "measure"}, inhalt, schluss])["maengel"] == []
    s = list(Presentation(tmp_path / "t.pptx").slides)
    assert s[1].shapes.title.text_frame.text == "Measure" and s[1].placeholders[1].text_frame.text == "Wie gross ist das Problem?"
    assert any("Weiter mit Analyze" in x.text_frame.text for x in s[3].shapes if x.has_text_frame)
    assert not any("Deckblatt" in m for m in _mit_folien(tmp_path, [inhalt], "abschluss")["maengel"])
    assert _mit_folien(tmp_path, [{**inhalt, "merksatz": "Zuerst das Messen prüfen"}], dauer=15)["maengel"] == []  # kurz: Leiste und Merksatz genügen
    assert any("Zusammenfassung fehlt" in m for m in _mit_folien(tmp_path, [inhalt], dauer=15)["maengel"])
    assert any("Deckblatt fehlt" in m for m in _mit_folien(tmp_path, [{**inhalt, "merksatz": "Zuerst das Messen prüfen"}], dauer=45)["maengel"])
    assert any("merksatz" in m for m in _mit_folien(tmp_path, [{"art": "phase", "phase": "measure"}, inhalt, {**schluss, "merksatz": None}])["maengel"])
    with pytest.raises(DatenFehler, match="phase"):
        _mit_folien(tmp_path, [{"art": "phase", "phase": "messen"}])


def test_dauer_prueft_folienzahl_und_sprechzeit(tmp_path):
    f = {"art": "karten", "phase": "measure", "titel": "Das Messsystem ist gut genug", "karten": [{"titel": "A", "text": "a"}, {"titel": "B", "text": "b"}], "merksatz": "Zuerst das Messen prüfen"}
    assert round(folien.sprechzeit(["wort " * 120, None]), 2) == 1.17
    w = _mit_folien(tmp_path, [{**f, "notiz": "wort " * 120}] * 5, dauer=5)["warnungen"]
    assert any("6 Folien für 5 Minuten" in x for x in w) and any("Sprechnotizen dauern" in x for x in w)


def test_merksatz_und_zwei_diagramme(tmp_path):
    (tmp_path / "s.csv").write_text((R / "sollgewichte.csv").read_text(encoding="utf-8"), encoding="utf-8")
    h = {"titel": "Aussage", "art": "histogramm", "datei": "s.csv", "wert": "Abweichung_pct", "quelle": "Q"}
    f = {"art": "diagramm", "phase": "measure", "titel": "Beide Bilder zeigen dasselbe Problem", "diagramme": [h, h], "merksatz": "Der Fehler ist gross"}
    vorher = folien.OBEN, folien.UNTEN
    assert _mit_folien(tmp_path, [f], dauer=15)["maengel"] == [] and (folien.OBEN, folien.UNTEN) == vorher
    s = Presentation(tmp_path / "t.pptx").slides[1]
    assert len([x for x in s.shapes if x.shape_type == 13]) == 2 and any(x.name == "Zum Mitnehmen" for x in s.shapes)
    with pytest.raises(DatenFehler, match="genau zwei"):
        _mit_folien(tmp_path, [{**f, "diagramme": [h]}], dauer=15)
    assert (folien.OBEN, folien.UNTEN) == vorher
