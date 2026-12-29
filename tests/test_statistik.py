"""Handrechnungen, Gegenproben mit unabhängiger Software und Simulationen."""
import numpy as np
import pandas as pd
import pytest
from pytest import approx
from scipy import integrate, stats

from lss import faehigkeit as f, fallzahl, hypothesen as h, msa, regelkarten as rk, regression
from lss.daten import DatenFehler


def test_d2_konstanten():
    for n, d2 in rk.D2.items():
        v = integrate.quad(lambda x: 1 - stats.norm.cdf(x) ** n - stats.norm.sf(x) ** n, -10, 10)[0]
        assert d2 == approx(v, abs=6e-4)


def test_c4():
    assert rk.c4(5) == approx(0.9400, abs=1e-4)
    assert rk.c4(10) == approx(0.9727, abs=1e-4)


def test_xbar_r_grenzen_mit_tabellenfaktoren():
    x = np.random.default_rng(3).normal(10, 1, (25, 5))
    e = rk.xbar(x.ravel(), np.repeat(np.arange(25), 5))
    r = np.ptp(x, axis=1).mean()
    a, b = e.karten
    assert e.art == "X̄-R"
    assert a.og[0] == approx(x.mean() + 0.577 * r, abs=2e-3)  # A2
    assert b.og[0] == approx(2.114 * r, abs=2e-3)  # D4
    assert b.ug[0] == 0


def test_xbar_s_grenzen_mit_tabellenfaktoren():
    x = np.random.default_rng(3).normal(10, 1, (25, 10))
    e = rk.xbar(x.ravel(), np.repeat(np.arange(25), 10))
    s = x.std(axis=1, ddof=1).mean()
    assert e.karten[0].og[0] == approx(x.mean() + 0.975 * s, abs=1e-3)  # A3
    assert e.karten[1].og[0] == approx(1.716 * s, abs=1e-3)  # B4
    assert e.karten[1].ug[0] == approx(0.284 * s, abs=1e-3)  # B3


def test_p_karte_variabler_umfang():
    e = rk.attribut([5, 10, 6, 9], [100, 200, 100, 200], "p")
    k = e.karten[0]
    assert k.mitte[0] == approx(0.05)
    assert k.og[1] == approx(0.05 + 3 * np.sqrt(0.05 * 0.95 / 200))
    assert k.ug[0] == 0


def test_laney_verhindert_fehlalarme_bei_grossen_mengen():
    rng = np.random.default_rng(8)
    n = np.full(40, 50000)
    k = rng.binomial(n, np.clip(rng.normal(0.05, 0.004, 40), 0, 1))
    assert not rk.attribut(k, n, "p", laney=False).stabil
    auto = rk.attribut(k, n, "p")
    assert auto.art == "p′" and auto.karten[0].signale[1] == []
    rein = rk.attribut(rng.binomial(500, 0.05, 40), np.full(40, 500), "p")
    assert rein.art == "p"


@pytest.mark.parametrize("regel,z,punkt", [
    (1, [0, 3.1, 0], 1), (2, [0.1] * 9, 8), (3, [0, .1, .2, .3, .4, .5], 5), (5, [2.1, 0, 2.2], 2), (6, [1.1, 1.2, 0, 1.3, 1.4], 4),
])
def test_regeln(regel, z, punkt):
    assert rk.pruefe_regeln(np.array(z), (regel,))[regel] == [punkt]
    assert rk.pruefe_regeln(-np.array(z), (regel,))[regel] == [punkt]


def test_regeln_schlagen_knapp_darunter_nicht_an():
    assert rk.pruefe_regeln(np.array([0.1] * 8), (2,))[2] == []
    assert rk.pruefe_regeln(np.array([0, .1, .2, .3, .4]), (3,))[3] == []
    assert rk.pruefe_regeln(np.array([2.1, 0, -2.2]), (5,))[5] == []


def test_phasen_haben_eigene_grenzen_und_keine_uebergreifenden_signale():
    rng = np.random.default_rng(1)
    x = np.r_[rng.normal(20, 1, 25), rng.normal(10, 1, 25)]
    assert not rk.imr(x).stabil
    e = rk.imr(x, ["vorher"] * 25 + ["nachher"] * 25)
    assert len(e.karten[0].signalpunkte()) < len(rk.imr(x).karten[0].signalpunkte())
    assert 25 not in e.karten[1].signalpunkte() and np.isnan(e.karten[1].punkte[25])  # Sprung zwischen Phasen zählt nicht
    assert e.karten[0].mitte[0] > 19 and e.karten[0].mitte[-1] < 11
    with pytest.raises(DatenFehler):
        rk.imr(x, ["a", "b"] * 25)


