import pandas as pd
import pytest
from pytest import approx

from lss import auswahl, bewertung, lean, projekt
from lss.daten import DatenFehler, lade


def test_wertstrom_handrechnung():
    d = {"kunde": {"bedarf_pro_tag": 100, "arbeitszeit_min_pro_tag": 400}, "bestand_fertig": 100,
         "schritte": [{"name": "A", "bearbeitungszeit_min": 2, "wertschoepfend_min": 1, "bestand_davor": 200},
                      {"name": "B", "bearbeitungszeit_min": 3, "wertschoepfend_min": 3, "bestand_davor": 50, "ruestzeit_min": 50, "losgroesse": 50, "verfuegbarkeit": 0.8}]}
    r = lean.wertstrom(d)
    assert r["taktzeit_min"] == 4
    assert r["durchlaufzeit_min"] == approx(350 * 4 + 5)  # 350 Stück warten je 4 min
    assert r["durchlaufzeit_tage"] == approx(1405 / 400)
    assert r["schritte"][1]["takt_effektiv_min"] == approx((3 + 1) / 0.8)
    assert r["engpass"] == "B" and "Über der Taktzeit: B" in r["warnungen"][0]
    assert r["wertschoepfend_prozent"] == approx(400 / 1405)
    with pytest.raises(DatenFehler, match="Verfügbarkeit"):
        lean.wertstrom({**d, "schritte": [{"name": "A", "bearbeitungszeit_min": 1, "verfuegbarkeit": 85}]})
    with pytest.raises(DatenFehler, match="bedarf"):
        lean.wertstrom({**d, "kunde": {}})


def test_auswahl():
    r = auswahl.bewerte(lade("beispiele/ideen.csv"))
    assert {x["idee"] for x in r["rangliste"]} == {"Rüstzeit Presse senken", "Ausschuss Lackierung senken"}
    assert set(r["ausgeschlossen"]) == {"Neues ERP einführen", "Stimmung im Team verbessern"}
    assert r["angaben_fehlen"] == {"Lieferzeit Ersatzteile verkürzen": ["sponsor"]}
    assert r["rangliste"][0]["punkte"] == approx((4 * 5 + 3 * 3 + 4 * 4 + 5 * 4 + 4 * 3 + 4 * 2) / 21)


def test_fmea_bedeutung_geht_vor_rpz():
    r = bewertung.fmea(lade("beispiele/ruestzeit/fmea.csv"))
    assert r["risiken"][0]["bedeutung"] == 10 and r["risiken"][0]["massnahme_fehlt"]
    assert r["risiken"][0]["rpz"] < r["risiken"][1]["rpz"]
    assert r["risiken"][-1]["stufe"] == "beobachten"


def test_nutzen():
    r = bewertung.nutzen(13.5, 800, 1.5, "kapazitaet", 11.9, 15.0, kosten=5000, laufend=200)
    assert r["nutzen_pro_jahr_chf"] == approx(16000)
    assert r["bereich_chf"] == [approx(14080), approx(17800)]
    assert r["amortisation_monate"] == approx(3.75)
    with pytest.raises(DatenFehler):
        bewertung.nutzen(-13.5, 800, 1.5, "kapazitaet", -15, -11.9 - 5)


def test_status_nennt_naechsten_schritt(tmp_path):
    d = projekt.lade(projekt.neu(tmp_path, "x"))
    s = projekt.status(d)
    assert s["phase"] == "define" and "lss-define" in s["aussage"]
    d["gates"]["define"]["entscheid"] = "bestanden"
    assert "früherer Phasen" in projekt.status(d)["aussage"]


def test_ishikawa_befehl(tmp_path, capsys):
    from lss.__main__ import main

    f, b = tmp_path / "i.yaml", tmp_path / "i.png"
    f.write_text('problem: P\nursachen:\n  Mensch: ["a"]\n  Methode: [{text: b, status: bestaetigt, beleg: x.md}]\n', encoding="utf-8")
    assert main(["ishikawa", str(f), "--bild", str(b), "--titel", "T"]) == 0 and b.exists()
    f.write_text("problem: P\nursachen:\n  Mensch: [a]\n  Methode: [{text: b, status: bestaetigt}]\n", encoding="utf-8")
    assert main(["ishikawa", str(f), "--bild", str(b), "--titel", "T"]) == 2
    assert "Beleg" in capsys.readouterr().err


def test_gegenprobe_ohne_zeilen(tmp_path, capsys):
    from lss.__main__ import main

    f = tmp_path / "d.csv"
    f.write_text("G;W\nA;1\nA;2\nA;3\nA;99\nB;4\nB;5\nB;7\n")
    assert main(["vergleich", str(f), "--wert", "W", "--gruppe", "G", "--ohne-zeilen", "5"]) == 0
    aus = capsys.readouterr().out
    assert "GEGENPROBE" in aus and "mittelwerte: [2.0," in aus
    assert main(["vergleich", str(f), "--wert", "W", "--gruppe", "G", "--ohne-zeilen", "1"]) == 2
