"""Hypothesentests. Immer mit Effektgrösse und Vertrauensbereich."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.diagnostic import normal_ad
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.oneway import anova_oneway
from statsmodels.stats.proportion import confint_proportions_2indep, proportions_ztest

from .daten import DatenFehler, reihe


def _p(p: float) -> str:
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def _form(x, name):
    """Auffälligkeiten der Verteilung; Entscheidungshilfe, kein Automatismus."""
    aus = []
    q1, q3 = np.quantile(x, [0.25, 0.75])
    extrem = int(((x < q1 - 3 * (q3 - q1)) | (x > q3 + 3 * (q3 - q1))).sum())
    if extrem:
        aus.append(f"{name}: {extrem} extreme(r) Wert(e). Ursache klären, nicht einfach löschen.")
    if 8 <= len(x) < 30 and normal_ad(x)[1] < 0.05:
        aus.append(f"{name}: kleine Stichprobe und nicht normalverteilt. Rangtest beachten.")
    if len(x) < 8:
        aus.append(f"{name}: nur {len(x)} Werte. Verteilung nicht beurteilbar.")
    return aus


def zwei_gruppen(a, b, name_a="A", name_b="B", alpha=0.05) -> dict:
    """Welch-t-Test für den Unterschied b − a, dazu Rangtest und Vergleich der Streuung."""
    a, b = reihe(a, name_a, 3), reihe(b, name_b, 3)
    if a.std() == 0 and b.std() == 0:
        raise DatenFehler("Beide Gruppen haben keine Streuung.")
    r = stats.ttest_ind(b, a, equal_var=False)
    ci = r.confidence_interval(1 - alpha)
    na, nb = len(a), len(b)
    s = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
    g = (b.mean() - a.mean()) / s * (1 - 3 / (4 * (na + nb) - 9))
    mw = stats.mannwhitneyu(b, a, alternative="two-sided")
    lev = stats.levene(a, b, center="median")
    warn = _form(a, name_a) + _form(b, name_b)
    sig = r.pvalue < alpha
    if sig != (mw.pvalue < alpha):
        warn.append(f"t-Test und Rangtest kommen zu verschiedenen Ergebnissen ({_p(r.pvalue)} gegen {_p(mw.pvalue)}). Daten ansehen, bevor entschieden wird.")
    d = float(b.mean() - a.mean())
    aussage = (f"Unterschied {name_b} − {name_a}: {d:.4g} (95 %: {ci.low:.4g} bis {ci.high:.4g}), {_p(r.pvalue)}. "
               + ("Unterschied nachgewiesen." if sig else "Kein Unterschied nachgewiesen. Das beweist nicht, dass es keinen gibt; der Bereich zeigt, was noch möglich ist."))
    return {"verfahren": "Welch-t-Test", "n": [na, nb], "mittelwerte": [float(a.mean()), float(b.mean())], "s": [float(a.std(ddof=1)), float(b.std(ddof=1))],
            "differenz": d, "differenz_95": (float(ci.low), float(ci.high)), "t": float(r.statistic), "fg": float(r.df), "p": float(r.pvalue),
            "effekt_g": float(g), "rangtest_p": float(mw.pvalue), "streuung_p": float(lev.pvalue), "aussage": aussage, "warnungen": warn}


def sollwert(werte, soll: float, name="Wert", alpha=0.05) -> dict:
    """Mittelwert einer Stichprobe mit einem festen Sollwert vergleichen."""
    x = reihe(werte, name, 3)
    if x.std() == 0:
        raise DatenFehler("Alle Werte sind gleich; Test nicht möglich.")
    r = stats.ttest_1samp(x, soll)
    ci = r.confidence_interval(1 - alpha)
    text = "Abweichung vom Sollwert nachgewiesen." if r.pvalue < alpha else "Keine Abweichung nachgewiesen; dass der Sollwert genau erreicht ist, zeigt der Test nicht."
    return {"verfahren": "t-Test für eine Stichprobe", "n": len(x), "mittelwert": float(x.mean()), "s": float(x.std(ddof=1)), "sollwert": float(soll),
            "mittelwert_95": (float(ci.low), float(ci.high)), "t": float(r.statistic), "p": float(r.pvalue),
            "aussage": f"Mittelwert {x.mean():.4g} (95 %: {ci.low:.4g} bis {ci.high:.4g}), Sollwert {soll:g}, {_p(r.pvalue)}. {text}",
            "warnungen": _form(x, name) + ["Der Test betrifft den Mittelwert. Ob einzelne Teile in der Toleranz liegen, zeigt die Prozessfähigkeit."]}


def gepaart(vorher, nachher, alpha=0.05) -> dict:
    """Vorher/nachher an denselben Teilen oder Personen."""
    v, n = reihe(vorher, "vorher", 3), reihe(nachher, "nachher", 3)
    if len(v) != len(n):
        raise DatenFehler("Gepaarte Daten müssen gleich lang sein.")
    d = n - v
    if d.std() == 0:
        raise DatenFehler("Alle Differenzen sind gleich; Test nicht möglich.")
    r = stats.ttest_1samp(d, 0)
    ci = r.confidence_interval(1 - alpha)
    w = stats.wilcoxon(d)
    return {"verfahren": "Gepaarter t-Test", "n": len(d), "differenz": float(d.mean()), "differenz_95": (float(ci.low), float(ci.high)),
            "t": float(r.statistic), "p": float(r.pvalue), "rangtest_p": float(w.pvalue), "effekt_d": float(d.mean() / d.std(ddof=1)),
            "aussage": f"Mittlere Änderung {d.mean():.4g} (95 %: {ci.low:.4g} bis {ci.high:.4g}), {_p(r.pvalue)}. " + ("Änderung nachgewiesen." if r.pvalue < alpha else "Keine Änderung nachgewiesen."),
            "warnungen": _form(d, "Differenzen")}


def mehrere_gruppen(gruppen: dict[str, np.ndarray], alpha=0.05) -> dict:
    """ANOVA; bei ungleicher Streuung zählt die Welch-ANOVA."""
    if len(gruppen) < 3:
        raise DatenFehler("Mindestens 3 Gruppen; für 2 Gruppen zwei_gruppen verwenden.")
    namen = [str(k) for k in gruppen]
    g = [reihe(v, k, 3) for k, v in zip(namen, gruppen.values())]
    f = stats.f_oneway(*g)
    lev = stats.levene(*g, center="median")
    ungleich = lev.pvalue < alpha
    if ungleich and any(x.std() == 0 for x in g):
        raise DatenFehler("Eine Gruppe hat keine Streuung. Daten prüfen.")
    welch = anova_oneway(g, use_var="unequal", welch_correction=True) if all(x.std() > 0 for x in g) else None
    kw = stats.kruskal(*g)
    alle = np.concatenate(g)
    ss_z = sum(len(x) * (x.mean() - alle.mean()) ** 2 for x in g)
    ss_i = sum(((x - x.mean()) ** 2).sum() for x in g)
    fg_z, fg_i = len(g) - 1, len(alle) - len(g)
    omega = max(0.0, (ss_z - fg_z * ss_i / fg_i) / (ss_z + ss_i + ss_i / fg_i))
    p = float(welch.pvalue) if ungleich else float(f.pvalue)
    paare = []
    # Paarvergleiche: Tukey bei gleicher Streuung, sonst Welch-Tests mit Holm-Korrektur
    if ungleich:
        idx = [(i, j) for i in range(len(g)) for j in range(i + 1, len(g))]
        t = [stats.ttest_ind(g[j], g[i], equal_var=False) for i, j in idx]
        pk = multipletests([x.pvalue for x in t], method="holm")[1]
        for (i, j), x, q in zip(idx, t, pk):
            c = x.confidence_interval(1 - alpha / len(idx))
            paare.append({"paar": f"{namen[j]} − {namen[i]}", "differenz": float(g[j].mean() - g[i].mean()), "bereich": (float(c.low), float(c.high)), "p": float(q)})
    else:
        tk = stats.tukey_hsd(*g)
        c = tk.confidence_interval(1 - alpha)
        for i in range(len(g)):
            for j in range(i + 1, len(g)):
                paare.append({"paar": f"{namen[j]} − {namen[i]}", "differenz": float(tk.statistic[j, i]), "bereich": (float(c.low[j, i]), float(c.high[j, i])), "p": float(tk.pvalue[j, i])})
    warn = [w for k, x in zip(namen, g) for w in _form(x, k)]
    if ungleich:
        warn.append(f"Streuungen sind verschieden (Levene {_p(lev.pvalue)}): Welch-ANOVA verwendet. Verschiedene Streuung ist oft selbst ein Hinweis auf die Ursache.")
    if (p < alpha) != (kw.pvalue < alpha):
        warn.append(f"ANOVA und Kruskal-Wallis kommen zu verschiedenen Ergebnissen (Kruskal-Wallis {_p(kw.pvalue)}).")
    sig = [x["paar"] for x in paare if x["p"] < alpha]
    text = f"Gruppe erklärt rund {100 * omega:.0f} % der Streuung, {_p(p)}. "
    text += ("Verschieden: " + ", ".join(sig) + ".") if p < alpha and sig else ("Mindestens eine Gruppe weicht ab, kein einzelnes Paar ist gesichert." if p < alpha else "Kein Unterschied nachgewiesen.")
    return {"verfahren": "Welch-ANOVA" if ungleich else "ANOVA", "n": [len(x) for x in g], "mittelwerte": {k: float(x.mean()) for k, x in zip(namen, g)},
            "f": float(welch.statistic if ungleich else f.statistic), "p": p, "omega2": float(omega), "ss": [float(ss_z), float(ss_i)], "levene_p": float(lev.pvalue),
            "kruskal_p": float(kw.pvalue), "paare": paare, "aussage": text, "warnungen": warn}


def zwei_anteile(k1: int, n1: int, k2: int, n2: int, name_1="A", name_2="B", alpha=0.05) -> dict:
    """Fehleranteile vergleichen, Unterschied 2 − 1 mit Newcombe-Bereich."""
    for k, n in ((k1, n1), (k2, n2)):
        if n <= 0 or not 0 <= k <= n:
            raise DatenFehler("Anzahl muss zwischen 0 und dem Umfang liegen.")
    p1, p2 = k1 / n1, k2 / n2
    q = (k1 + k2) / (n1 + n2)
    klein = min(n1, n2) * min(q, 1 - q) < 5
    if klein:
        p, verf = float(stats.fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])[1]), "Exakter Test nach Fisher"
    else:
        p, verf = float(proportions_ztest([k2, k1], [n2, n1])[1]), "2-Anteile-Test"
    u, o = confint_proportions_2indep(k2, n2, k1, n1, compare="diff", method="newcomb", alpha=alpha)
    warn = ["Wenige Ereignisse: exakter Test verwendet, Ergebnis reagiert empfindlich auf einzelne Fälle."] if klein else []
    return {"verfahren": verf, "anteile": [p1, p2], "differenz": p2 - p1, "differenz_95": (float(u), float(o)), "p": p,
            "aussage": f"{name_1} {100 * p1:.2f} %, {name_2} {100 * p2:.2f} %, Unterschied {100 * (p2 - p1):+.2f} Prozentpunkte (95 %: {100 * u:+.2f} bis {100 * o:+.2f}), {_p(p)}. "
                       + ("Unterschied nachgewiesen." if p < alpha else "Kein Unterschied nachgewiesen."), "warnungen": warn}


def kreuztabelle(tabelle: pd.DataFrame, alpha=0.05) -> dict:
    """Chi-Quadrat-Test auf Zusammenhang zweier Kategorien."""
    t = np.asarray(tabelle, dtype=float)
    if t.ndim != 2 or min(t.shape) < 2:
        raise DatenFehler("Mindestens 2 × 2 Kategorien nötig.")
    if (t < 0).any() or (t.sum(0) == 0).any() or (t.sum(1) == 0).any():
        raise DatenFehler("Leere Zeilen oder Spalten sowie negative Anzahlen sind nicht erlaubt.")
    chi, p, fg, erw = stats.chi2_contingency(t, correction=False)
    v = float(np.sqrt(chi / (t.sum() * (min(t.shape) - 1))))
    warn = []
    if (erw < 5).mean() > 0.2 or erw.min() < 1:
        warn.append("Zu kleine erwartete Häufigkeiten: Kategorien zusammenfassen oder mehr Daten erfassen.")
        if t.shape == (2, 2):
            p = float(stats.fisher_exact(t)[1])
            warn.append("p-Wert stammt vom exakten Test nach Fisher.")
    res = (t - erw) / np.sqrt(erw * (1 - t.sum(1, keepdims=True) / t.sum()) * (1 - t.sum(0, keepdims=True) / t.sum()))
    i, j = np.unravel_index(np.abs(res).argmax(), res.shape)
    df = pd.DataFrame(tabelle)
    return {"verfahren": "Chi-Quadrat-Test", "chi2": float(chi), "fg": int(fg), "p": float(p), "cramers_v": v, "residuen": res.round(2).tolist(),
            "aussage": f"{_p(p)}, Stärke V = {v:.2f}. " + (f"Zusammenhang nachgewiesen, am auffälligsten: {df.index[i]} / {df.columns[j]} ({'mehr' if res[i, j] > 0 else 'weniger'} als erwartet)." if p < alpha else "Kein Zusammenhang nachgewiesen."),
            "warnungen": warn}


def korrigiere(p_werte: dict[str, float], alpha=0.05) -> dict:
    """Mehrere Hypothesen: Holm-Korrektur."""
    if not p_werte:
        raise DatenFehler("Keine p-Werte übergeben.")
    ok, pk, *_ = multipletests(list(p_werte.values()), alpha=alpha, method="holm")
    return {k: {"p": float(p), "p_korrigiert": float(q), "nachgewiesen": bool(o)} for (k, p), q, o in zip(p_werte.items(), pk, ok)}