def test_fehlalarm_und_entdeckung():
    """Das Urteil darf stabile Prozesse nicht reihenweise sperren und muss Verschiebungen finden."""
    rng = np.random.default_rng(0)
    falsch = np.mean([not rk.imr(rng.normal(0, 1, 50)).stabil for _ in range(1500)])
    entdeckt = np.mean([not rk.imr(np.r_[rng.normal(0, 1, 25), rng.normal(1.5, 1, 25)]).stabil for _ in range(600)])
    streuung = np.mean([not rk.imr(np.r_[rng.normal(0, 1, 40), rng.normal(0, 4, 40)]).stabil for _ in range(300)])
    assert falsch < 0.20
    assert entdeckt > 0.70
    assert streuung > 0.95


def test_geklaerte_signale_geben_cpk_mit_vermerk():
    x = np.random.default_rng(2).normal(10, 1, 60)
    x[30] = 15.5
    assert f.analyse(x, 0, 20)["cpk"] is None
    r = f.analyse(x, 0, 20, signale_geklaert="Messfehler, Beleg Protokoll 12")
    assert r["cpk"] > 0 and any("Protokoll 12" in w for w in r["warnungen"])


def test_instabil_gibt_kein_cpk():
    rng = np.random.default_rng(2)
    r = f.analyse(np.r_[rng.normal(10, 1, 40), rng.normal(16, 1, 40)], 0, 30)
    assert r["stabil"] is False and r["cp"] is None and r["cpk"] is None and r["erwartet_ppm"] is None
    assert "stabilisieren" in r["aussage"]


def test_faehigkeit_urteil_nutzt_vertrauensbereich():
    q = stats.norm.ppf((np.arange(1, 61) - 0.5) / 60)
    x = next(y for y in (np.random.default_rng(i).permutation(q) for i in range(50)) if rk.imr(y).stabil)
    r = f.analyse(x, -4.2, 4.2)
    assert r["stabil"] and r["normal"]
    assert "Nicht entscheidbar" in r["aussage"]
    assert "Nicht fähig" in f.analyse(x, -2, 2)["aussage"]
    assert "Fähig" in f.analyse(x, -9, 9)["aussage"]


def test_schiefe_daten_ohne_cpk_urteil():
    x = np.random.default_rng(11).lognormal(0, 0.8, 300)
    r = f.analyse(x, None, 6)
    assert not r["normal"] and r["cp"] is None and r["cnpk"] > 0
    assert "Fähig:" not in r["aussage"]


@pytest.mark.parametrize("ueber_mr", [True, False])
def test_cpk_bereich_ueberdeckt_rund_95_prozent(ueber_mr):
    """4000 simulierte Studien: Der wahre Wert liegt in rund 95 % der Bereiche."""
    rng, n, wahr = np.random.default_rng(4), 50, 4 / 3
    x = rng.normal(0, 1, (4000, n))
    s = np.abs(np.diff(x, axis=1)).mean(1) / 1.128 if ueber_mr else x.std(1, ddof=1)
    m = x.mean(1)
    cpk = np.minimum(4 - m, 4 + m) / (3 * s)
    fg = 0.62 * (n - 1) if ueber_mr else n - 1
    gr = np.array([f.index_grenzen(c, n, fg) for c in cpk])
    assert 0.92 < ((gr[:, 0] <= wahr) & (wahr <= gr[:, 1])).mean() < 0.98


def test_dpmo_und_sigma():
    assert f.dpmo(5, 100, 10) == 5000
    assert f.sigma_niveau(3.4) == approx(6.0, abs=0.001)
    assert f.sigma_niveau(66807.2) == approx(3.0, abs=1e-4)
    assert f.sigma_niveau(66807.2, 0) == approx(1.5, abs=1e-4)
    with pytest.raises(DatenFehler):
        f.sigma_niveau(0)


def test_clopper_pearson():
    assert f.anteil_grenzen(0, 100)[1] == approx(1 - 0.025 ** (1 / 100))
    assert f.anteil_grenzen(10, 100) == (approx(0.0490, abs=1e-4), approx(0.1762, abs=1e-4))


