"""Fallzahl planen, bevor Daten erfasst werden."""
from __future__ import annotations

from math import ceil, sqrt

from scipy.stats import norm
from statsmodels.stats.power import TTestIndPower, TTestPower

from .daten import DatenFehler


def _pruef(alpha, power):
    if not 0 < alpha < 1 or not alpha < power < 1:
        raise DatenFehler("alpha muss zwischen 0 und 1 liegen, power zwischen alpha und 1.")


def mittelwerte(unterschied: float, s: float, power=0.8, alpha=0.05, gepaart=False, einseitig=False) -> int:
    """Fälle je Gruppe (oder Paare). s = Standardabweichung, bei gepaart jene der Differenzen."""
    _pruef(alpha, power)
    if unterschied == 0 or s <= 0:
        raise DatenFehler("Unterschied darf nicht 0 sein und s muss grösser als 0 sein.")
    m = TTestPower() if gepaart else TTestIndPower()
    n = m.solve_power(effect_size=abs(unterschied) / s, power=power, alpha=alpha, alternative="larger" if einseitig else "two-sided")
    return max(3, ceil(float(n) - 1e-9))


def anteile(p1: float, p2: float, power=0.8, alpha=0.05, einseitig=False) -> int:
    """Fälle je Gruppe für den Vergleich zweier Anteile (Normalnäherung)."""
    _pruef(alpha, power)
    if not (0 < p1 < 1 and 0 < p2 < 1) or p1 == p2:
        raise DatenFehler("Anteile müssen verschieden sein und zwischen 0 und 1 liegen.")
    za, zb, q = norm.ppf(1 - alpha / (1 if einseitig else 2)), norm.ppf(power), (p1 + p2) / 2
    return ceil((za * sqrt(2 * q * (1 - q)) + zb * sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p1 - p2) ** 2)


def anteil_gegen_soll(p0: float, p1: float, power=0.9, alpha=0.05, einseitig=True) -> int:
    """Eine Stichprobe gegen einen bekannten Anteil, NIST e-Handbook 7.2.4.2."""
    _pruef(alpha, power)
    if not (0 < p0 < 1 and 0 < p1 < 1) or p0 == p1:
        raise DatenFehler("Anteile müssen verschieden sein und zwischen 0 und 1 liegen.")
    za, zb = norm.ppf(1 - alpha / (1 if einseitig else 2)), norm.ppf(power)
    return ceil(((za * sqrt(p0 * (1 - p0)) + zb * sqrt(p1 * (1 - p1))) / (p1 - p0)) ** 2)


def schaetzung(genauigkeit: float, s: float | None = None, anteil: float | None = None, niveau=0.95) -> int:
    """Fälle, um einen Mittelwert (s) oder Anteil auf ± genauigkeit zu kennen."""
    if genauigkeit <= 0 or (s is None) == (anteil is None):
        raise DatenFehler("Genauigkeit > 0 und genau eines von s oder anteil angeben.")
    if s is not None and s <= 0 or anteil is not None and not 0 < anteil < 1:
        raise DatenFehler("s muss grösser als 0 sein, anteil zwischen 0 und 1.")
    v = s**2 if s is not None else anteil * (1 - anteil)
    return ceil(norm.ppf(0.5 + niveau / 2) ** 2 * v / genauigkeit**2)
