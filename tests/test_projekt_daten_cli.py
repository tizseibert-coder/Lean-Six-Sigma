import copy

import numpy as np
import pandas as pd
import pytest

from lss import daten, projekt
from lss.__main__ import main
from lss.daten import DatenFehler


@pytest.mark.parametrize("text,soll", [("1'234.5", 1234.5), ("1’234", 1234), ("12,5", 12.5), ("1.234,5", 1234.5), ("1,234.5", 1234.5), ("-0.3", -0.3), (" 7 ", 7), ("1e-3", 0.001)])
def test_zahlenformate(text, soll):
    assert daten._zu_zahl(text) == pytest.approx(soll)


def test_csv_schweizer_excel(tmp_path):
    p = tmp_path / "a.csv"
    p.write_bytes("Prüfer;Wert\nAnna;12,5\nBéa;13,1\n".encode("cp1252"))
    d = daten.lade(p)
    assert list(d.columns) == ["Prüfer", "Wert"] and daten.zahlen(d, "Wert").tolist() == [12.5, 13.1]


def test_text_in_zahlenspalte_ist_ein_fehler(tmp_path):
    p = tmp_path / "a.csv"
    p.write_text("Wert\n1\nca. 3\n")
    with pytest.raises(DatenFehler, match="Zeile 3"):
        daten.zahlen(daten.lade(p), "Wert")


@pytest.fixture
def fertig(tmp_path):
    d = projekt.lade(projekt.neu(tmp_path / "x", 'Rüstzeit: "Presse 3"'))
    d["charter"] |= dict(problem="p", ziel="z", im_umfang="a", nicht_im_umfang="b", sponsor="S", leitung="L", ende="2099-01-01")
    d["kennzahl"] |= dict(name="Rüstzeit", richtung="kleiner", operationale_definition="d")
    d["kennzahl"]["basis"] = dict(wert=40, zeitraum="Q1", n=60, stabil=False, beleg="b")
    d["kennzahl"]["ergebnis"] = dict(wert=20, zeitraum="Q3", n=60, stabil=True, beleg="b")
    d["stakeholder"], d["risiken"] = [{"name": "Team"}], [{"risiko": "r"}]
    d["messsystem"] = dict(art="typ1", ergebnis="gut", beleg="b")
    d["hypothesen"] = [dict(id="H1", status="bestaetigt", beleg="b"), dict(id="H2", status="verworfen", beleg="b")]
    d["loesungen"], d["pilot"] = [dict(id="L1", ursache="H1")], dict(beleg="b")
    d["kontrollplan"] = dict(beleg="b", prozesseigner="P")
    d["nutzen"] = dict(art="kapazitaet", berechnung="r", bestaetigt_chf=0, bestaetigt_durch="F")
    for g in d["gates"].values():
        g["entscheid"] = "bestanden"
    return d


def test_projekt_vollstaendig(fertig):
    assert fertig["name"] == 'Rüstzeit: "Presse 3"'
    r = projekt.pruefe(fertig, "control")
    assert r["bereit"], r["offen"]
    assert projekt.aktuelle_phase(fertig) is None


@pytest.mark.parametrize("aenderung,erwartet", [
    (lambda d: d["charter"].update(sponsor=None), "Sponsor"),
    (lambda d: d["hypothesen"][0].update(status="offen"), "Noch keine Ursache"),
    (lambda d: d["hypothesen"][0].update(beleg=None), "ohne Beleg"),
    (lambda d: d["loesungen"][0].update(ursache="H2"), "nicht bestätigten Ursache"),
    (lambda d: d["loesungen"][0].update(ursache="H9"), "keine erfasste Ursache"),
    (lambda d: d["messsystem"].update(ergebnis="ungenuegend"), "Messsystem ist ungenügend"),
    (lambda d: d["gates"]["measure"].update(entscheid="auflagen"), "measure: Gate"),
    (lambda d: d["nutzen"].update(bestaetigt_durch=None), "bestätigen lassen"),
])
def test_projekt_luecken_werden_gefunden(fertig, aenderung, erwartet):
    d = copy.deepcopy(fertig)
    aenderung(d)
    r = projekt.pruefe(d, "control")
    assert not r["bereit"] and any(erwartet in o for o in r["offen"])


