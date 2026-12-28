"""Messsystemanalyse: Typ 1, Gage R&R (gekreuzt, ANOVA) und attributiv."""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
from scipy import stats

from .daten import DatenFehler, reihe


def typ1(werte, referenz: float, toleranz: float, anteil: float = 0.2, minimum: float = 1.33) -> dict:
    """Cg und Cgk an einem Referenzteil. anteil = genutzter Toleranzanteil (üblich 20 %)."""
    x = reihe(werte, minimum=10)
    if toleranz <= 0:
        raise DatenFehler("Toleranz muss grösser als 0 sein.")
    s, bias = float(x.std(ddof=1)), float(x.mean() - referenz)
    if s == 0:
        raise DatenFehler("Alle Messwerte sind gleich. Auflösung des Messmittels prüfen.")
    cg, cgk = anteil * toleranz / (6 * s), (anteil / 2 * toleranz - abs(bias)) / (3 * s)
    p = float(stats.ttest_1samp(x, referenz).pvalue)
    warn = [] if len(x) >= 25 else [f"Nur {len(x)} Wiederholungen; üblich sind 25 bis 50."]
    if p < 0.05:
        warn.append(f"Systematische Abweichung {bias:.4g} (95 % sicher ungleich 0). Kalibrierung prüfen.")
    ok = cg >= minimum and cgk >= minimum
    return {"n": len(x), "abweichung": bias, "s": s, "cg": float(cg), "cgk": float(cgk), "abweichung_p": p,
            "aussage": f"Messmittel {'geeignet' if ok else 'nicht geeignet'}: Cg {cg:.2f}, Cgk {cgk:.2f}, verlangt {minimum}.", "warnungen": warn}


def gage_rr(df: pd.DataFrame, teil: str, pruefer: str, wert: str, toleranz: float | None = None, alpha_wechsel: float = 0.25) -> dict:
    """Gekreuzte Gage-R&R-Studie nach der ANOVA-Methode mit zufälligen Effekten."""
    d = df[[teil, pruefer, wert]].copy()
    if d.isna().any().any():
        raise DatenFehler("Fehlende Werte in der MSA. Messungen nachholen.")
    anz = d.groupby([teil, pruefer]).size().unstack(fill_value=0)
    if anz.values.min() != anz.values.max():
        raise DatenFehler("Studie ist nicht ausgewogen: Jeder Prüfer muss jedes Teil gleich oft messen.")
    a, b, r = anz.shape[0], anz.shape[1], int(anz.values.max())
    if min(a, b, r) < 2:
        raise DatenFehler("Mindestens 2 Teile, 2 Prüfer und 2 Wiederholungen nötig.")
    y = d[wert].astype(float)
    g = y.mean()
    ss_t = b * r * ((d.groupby(teil)[wert].mean() - g) ** 2).sum()
    ss_p = a * r * ((d.groupby(pruefer)[wert].mean() - g) ** 2).sum()
    zell = d.groupby([teil, pruefer])[wert].mean()
    ss_z = r * ((zell - g) ** 2).sum()
    ss_tp = ss_z - ss_t - ss_p
    ss_e = ((y - d.groupby([teil, pruefer])[wert].transform("mean")) ** 2).sum()
    fg_tp, fg_e = (a - 1) * (b - 1), a * b * (r - 1)
    ms_t, ms_p, ms_tp, ms_e = ss_t / (a - 1), ss_p / (b - 1), ss_tp / fg_tp, ss_e / fg_e
    if ss_e + max(ss_tp, 0) <= 1e-12 * max(ss_t, 1e-300):
        raise DatenFehler("Keine Streuung zwischen Wiederholungen. Wurden Werte abgeschrieben oder ist die Auflösung zu grob?")
    p_tp = float(stats.f.sf(ms_tp / ms_e, fg_tp, fg_e)) if ms_e > 0 else 0.0
    if p_tp > alpha_wechsel:  # Wechselwirkung nicht nachweisbar: mit der Wiederholstreuung zusammenfassen
        ms_e = (ss_e + ss_tp) / (fg_e + fg_tp)
        v_e, v_tp = ms_e, 0.0
        v_p, v_t = max(0, (ms_p - ms_e) / (a * r)), max(0, (ms_t - ms_e) / (b * r))
    else:
        v_e, v_tp = ms_e, max(0, (ms_tp - ms_e) / r)
        v_p, v_t = max(0, (ms_p - ms_tp) / (a * r)), max(0, (ms_t - ms_tp) / (b * r))
    v_rr = v_e + v_p + v_tp
    v_ges = v_rr + v_t
    pct = lambda v: float(100 * np.sqrt(v / v_ges))
    grr = pct(v_rr)
    ndc = int(np.floor(1.41 * np.sqrt(v_t / v_rr)))
    aus = {
        "teile": a, "pruefer": b, "wiederholungen": r, "wechselwirkung_p": p_tp, "wechselwirkung_beruecksichtigt": p_tp <= alpha_wechsel,
        "varianz": {"wiederholbarkeit": float(v_e), "vergleichbarkeit": float(v_p + v_tp), "teile": float(v_t), "gage_rr": float(v_rr)},
        "prozent_streuung": {"wiederholbarkeit": pct(v_e), "vergleichbarkeit": pct(v_p + v_tp), "teile": pct(v_t), "gage_rr": grr},
        "prozent_varianz_gage_rr": float(100 * v_rr / v_ges), "ndc": ndc, "icc": float(v_t / v_ges),
        "prozent_toleranz": float(100 * 6 * np.sqrt(v_rr) / toleranz) if toleranz else None,
    }
    warn = []
    if a < 10 or b < 3:
        warn.append(f"{a} Teile und {b} Prüfer: üblich sind 10 Teile und 3 Prüfer. Der Anteil der Prüfer ist unsicher.")
    if grr <= 30 and ndc < 5:
        warn.append("Prozentwert bedingt brauchbar, aber weniger als 5 unterscheidbare Klassen. Die beiden Regeln widersprechen sich hier; Entscheid begründen.")
    warn.append("Die Prozentwerte gelten nur, wenn die Teile die normale Prozessstreuung abdecken.")
    urteil = "gut" if grr < 10 else "bedingt brauchbar" if grr <= 30 else "ungenügend"
    groesser = "Wiederholbarkeit (Gerät, Handhabung)" if v_e >= v_p + v_tp else "Vergleichbarkeit (Unterschiede zwischen Prüfern)"
    aus["aussage"] = f"Messsystem {urteil}: Gage R&R {grr:.1f} % der Streuung, ndc {ndc}. Grösster Anteil: {groesser}."
    aus["warnungen"] = warn
    return aus