def _studie(rng, teile=10, prfr=3, r=3, st=2.0, sp=0.3, stp=0.0, se=0.4):
    t, p = rng.normal(0, st, teile), rng.normal(0, sp, prfr)
    tp = rng.normal(0, stp, (teile, prfr)) if stp else np.zeros((teile, prfr))
    return pd.DataFrame([(i, j, 50 + t[i] + p[j] + tp[i, j] + rng.normal(0, se)) for i in range(teile) for j in range(prfr) for _ in range(r)], columns=["t", "p", "w"])


def test_gage_anova_stimmt_mit_statsmodels():
    import statsmodels.formula.api as smf
    from statsmodels.stats.anova import anova_lm

    d = _studie(np.random.default_rng(1), stp=0.6)
    r = msa.gage_rr(d, "t", "p", "w")
    a = anova_lm(smf.ols("w ~ C(t)*C(p)", d).fit())
    ms = a["mean_sq"]
    assert r["wechselwirkung_beruecksichtigt"]
    assert r["wechselwirkung_p"] == approx(a.loc["C(t):C(p)", "PR(>F)"])
    assert r["varianz"]["wiederholbarkeit"] == approx(ms["Residual"])
    assert r["varianz"]["teile"] == approx((ms["C(t)"] - ms["C(t):C(p)"]) / 9)


def test_gage_trifft_wahre_varianzen_im_mittel():
    rng = np.random.default_rng(2)
    v = [msa.gage_rr(_studie(rng, prfr=6), "t", "p", "w")["varianz"] for _ in range(300)]
    assert np.mean([x["teile"] for x in v]) == approx(4.0, rel=0.08)
    assert np.mean([x["wiederholbarkeit"] for x in v]) == approx(0.16, rel=0.05)
    assert np.mean([x["vergleichbarkeit"] for x in v]) == approx(0.09, rel=0.15)


def test_gage_prozente_und_fehler():
    d = _studie(np.random.default_rng(1))
    r = msa.gage_rr(d, "t", "p", "w", toleranz=10)
    s = r["prozent_streuung"]
    assert s["gage_rr"] ** 2 + s["teile"] ** 2 == approx(100**2)
    assert r["prozent_varianz_gage_rr"] == approx(s["gage_rr"] ** 2 / 100)
    with pytest.raises(DatenFehler, match="ausgewogen"):
        msa.gage_rr(d.iloc[1:], "t", "p", "w")


def test_kappa_und_attributiv():
    a = ["ja"] * 25 + ["nein"] * 25
    b = ["ja"] * 20 + ["nein"] * 5 + ["ja"] * 10 + ["nein"] * 15
    assert msa.cohen_kappa(a, b) == approx(0.4)
    d = pd.DataFrame([(t, p, "ok" if t % 2 else "nok", "ok" if t % 2 else "nok") for t in range(30) for p in "AB" for _ in range(2)], columns=["t", "p", "u", "r"])
    assert msa.attributiv(d, "t", "p", "u", "r")["kleinstes_kappa"] == 1
    d.loc[(d.p == "B") & (d.t < 12), "u"] = "ok"
    r = msa.attributiv(d, "t", "p", "u", "r")
    assert r["je_pruefer"]["A"]["kappa_referenz"] == 1 and "ungenügend" in r["aussage"]


def test_typ1():
    x = np.array([9.99, 10.01] * 15)
    r = msa.typ1(x, 10, 1)
    s = x.std(ddof=1)
    assert r["cg"] == approx(0.2 / (6 * s)) and r["cgk"] == approx(0.1 / (3 * s))
    assert "nicht geeignet" in msa.typ1(x + 0.09, 10, 1)["aussage"]


def test_ungleiche_streuung_fuehrt_zu_welch():
    rng = np.random.default_rng(6)
    r = h.mehrere_gruppen({"a": rng.normal(0, 1, 40), "b": rng.normal(0, 5, 40), "c": rng.normal(4, 1, 40)})
    assert r["verfahren"] == "Welch-ANOVA" and r["p"] < 0.05
    c = next(p for p in r["paare"] if p["paar"] == "c − a")
    assert c["bereich"][0] < 4 < c["bereich"][1]


def test_tukey_richtung():
    r = h.mehrere_gruppen({"a": [1, 2, 3, 2], "b": [5, 6, 7, 6], "c": [1, 2, 3, 2.5]})
    p = r["paare"][0]
    assert p["paar"] == "b − a" and p["differenz"] == approx(4) and p["bereich"][0] < 4 < p["bereich"][1]


