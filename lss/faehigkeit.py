"""Prozessfähigkeit, DPMO und Sigma-Niveau."""
from __future__ import annotations

import numpy as np
from scipy import stats
from statsmodels.stats.diagnostic import normal_ad

from . import regelkarten as rk
from .daten import DatenFehler, reihe


def index_grenzen(index: float, n: int, freiheitsgrade: float | None = None, niveau: float = 0.95):
    """Näherung für Cpk/Ppk, NIST e-Handbook 6.1.6. n für die Lage, Freiheitsgrade für die Streuung."""
    fg = n - 1 if freiheitsgrade is None else freiheitsgrade
    z = stats.norm.ppf(0.5 + niveau / 2)
    h = z * np.sqrt(1 / (9 * n) + index**2 / (2 * fg))
    return float(index - h), float(index + h)


def indizes(mittel: float, sigma: float, usg: float | None, osg: float | None):
    """(Cp, Cpk). Cp ist None bei einseitiger Spezifikation."""
    if usg is None and osg is None:
        raise DatenFehler("Mindestens eine Spezifikationsgrenze nötig.")
    if usg is not None and osg is not None and usg >= osg:
        raise DatenFehler("Untere Spezifikationsgrenze muss kleiner als die obere sein.")
    if sigma <= 0:
        raise DatenFehler("Standardabweichung muss grösser als 0 sein.")
    seiten = []
    if osg is not None:
        seiten.append((osg - mittel) / (3 * sigma))
    if usg is not None:
        seiten.append((mittel - usg) / (3 * sigma))
    cp = (osg - usg) / (6 * sigma) if usg is not None and osg is not None else None
    return cp, float(min(seiten))


def anteil_grenzen(k: int, n: int, niveau: float = 0.95):
    """Exaktes Vertrauensintervall nach Clopper-Pearson."""
    a = 1 - niveau
    u = 0.0 if k == 0 else float(stats.beta.ppf(a / 2, k, n - k + 1))
    o = 1.0 if k == n else float(stats.beta.ppf(1 - a / 2, k + 1, n - k))
    return u, o