def cohen_kappa(a, b) -> float:
    a, b = np.asarray([str(x) for x in a]), np.asarray([str(x) for x in b])
    if len(a) != len(b):
        raise DatenFehler("Bewertungen sind verschieden lang.")
    po = (a == b).mean()
    pe = sum((a == k).mean() * (b == k).mean() for k in np.union1d(a, b))
    return float((po - pe) / (1 - pe)) if pe < 1 else float("nan")


def attributiv(df: pd.DataFrame, teil: str, pruefer: str, urteil: str, referenz: str | None = None) -> dict:
    """Übereinstimmung in sich, zwischen Prüfern und mit der Referenz."""
    from .faehigkeit import anteil_grenzen

    d = df[[c for c in (teil, pruefer, urteil, referenz) if c]].dropna()
    if len(d) != len(df):
        raise DatenFehler("Fehlende Urteile in der MSA.")
    d = d.astype({urteil: str, **({referenz: str} if referenz else {})})
    je = {}
    for p, g in d.groupby(pruefer):
        t = g.groupby(teil)
        k = int((t[urteil].nunique() == 1).sum())
        e = {"in_sich_prozent": 100 * k / t.ngroups, "in_sich_95": tuple(100 * v for v in anteil_grenzen(k, t.ngroups))}
        if referenz:
            e["kappa_referenz"] = cohen_kappa(g[urteil], g[referenz])
            e["richtig_prozent"] = float(100 * (g[urteil] == g[referenz]).mean())
        je[str(p)] = e
    paare = {}
    for p, q in itertools.combinations(sorted(d[pruefer].unique(), key=str), 2):
        lauf = d.assign(_w=d.groupby([teil, pruefer]).cumcount())
        m = lauf[lauf[pruefer] == p].merge(lauf[lauf[pruefer] == q], on=[teil, "_w"])
        paare[f"{p} / {q}"] = cohen_kappa(m[urteil + "_x"], m[urteil + "_y"])
    kappas = [e["kappa_referenz"] for e in je.values()] if referenz else list(paare.values())
    teile = d[teil].nunique()
    warn = [] if teile >= 30 else [f"Nur {teile} Teile; üblich sind mindestens 30, davon ein Teil Grenzfälle."]
    if any(np.isnan(kappas)):
        warn.append("Kappa ist nicht berechenbar, weil nur eine Kategorie vorkommt. Gute und schlechte Teile mischen.")
    tief = float(np.nanmin(kappas)) if not all(np.isnan(kappas)) else float("nan")
    wort = "nicht beurteilbar" if np.isnan(tief) else "gut" if tief >= 0.9 else "bedingt brauchbar" if tief >= 0.7 else "ungenügend"
    return {"teile": teile, "je_pruefer": je, "kappa_paare": paare, "kleinstes_kappa": tief,
            "aussage": f"Prüfsystem {wort}: kleinstes Kappa {tief:.2f}" + (" gegenüber der Referenz." if referenz else " zwischen den Prüfern."), "warnungen": warn}