def test_sollwert_handrechnung():
    """Mittelwert 12, s = Wurzel(10/4), t = 2 / (s / Wurzel(5)) = 2.828; Tabellenwert t(4; 0.975) = 2.776."""
    x = [10, 12, 11, 13, 14]
    r = h.sollwert(x, 10)
    assert r["t"] == approx(2.8284, abs=1e-4) and r["p"] == approx(0.0474, abs=1e-4)
    assert r["mittelwert_95"] == (approx(12 - 2.776 * 0.70711, abs=1e-3), approx(12 + 2.776 * 0.70711, abs=1e-3))
    assert "Keine Abweichung" in h.sollwert(x, 12)["aussage"]
    with pytest.raises(DatenFehler):
        h.sollwert([5, 5, 5], 4)


def test_gepaart_und_richtung():
    r = h.gepaart([10, 12, 11, 13, 12], [8, 9, 10, 10, 11])
    assert r["differenz"] == approx(-2.0) and r["differenz_95"][1] < 0


def test_anteile_und_fisher():
    r = h.zwei_anteile(50, 1000, 30, 1000)
    assert r["verfahren"] == "2-Anteile-Test" and r["differenz"] == approx(-0.02)
    p = 0.04
    assert r["p"] == approx(2 * stats.norm.sf(0.02 / np.sqrt(p * (1 - p) * 2 / 1000)))
    assert r["differenz_95"][0] < -0.02 < r["differenz_95"][1]
    # NIST e-Handbook 7.3.3: einseitig 0.3106 für die Tafel 2/5, 3/2
    assert stats.fisher_exact([[2, 5], [3, 2]], alternative="less")[1] == approx(0.3106, abs=1e-4)
    assert "Fisher" in h.zwei_anteile(2, 7, 3, 5)["verfahren"]


def test_chi_quadrat_handrechnung():
    r = h.kreuztabelle(pd.DataFrame([[20, 30], [30, 20]], index=["f", "s"], columns=["ok", "nok"]))
    assert r["chi2"] == approx(4.0) and r["cramers_v"] == approx(0.2)


def test_holm():
    r = h.korrigiere({"H1": 0.01, "H2": 0.04, "H3": 0.03})
    assert [r[k]["p_korrigiert"] for k in ("H1", "H2", "H3")] == [approx(0.03), approx(0.06), approx(0.06)]


def test_fallzahlen_und_trennschaerfe():
    assert [fallzahl.mittelwerte(d, 1) for d in (1, 0.5, 0.25)] == [17, 64, 253]
    assert (fallzahl.anteile(0.1, 0.05), fallzahl.anteile(0.05, 0.03)) == (435, 1506)
    assert fallzahl.schaetzung(0.05, anteil=0.5) == 385
    rng = np.random.default_rng(0)
    p = stats.ttest_ind(rng.normal(0, 1, (4000, 64)), rng.normal(0.5, 1, (4000, 64)), axis=1).pvalue
    assert (p < 0.05).mean() == approx(0.80, abs=0.025)


def test_logistisch():
    rng = np.random.default_rng(1)
    x = rng.normal(0, 1, 2000)
    y = rng.random(2000) < 1 / (1 + np.exp(-(-0.5 + 1.0 * x)))
    r = regression.logistisch(y, {"x": x})
    assert r["koeffizienten"]["x"]["wert"] == approx(1.0, abs=0.15)
    with pytest.raises(DatenFehler, match="trennt"):
        regression.logistisch(x > 0, {"x": x})


def test_regression_lehnt_exakte_abhaengigkeit_ab():
    x = np.arange(20.0)
    with pytest.raises(DatenFehler, match="abhängig"):
        regression.linear(x**2, {"a": x, "b": 2 * x + 1})


@pytest.mark.parametrize("ruf", [
    lambda: rk.imr([1, 2, np.nan, 4]), lambda: rk.imr([5] * 10), lambda: rk.attribut([3, 4, 5], [2, 9, 9], "p"), lambda: f.indizes(1, 1, None, None),
    lambda: f.indizes(1, 1, 5, 2), lambda: h.zwei_gruppen([1, 1, 1], [2, 2, 2]), lambda: h.zwei_anteile(5, 3, 1, 9), lambda: fallzahl.mittelwerte(0, 1),
])
def test_ungueltige_eingaben(ruf):
    with pytest.raises(DatenFehler):
        ruf()