def analyse(werte, usg=None, osg=None, gruppe=None, ziel: float = 1.33, regeln=rk.STANDARDREGELN, signale_geklaert: str | None = None) -> dict:
    """Stabilität, Verteilung, dann Fähigkeit. Cp/Cpk gibt es nur bei stabilem Prozess.

    signale_geklaert: Begründung, warum die Signale untersucht und unbedenklich sind.
    """
    x = reihe(werte, minimum=10)
    n = len(x)
    warn: list[str] = []
    if gruppe is None:
        karte = rk.imr(x, regeln=regeln)
        sigma_kurz = float(karte.karten[0].sigma[0])
        fg = 0.62 * (n - 1)  # die mittlere gleitende Spannweite nutzt rund 62 % der Information
    else:
        karte = rk.xbar(x, gruppe, regeln=regeln)
        _, gr = rk._gruppen(x, gruppe)
        fg = sum(len(g) - 1 for g in gr)
        sigma_kurz = float(np.sqrt(sum(((g - g.mean()) ** 2).sum() for g in gr) / fg))
    warn += karte.warnungen
    frei = karte.stabil or bool(signale_geklaert and signale_geklaert.strip())
    if frei and not karte.stabil:
        warn.append(f"Signale vorhanden, aber als geklärt gemeldet: {signale_geklaert.strip()}")
    m, s = float(x.mean()), float(x.std(ddof=1))
    pp, ppk = indizes(m, s, usg, osg)
    cp, cpk = indizes(m, sigma_kurz, usg, osg)
    p_normal = float(normal_ad(x)[1])
    normal = p_normal >= 0.05
    aussen = int(((x < usg) if usg is not None else np.zeros(n, bool)).sum() + ((x > osg) if osg is not None else np.zeros(n, bool)).sum())
    erwartet = 0.0
    if usg is not None:
        erwartet += stats.norm.cdf(usg, m, s)
    if osg is not None:
        erwartet += stats.norm.sf(osg, m, s)
    aus = {
        "n": n, "mittelwert": m, "s_gesamt": s, "s_kurzfristig": sigma_kurz,
        "stabil": karte.stabil, "normalverteilung_p": p_normal, "normal": normal,
        "pp": pp, "ppk": ppk, "ppk_95": index_grenzen(ppk, n),
        "cp": cp if frei else None, "cpk": cpk if frei else None,
        "cpk_95": index_grenzen(cpk, n, fg) if frei else None,
        "ausserhalb": aussen, "ausserhalb_anteil": aussen / n, "ausserhalb_95": anteil_grenzen(aussen, n),
        "erwartet_ppm": float(erwartet * 1e6) if normal and frei else None,
    }
    if not frei:
        warn.append("Prozess ist nicht stabil: Cp und Cpk werden nicht ausgegeben. Pp/Ppk beschreiben nur diese Stichprobe und sagen nichts über morgen.")
    if not normal:
        med, tief, hoch = np.median(x), *np.quantile(x, [0.005, 0.995])
        teile = []
        if osg is not None and hoch > med:
            teile.append((osg - med) / (hoch - med))
        if usg is not None and med > tief:
            teile.append((med - usg) / (med - tief))
        aus["cnpk"] = float(min(teile)) if teile else None
        warn.append(f"Daten sind nicht normalverteilt (Anderson-Darling p = {p_normal:.3f}): Cp, Cpk, Pp und Ppk sind nur bedingt gültig. "
                    "Massgebend ist der beobachtete Anteil ausserhalb. Zuerst prüfen, ob mehrere Prozesse gemischt sind.")
        if n < 200:
            warn.append("Cnpk (NIST, Quantile) ist unter etwa 200 Werten sehr unsicher.")
    if n < 50:
        warn.append(f"Nur {n} Werte. NIST nennt rund 50 unabhängige Werte als Faustregel.")
    if not frei:
        aussage = "Prozess zuerst stabilisieren, dann Fähigkeit beurteilen."
    else:
        u, o = aus["cpk_95"]
        if u >= ziel:
            aussage = f"Fähig: Cpk {cpk:.2f}, auch die untere Grenze ({u:.2f}) erreicht {ziel}."
        elif o < ziel:
            aussage = f"Nicht fähig: Cpk {cpk:.2f}, auch die obere Grenze ({o:.2f}) liegt unter {ziel}."
        else:
            aussage = f"Nicht entscheidbar: Cpk {cpk:.2f}, Bereich {u:.2f} bis {o:.2f} schliesst {ziel} ein. Mehr Daten nötig."
        if not normal:
            aussage = f"Kein Urteil über Cpk, weil die Daten nicht normalverteilt sind. Beobachtet ausserhalb: {aussen} von {n}."
    aus["aussage"], aus["warnungen"] = aussage, warn
    return aus


def dpmo(fehler: int, einheiten: int, moeglichkeiten: int = 1) -> float:
    if einheiten <= 0 or moeglichkeiten <= 0 or fehler < 0:
        raise DatenFehler("Einheiten und Möglichkeiten müssen grösser als 0 sein, Fehler mindestens 0.")
    if fehler > einheiten * moeglichkeiten:
        raise DatenFehler("Mehr Fehler als Fehlermöglichkeiten.")
    return fehler / (einheiten * moeglichkeiten) * 1e6


def sigma_niveau(dpmo_wert: float, verschiebung: float = 1.5) -> float:
    """Sigma-Niveau. verschiebung=1.5 ist Konvention, 0 rechnet ohne Annahme."""
    if not 0 < dpmo_wert < 1e6:
        raise DatenFehler("Sigma-Niveau nur für DPMO zwischen 0 und 1 000 000 definiert. Bei 0 Fehlern die obere Vertrauensgrenze verwenden.")
    return float(stats.norm.isf(dpmo_wert / 1e6) + verschiebung)
