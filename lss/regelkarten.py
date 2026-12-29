"""Regelkarten: I-MR, X̄-R, X̄-S, p, np, c, u sowie Laney p′ und u′."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.special import gammaln
from scipy.stats import binom

from .daten import DatenFehler, reihe

# Erwartungswert und Streuung der Spannweite, n = 2 bis 10
D2 = {2: 1.128, 3: 1.693, 4: 2.059, 5: 2.326, 6: 2.534, 7: 2.704, 8: 2.847, 9: 2.970, 10: 3.078}
D3 = {2: 0.853, 3: 0.888, 4: 0.880, 5: 0.864, 6: 0.848, 7: 0.833, 8: 0.820, 9: 0.808, 10: 0.797}

REGELN = {
    1: "1 Punkt ausserhalb der Regelgrenzen",
    2: "9 Punkte in Folge auf derselben Seite der Mittellinie",
    3: "6 Punkte in Folge stetig steigend oder fallend",
    5: "2 von 3 Punkten jenseits von 2 Sigma, gleiche Seite",
    6: "4 von 5 Punkten jenseits von 1 Sigma, gleiche Seite",
}
# Regel 3 und weitere erhöhen vor allem die Fehlalarme. Simulation mit 50 stabilen Einzelwerten:
# Regeln 1+2 rund 16 %, Regeln 1+2+3 rund 24 % Fehlalarm. Siehe tests/test_statistik.py.
STANDARDREGELN = (1, 2)


def c4(n: int) -> float:
    return float(np.sqrt(2 / (n - 1)) * np.exp(gammaln(n / 2) - gammaln((n - 1) / 2)))


@dataclass
class Karte:
    """Eine Regelkarte. Alle Felder haben einen Eintrag je Punkt."""
    name: str
    punkte: np.ndarray
    mitte: np.ndarray
    sigma: np.ndarray
    ug: np.ndarray  # untere Regelgrenze
    og: np.ndarray  # obere Regelgrenze
    phase: np.ndarray
    signale: dict[int, list[int]] = field(default_factory=dict)  # Regel -> Punktindizes

    @property
    def stabil(self) -> bool:
        return not any(self.signale.values())

    def signalpunkte(self) -> list[int]:
        return sorted({i for v in self.signale.values() for i in v})


@dataclass
class Ergebnis:
    art: str
    karten: list[Karte]
    warnungen: list[str] = field(default_factory=list)

    @property
    def stabil(self) -> bool:
        """Urteil über die Lage und die Streuung.

        Auf der MR-Karte liegen auch bei stabilem Prozess rund 0.9 % der Punkte über der Grenze.
        Dort zählt erst eine Häufung, die durch Zufall unwahrscheinlich ist (< 1 %).
        """
        if self.art != "I-MR":
            return all(k.stabil for k in self.karten)
        mr = self.karten[1]
        n = int(np.isfinite(mr.punkte).sum())
        return self.karten[0].stabil and len(mr.signale[1]) <= binom.ppf(0.99, n, 0.0092)


def pruefe_regeln(z: np.ndarray, regeln=STANDARDREGELN) -> dict[int, list[int]]:
    """Signale auf standardisierten Werten z. Index = Punkt, an dem die Regel erfüllt ist."""
    n = len(z)
    aus: dict[int, list[int]] = {}
    for r in regeln:
        if r not in REGELN:
            raise DatenFehler(f"Unbekannte Regel {r}. Möglich: {sorted(REGELN)}")
        t = []
        for i in range(n):
            if r == 1:
                ok = abs(z[i]) > 3
            elif r == 2:
                w = z[i - 8:i + 1] if i >= 8 else []
                ok = len(w) == 9 and (all(v > 0 for v in w) or all(v < 0 for v in w))
            elif r == 3:
                d = np.diff(z[i - 5:i + 1]) if i >= 5 else np.array([])
                ok = len(d) == 5 and (bool((d > 0).all()) or bool((d < 0).all()))
            else:
                breite, noetig, grenze = (3, 2, 2) if r == 5 else (5, 4, 1)
                w = z[i - breite + 1:i + 1] if i >= breite - 1 else np.array([])
                ok = len(w) == breite and (
                    (z[i] > grenze and (w > grenze).sum() >= noetig) or (z[i] < -grenze and (w < -grenze).sum() >= noetig)
                )
            if ok:
                t.append(i)
        aus[r] = t
    return aus


def _phasen(phase, n):
    """Zusammenhängende Phasen in der gegebenen Reihenfolge."""
    if phase is None:
        return np.array([""] * n, dtype=object), [np.arange(n)]
    p = np.asarray([str(x) for x in phase], dtype=object)
    if len(p) != n:
        raise DatenFehler("Phase und Werte sind verschieden lang.")
    wechsel = np.flatnonzero(p[1:] != p[:-1]) + 1
    bloecke = np.split(np.arange(n), wechsel)
    namen = [p[b[0]] for b in bloecke]
    if len(set(namen)) != len(namen):
        raise DatenFehler("Eine Phase kommt mehrmals getrennt vor. Daten zuerst zeitlich ordnen oder Phasen eindeutig benennen.")
    return p, bloecke


def _baue(name, punkte, mitte, sigma, phase, bloecke, regeln, untergrenze=None, obergrenze=None, ug=None, og=None):
    ug = mitte - 3 * sigma if ug is None else ug
    og = mitte + 3 * sigma if og is None else og
    if untergrenze is not None:
        ug = np.maximum(ug, untergrenze)
    if obergrenze is not None:
        og = np.minimum(og, obergrenze)
    signale = {r: [] for r in regeln}
    for b in bloecke:
        with np.errstate(divide="ignore", invalid="ignore"):
            z = np.where(sigma[b] > 0, (punkte[b] - mitte[b]) / np.where(sigma[b] > 0, sigma[b], 1), 0.0)
        for r, idx in pruefe_regeln(z, regeln).items():
            signale[r] += [int(b[i]) for i in idx]
    return Karte(name, punkte, mitte, sigma, ug, og, phase, signale)


def _hinweis_umfang(bloecke, phase, warnungen, minimum=20):
    for b in bloecke:
        if len(b) < minimum:
            name = f" in Phase '{phase[b[0]]}'" if phase[b[0]] else ""
            warnungen.append(f"Nur {len(b)} Punkte{name}: Regelgrenzen sind vorläufig (üblich sind mindestens {minimum}).")


def imr(werte, phase=None, regeln=STANDARDREGELN) -> Ergebnis:
    """Einzelwerte und gleitende Spannweite. Die Reihenfolge muss der Zeit entsprechen."""
    x = reihe(werte, minimum=3)
    p, bloecke = _phasen(phase, len(x))
    m, s, mr, mrm = (np.full(len(x), np.nan) for _ in range(4))
    warn: list[str] = []
    for b in bloecke:
        if len(b) < 3:
            raise DatenFehler(f"Phase '{p[b[0]]}' hat nur {len(b)} Punkte; mindestens 3 nötig.")
        d = np.abs(np.diff(x[b]))
        m[b], s[b] = x[b].mean(), d.mean() / D2[2]
        mr[b[1:]], mrm[b] = d, d.mean()
        if d.mean() == 0:
            raise DatenFehler("Alle Werte einer Phase sind gleich. Auflösung der Messung prüfen.")
        if len(np.unique(x[b])) < 5 and len(b) >= 15:
            warn.append("Weniger als 5 verschiedene Werte: Die Messauflösung ist zu grob für diese Karte.")
        if len(b) >= 20:
            r = np.corrcoef(x[b][:-1], x[b][1:])[0, 1]
            if abs(r) > 2 / np.sqrt(len(b)) and abs(r) > 0.3:
                warn.append(f"Aufeinanderfolgende Werte hängen zusammen (Autokorrelation {r:.2f}). Die Karte kann falsche Signale zeigen.")
    _hinweis_umfang(bloecke, p, warn)
    k1 = _baue("Einzelwerte", x, m, s, p, bloecke, regeln)
    # MR-Karte: Grenze D4 = 1 + 3*d3/d2; nur Regel 1 ist sinnvoll, weil MR-Werte voneinander abhängen
    sig_mr = mrm * D3[2] / D2[2]
    og = mrm * (1 + 3 * D3[2] / D2[2])
    sig = {1: [int(i) for i in range(len(x)) if np.isfinite(mr[i]) and mr[i] > og[i]]}
    k2 = Karte("Gleitende Spannweite", mr, mrm, sig_mr, np.zeros(len(x)), og, p, sig)
    e = Ergebnis("I-MR", [k1, k2], warn)
    if k1.stabil and e.stabil and sig[1]:
        warn.append("Einzelne grosse Sprünge auf der Spannweitenkarte kommen auch zufällig vor und gelten allein nicht als Instabilität. Kurz nachsehen, was dort passiert ist.")
    if not k1.stabil and len(k1.signalpunkte()) == 1:
        warn.append("Nur ein Signal: Bei vielen Punkten kommt das auch in stabilen Prozessen vor (rund 1 von 6 Karten mit 50 Werten). Ursache trotzdem suchen.")
    return e


def _gruppen(werte, gruppe):
    x, g = reihe(werte), np.asarray(gruppe, dtype=object)
    if len(g) != len(x):
        raise DatenFehler("Untergruppe und Werte sind verschieden lang.")
    namen = list(dict.fromkeys(g))
    return namen, [x[g == n] for n in namen]


def xbar(werte, gruppe, phase=None, streuung="auto", regeln=STANDARDREGELN) -> Ergebnis:
    """Mittelwertkarte mit R- oder S-Karte. Gleich grosse Untergruppen nötig."""
    namen, gr = _gruppen(werte, gruppe)
    n = len(gr[0])
    if any(len(g) != n for g in gr):
        raise DatenFehler(f"Untergruppen sind verschieden gross: {sorted({len(g) for g in gr})}. Gleich grosse Untergruppen verwenden.")
    if n < 2:
        raise DatenFehler("Untergruppen mit einem Wert: I-MR-Karte verwenden.")
    if len(gr) < 3:
        raise DatenFehler("Mindestens 3 Untergruppen nötig.")
    if streuung == "auto":
        streuung = "R" if n <= 8 else "S"
    if streuung == "R" and n > 10:
        raise DatenFehler("R-Karte nur bis Untergruppengrösse 10; S-Karte verwenden.")
    ph = None
    if phase is not None:
        phase, g = np.asarray(phase, dtype=object), np.asarray(gruppe, dtype=object)
        ph = []
        for na in namen:
            s = set(phase[g == na])
            if len(s) != 1:
                raise DatenFehler(f"Untergruppe '{na}' liegt in mehreren Phasen.")
            ph.append(s.pop())
    mw = np.array([g.mean() for g in gr])
    st = np.array([np.ptp(g) if streuung == "R" else g.std(ddof=1) for g in gr])
    p, bloecke = _phasen(ph, len(gr))
    m, sm, sq, ss, og, ug = (np.empty(len(gr)) for _ in range(6))
    for b in bloecke:
        q = st[b].mean()
        if q == 0:
            raise DatenFehler("Keine Streuung innerhalb der Untergruppen. Auflösung der Messung prüfen.")
        if streuung == "R":
            sigma, rel = q / D2[n], D3[n] / D2[n]
        else:
            sigma, rel = q / c4(n), np.sqrt(1 - c4(n) ** 2) / c4(n)
        m[b], sm[b], sq[b], ss[b] = mw[b].mean(), sigma / np.sqrt(n), q, q * rel
        og[b], ug[b] = q * (1 + 3 * rel), max(0.0, q * (1 - 3 * rel))
    warn: list[str] = []
    _hinweis_umfang(bloecke, p, warn)
    k1 = _baue("Mittelwerte", mw, m, sm, p, bloecke, regeln)
    k2 = _baue("Spannweiten" if streuung == "R" else "Standardabweichungen", st, sq, ss, p, bloecke, (1,), ug=ug, og=og)
    k2.signale = {1: [i for i in range(len(st)) if st[i] > og[i] or st[i] < ug[i]]}
    return Ergebnis(f"X̄-{streuung}", [k1, k2], warn)


def attribut(anzahl, umfang=None, art="p", phase=None, laney=None, regeln=STANDARDREGELN) -> Ergebnis:
    """p, np (fehlerhafte Einheiten) sowie c, u (Fehler).

    laney=None entscheidet nach der Überdispersion, True/False erzwingt.
    """
    c = reihe(anzahl, "Anzahl", 3)
    if (c < 0).any() or (c != np.round(c)).any():
        raise DatenFehler("Anzahl muss aus ganzen Zahlen ab 0 bestehen.")
    if art not in {"p", "np", "c", "u"}:
        raise DatenFehler("art muss p, np, c oder u sein.")
    if art == "c":
        n = np.ones(len(c)) if umfang is None else reihe(umfang, "Umfang")
        if np.ptp(n) > 0:
            raise DatenFehler("c-Karte braucht gleichen Umfang je Punkt; u-Karte verwenden.")
        n = np.ones(len(c))
    else:
        if umfang is None:
            raise DatenFehler(f"{art}-Karte braucht den Umfang je Punkt.")
        n = reihe(np.broadcast_to(umfang, len(c)) if np.isscalar(umfang) else umfang, "Umfang")
        if len(n) != len(c):
            raise DatenFehler("Anzahl und Umfang sind verschieden lang.")
        if (n <= 0).any():
            raise DatenFehler("Umfang muss grösser als 0 sein.")
    if art == "np" and np.ptp(n) > 0:
        raise DatenFehler("np-Karte braucht gleichen Umfang; p-Karte verwenden.")
    binomial = art in {"p", "np"}
    if binomial and (c > n).any():
        raise DatenFehler("Mehr fehlerhafte Einheiten als geprüfte. Für Fehler je Einheit die u-Karte verwenden.")
    rate = c / n
    p, bloecke = _phasen(phase, len(c))
    m, s, faktor = np.empty(len(c)), np.empty(len(c)), np.ones(len(c))
    warn: list[str] = []
    for b in bloecke:
        q = c[b].sum() / n[b].sum()
        if q == 0 or (binomial and q == 1):
            raise DatenFehler("Alle Punkte einer Phase sind 0 % oder 100 %; keine Regelkarte möglich.")
        s0 = np.sqrt((q * (1 - q) if binomial else q) / n[b])
        z = (rate[b] - q) / s0
        sz = np.abs(np.diff(z)).mean() / D2[2] if len(b) >= 3 else 1.0
        # auto: nur bei deutlicher Überdispersion und genügend Punkten umstellen
        nutzt = laney if laney is not None else (len(b) >= 20 and sz > 1.3)
        if nutzt:
            faktor[b] = sz
            warn.append(f"Streuung ist {sz:.2f}-mal so gross wie erwartet: Laney-Korrektur angewendet." if sz > 1 else f"Laney-Korrektur mit Faktor {sz:.2f} angewendet.")
        m[b], s[b] = q, s0 * faktor[b]
        klein = (n[b] * q).min()
        if klein < 5:
            warn.append(f"Im Mittel nur {klein:.1f} Ereignisse je Punkt: Grenzen sind ungenau. Zeitraum je Punkt vergrössern oder Abstand zwischen Ereignissen auswerten.")
    _hinweis_umfang(bloecke, p, warn)
    skala = n if art in {"np", "c"} else 1.0
    kname = {"p": "Anteil fehlerhaft", "np": "Anzahl fehlerhaft", "c": "Anzahl Fehler", "u": "Fehler je Einheit"}[art]
    oben = None if not binomial else (n if art == "np" else 1.0)
    k = _baue(kname, rate * skala, m * skala, s * skala, p, bloecke, regeln, untergrenze=0.0, obergrenze=oben)
    return Ergebnis(art + ("′" if (faktor != 1).any() else ""), [k], warn)