def test_projekt_wird_nicht_ueberschrieben(tmp_path):
    projekt.neu(tmp_path, "a")
    with pytest.raises(DatenFehler, match="besteht bereits"):
        projekt.neu(tmp_path, "b")


@pytest.fixture
def csv(tmp_path):
    rng = np.random.default_rng(1)
    n = 60
    d = pd.DataFrame({"Tag": pd.date_range("2026-01-01", periods=n).strftime("%d.%m.%Y"), "Phase": ["vorher"] * 30 + ["nachher"] * 30, "Zeit": np.r_[rng.normal(40, 4, 30), rng.normal(28, 3, 30)].round(2),
                      "Linie": rng.choice(["A", "B", "C"], n), "Grund": rng.choice(["Suchen", "Warten", "Justieren"], n, p=[.6, .3, .1]), "Fehler": rng.integers(0, 9, n), "Menge": 200,
                      "Teil": np.repeat(np.arange(10), 6), "Prf": np.tile(np.repeat(["x", "y", "z"], 2), 10)})
    p = tmp_path / "d.csv"
    d.sample(frac=1, random_state=1).to_csv(p, sep=";", index=False)
    return p


@pytest.mark.parametrize("args", [
    "ansehen D", "regelkarte D --wert Zeit --zeit Tag --phase Phase --bild B --titel T", "regelkarte D --art p --wert Fehler --umfang Menge --bild B --titel T",
    "regelkarte D --art xbar --wert Zeit --gruppe Teil --bild B --titel T", "faehigkeit D --wert Zeit --osg 60 --zeit Tag --bild B --titel T", "vergleich D --wert Zeit --gruppe Phase --bild B --titel T",
    "vergleich D --wert Zeit --gruppe Linie", "zusammenhang D --zeile Linie --spalte Grund", "pareto D --kategorie Grund --bild B --titel T", "gage D --teil Teil --pruefer Prf --wert Zeit",
    "regression D --y Zeit --x Fehler", "streudiagramm D --x Fehler --y Zeit --bild B --titel T", "attributiv D --teil Teil --pruefer Prf --urteil Linie",
    "auswahl beispiele/ideen.csv", "wertstrom beispiele/ruestzeit/wertstrom.yaml --bild B --titel T", "fmea beispiele/ruestzeit/fmea.csv", "nutzen --unterschied 13.5 --menge 800 --satz 1.5 --art kapazitaet",
    "anteile --k1 50 --n1 1000 --k2 30 --n2 1000", "dpmo --fehler 12 --einheiten 4000", "fallzahl --art mittelwerte --unterschied 2 --s 4", "holm H1=0.01 H2=0.04",
])
def test_befehle_laufen(args, csv, tmp_path, capsys):
    bild = tmp_path / "b.png"
    assert main([{"D": str(csv), "B": str(bild), "T": "Aussage"}.get(a, a) for a in args.split()]) == 0
    assert capsys.readouterr().out
    assert bild.exists() == ("--bild" in args)


def test_zeitspalte_ordnet_richtig(csv, capsys):
    assert main(["regelkarte", str(csv), "--wert", "Zeit", "--phase", "Phase"]) == 2  # ungeordnet: klarer Fehler
    assert "zeitlich ordnen" in capsys.readouterr().err
    assert main(["regelkarte", str(csv), "--wert", "Zeit", "--phase", "Phase", "--zeit", "Tag", "--json"]) == 0


def test_bild_ohne_titel_ist_ein_fehler(csv, tmp_path):
    assert main(["pareto", str(csv), "--kategorie", "Grund", "--bild", str(tmp_path / "x.png")]) == 2


def test_ishikawa_kuerzt_nicht_still(tmp_path):
    from lss import diagramme

    u = {"Mensch": ["a"], "Methode": [("Werkzeug wird während Stillstand geholt", "bestaetigt")], "Material": ["b"], "Umfeld": ["c"]}
    diagramme.speichere(diagramme.ishikawa("P", u, "T"), tmp_path / "i.svg")
    svg = (tmp_path / "i.svg").read_text()
    assert "Stillstand" in svg and "geholt" in svg
    with pytest.raises(DatenFehler, match="kürzer fassen"):
        diagramme.ishikawa("P", {"A": ["sehr " * 40], "B": ["b"]}, "T")
