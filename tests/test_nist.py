"""Vergleich mit veröffentlichten Referenzwerten des NIST (StRD und e-Handbook)."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from pytest import approx

from lss import faehigkeit, fallzahl, hypothesen, regelkarten as rk, regression

REF = Path(__file__).parent / "referenz"


def dat(name):
    zeilen = (REF / name).read_text().splitlines()
    start = max(i for i, z in enumerate(zeilen) if z.startswith("Data:")) + 1
    return np.array([[float(v) for v in z.split()] for z in zeilen[start:] if z.strip() and not z.startswith("-")])


def test_strd_norris():
    d = dat("Norris.dat")
    r = regression.linear(d[:, 0], {"x": d[:, 1]})
    k = r["koeffizienten"]
    assert k["const"]["wert"] == approx(-0.262323073774029, rel=1e-9)
    assert k["x"]["wert"] == approx(1.00211681802045, rel=1e-12)
    assert k["const"]["se"] == approx(0.232818234301152, rel=1e-9)
    assert k["x"]["se"] == approx(0.429796848199937e-3, rel=1e-9)
    assert r["s"] == approx(0.884796396144373, rel=1e-9)
    assert r["r2"] == approx(0.999993745883712, rel=1e-12)
    assert r["f"] == approx(5436385.54079785, rel=1e-8)


def test_strd_longley_stark_abhaengige_einfluesse():
    d = dat("Longley.dat")
    r = regression.linear(d[:, 0], pd.DataFrame(d[:, 1:], columns=[f"x{i}" for i in range(1, 7)]))
    soll = {"const": -3482258.63459582, "x1": 15.0618722713733, "x2": -0.0358191792925910, "x3": -2.02022980381683, "x4": -1.03322686717359, "x5": -0.0511041056535807, "x6": 1829.15146461355}
    for k, v in soll.items():
        assert r["koeffizienten"][k]["wert"] == approx(v, rel=1e-6)
    assert r["s"] == approx(304.854073561965, rel=1e-7)
    assert r["f"] == approx(330.285339234588, rel=1e-6)
    assert any("VIF" in w for w in r["warnungen"])


def test_strd_michelson_kennwerte_und_autokorrelation():
    x = dat("Michelso.dat").ravel()
    r = faehigkeit.analyse(x, 299, 301)
    assert r["mittelwert"] == approx(299.8524, rel=1e-12)
    assert r["s_gesamt"] == approx(0.0790105478190518, rel=1e-9)
    assert any("Autokorrelation" in w for w in r["warnungen"])


def test_handbuch_imr_6322():
    e = rk.imr([49.6, 47.6, 49.9, 51.3, 47.8, 51.2, 52.6, 52.4, 53.6, 52.1])
    k = e.karten[0]
    assert k.mitte[0] == approx(50.81)
    assert e.karten[1].mitte[0] == approx(1.8778, abs=1e-4)
    assert (k.og[0], k.ug[0]) == (approx(55.8041, abs=1e-3), approx(45.8159, abs=1e-3))
    assert e.stabil


def test_handbuch_c_karte_6331():
    c = [16, 14, 28, 16, 12, 20, 10, 12, 10, 17, 19, 17, 14, 16, 15, 13, 14, 16, 11, 20, 11, 19, 16, 31, 13]
    e = rk.attribut(c, art="c", laney=False)
    k = e.karten[0]
    assert (k.mitte[0], k.og[0], k.ug[0]) == (approx(16), approx(28), approx(4))
    assert k.signale[1] == [23]  # Scheibe 24 mit 31 Fehlern


def test_handbuch_cpk_616():
    assert faehigkeit.indizes(16, 2, 8, 20) == (approx(1.0), approx(0.6667, abs=1e-4))


def test_handbuch_anova_7433():
    g = {"1": [6.9, 5.4, 5.8, 4.6, 4.0], "2": [8.3, 6.8, 7.8, 9.2, 6.5], "3": [8.0, 10.5, 8.1, 6.9, 9.3]}
    r = hypothesen.mehrere_gruppen(g)
    assert r["verfahren"] == "ANOVA"
    assert r["f"] == approx(9.59, abs=0.005)
    assert r["ss"] == [approx(27.897, abs=1e-3), approx(17.452, abs=1e-3)]


def test_handbuch_welch_731():
    alt = [32, 37, 35, 28, 41, 44, 35, 31, 34, 38, 42]
    neu = [36, 31, 30, 31, 34, 36, 29, 32, 31]
    r = hypothesen.zwei_gruppen(alt, neu)
    assert r["mittelwerte"] == [approx(36.0909, abs=1e-4), approx(32.2222, abs=1e-4)]
    assert r["s"] == [approx(4.9082, abs=1e-4), approx(2.5386, abs=1e-4)]
    assert -r["t"] == approx((36.0909 - 32.2222) / np.sqrt(4.9082**2 / 11 + 2.5386**2 / 9), abs=1e-3)


def test_handbuch_fallzahl_7242():
    assert fallzahl.anteil_gegen_soll(0.10, 0.20, power=0.90) == pytest.approx(102, abs=1)
