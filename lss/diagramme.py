"""Diagramme für Projekt, Gate und Dossier. Titel = Aussage, Untertitel = Was, Fallzahl, Quelle."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .daten import DatenFehler, reihe

FLAECHE, TINTE, TINTE2, GITTER, ACHSE = "#ffffff", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
REIHEN = ["#257de0", "#f47230", "#00b894"]  # feste Reihenfolge, geprüfte Palette
SIGNAL = "#dc3c3d"
ZURUECK = "#b9c4d0"

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"], "font.size": 11,
    "axes.edgecolor": ACHSE, "axes.labelcolor": TINTE2, "xtick.color": TINTE2, "ytick.color": TINTE2, "text.color": TINTE,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.grid": False, "xtick.major.size": 0, "ytick.major.size": 0,
    "figure.facecolor": FLAECHE, "axes.facecolor": FLAECHE, "svg.fonttype": "none",
})


def zahl(v: float) -> str:
    """Schweizer Schreibweise: 1'234.5"""
    if v == 0:
        return "0"
    a = abs(v)
    st = 0 if a >= 1000 else 1 if a >= 100 else 2 if a >= 1 else 3 if a >= 0.1 else 4
    t = f"{v:,.{st}f}".replace(",", "'")
    return t.rstrip("0").rstrip(".") if "." in t else t


def _rahmen(titel, untertitel, reihen=1, hoehe=4.6, verhaeltnis=None, rechts=0.86, breite=10.0):
    if not titel:
        breite = min(breite, 8.6)  # auf Folien steht der Titel ausserhalb; kleinere Fläche heisst grössere Schrift
    fig, ax = plt.subplots(reihen, 1, figsize=(breite, hoehe), squeeze=False, gridspec_kw={"height_ratios": verhaeltnis} if verhaeltnis else None)
    import textwrap

    t = textwrap.fill(titel, 78)
    zeilen = t.count("\n") + 1 if t else 0
    fig.text(0.07, 1 - 0.2 / hoehe, t, fontsize=15, fontweight="bold", va="top", linespacing=1.2)
    y = 1 - (0.2 + 0.31 * zeilen) / hoehe
    if untertitel:
        fig.text(0.07, y, untertitel, fontsize=10.5, color=TINTE2, va="top")
    fig.subplots_adjust(left=0.07, right=rechts, top=y - 0.45 / hoehe, bottom=0.62 / hoehe, hspace=0.38)
    for a in ax[:, 0]:
        a.yaxis.grid(True, color=GITTER, lw=0.8)
        a.set_axisbelow(True)
        a.yaxis.set_major_formatter(lambda v, _: zahl(v))
    return fig, ax[:, 0]


def speichere(fig, pfad: str | Path) -> Path:
    pfad = Path(pfad)
    if pfad.suffix.lower() not in {".png", ".svg", ".pdf"}:
        raise DatenFehler("Dateiendung .png, .svg oder .pdf verwenden.")
    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=200, facecolor=FLAECHE)
    plt.close(fig)
    return pfad


def _rand(ax, eintraege):
    """Beschriftungen am rechten Rand, mit Mindestabstand."""
    if not eintraege:
        return
    fig = ax.figure
    h = ax.get_position().height * fig.get_figheight()
    u, o = ax.get_ylim()
    ab = 0.19 / h * (o - u)
    e = sorted([list(x) for x in eintraege], key=lambda x: x[0])
    ys = [x[0] for x in e]
    for _ in range(200):
        eng = False
        for i in range(len(ys) - 1):
            if ys[i + 1] - ys[i] < ab * 0.999:
                m = (ys[i] + ys[i + 1]) / 2
                ys[i], ys[i + 1], eng = m - ab / 2, m + ab / 2, True
        if not eng:
            break
    for y, (_, text) in zip(ys, e):
        ax.text(1.01, y, text, transform=ax.get_yaxis_transform(), va="center", fontsize=9.5, color=TINTE2, clip_on=False)


def _linie(ax, y, **k):
    ax.axhline(y, color=TINTE2, lw=1.5, ls=(0, (4, 2.7)), zorder=2, **k)


def regelkarte(ergebnis, titel: str, untertitel: str = "", xlabel="Beobachtung in zeitlicher Reihenfolge", ylabel="", nur_erste=False, beschriftung=None):
    """Regelkarte mit Grenzen je Phase. Signale sind rot und mit der Regelnummer beschriftet."""
    karten = ergebnis.karten[:1] if nur_erste else ergebnis.karten
    fig, axs = _rahmen(titel, untertitel, len(karten), 4.6 if len(karten) == 1 else 6.6, None if len(karten) == 1 else [2, 1])
    for nr, (ax, k) in enumerate(zip(axs, karten)):
        x = np.arange(1, len(k.punkte) + 1)
        wechsel = [0] + [i for i in range(1, len(x)) if k.phase[i] != k.phase[i - 1]] + [len(x)]
        for a, b in zip(wechsel[:-1], wechsel[1:]):
            xs = np.concatenate([[x[a] - 0.5], np.repeat(x[a:b - 1] + 0.5, 2), [x[b - 1] + 0.5]])
            for w, ls, lw in ((k.og, (0, (4, 2.7)), 1.5), (k.ug, (0, (4, 2.7)), 1.5), (k.mitte, "-", 1.2)):
                if w is k.ug and np.allclose(w[a:b], 0):
                    continue  # Grenze bei 0 ist keine echte Grenze
                ax.plot(xs, np.repeat(w[a:b], 2), color=TINTE2, ls=ls, lw=lw, zorder=2)
            ax.plot(x[a:b], k.punkte[a:b], color=REIHEN[0], lw=2, zorder=3, solid_joinstyle="round", solid_capstyle="round")
            if a > 0:
                ax.axvline(x[a] - 0.5, color=ACHSE, lw=1)
        gross = 6 if len(x) <= 60 else 4
        ax.plot(x, k.punkte, "o", ms=gross, color=REIHEN[0], mec=FLAECHE, mew=1, zorder=4)
        je = {}
        for r, idx in k.signale.items():
            for i in idx:
                je.setdefault(i, []).append(r)
        if je:
            i = sorted(je)
            ax.plot(x[i], k.punkte[i], "D", ms=gross + 2, color=SIGNAL, mec=FLAECHE, mew=1, zorder=5)
            for r in sorted({r for v in je.values() for r in v}):  # je Regel nur das erste Signal beschriften
                j = min(q for q, v in je.items() if r in v)
                oben = k.punkte[j] >= k.mitte[j]
                ax.annotate(f"Regel {r}", (x[j], k.punkte[j]), xytext=(0, 9 if oben else -9), textcoords="offset points", ha="center", va="bottom" if oben else "top", fontsize=9, color=TINTE)
        fin = k.punkte[np.isfinite(k.punkte)]
        lo, hi = min(fin.min(), k.ug.min()), max(fin.max(), k.og.max())
        r = (hi - lo) or 1
        ax.set_ylim(lo - 0.09 * r if lo != 0 else -0.02 * r, hi + 0.16 * r)
        ax.set_xlim(0.4, len(x) + 0.6)
        rand = [(k.og[-1], f"OEG {zahl(k.og[-1])}"), (k.mitte[-1], f"Mittel {zahl(k.mitte[-1])}")]
        if k.ug[-1] > 0 or lo < 0:
            rand.append((k.ug[-1], f"UEG {zahl(k.ug[-1])}"))
        _rand(ax, rand)
        if k.phase[0] != "":
            for a, b in zip(wechsel[:-1], wechsel[1:]):
                ax.text(x[a] - 0.5 + 0.008 * len(x), ax.get_ylim()[1], f"{k.phase[a]}" + (f" (Mittel {zahl(k.mitte[a])})" if nr == 0 else ""), va="top", fontsize=10, color=TINTE, fontweight="bold")
        ax.set_ylabel(ylabel if nr == 0 and ylabel else k.name)
        if beschriftung is not None:
            schritt = max(1, len(x) // 10)
            ax.set_xticks(x[::schritt], [str(v) for v in list(beschriftung)[::schritt]])
        else:
            ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    axs[-1].set_xlabel(xlabel)
    return fig


def pareto_daten(kategorien, anzahl, max_kategorien=8):
    """Geordnete Namen, Anteil und Summe in %, Total und Zahl der wichtigen Gründe (zusammen ab 75 %)."""
    n = reihe(anzahl, "Anzahl", 2)
    k = [str(x) for x in kategorien]
    if len(k) != len(n) or (n < 0).any() or n.sum() == 0:
        raise DatenFehler("Kategorien und Anzahl müssen zusammenpassen; Anzahl ab 0 und nicht alles 0.")
    rest = [(a, b) for a, b in zip(k, n) if a.lower() in {"übrige", "sonstige", "andere"}]
    paare = sorted([(a, b) for a, b in zip(k, n) if (a, b) not in rest], key=lambda t: -t[1])
    platz = max_kategorien - 1
    if len(paare) > (platz if rest else max_kategorien):
        rest += paare[platz:]
        paare = paare[:platz]
    if rest:
        paare.append(("Übrige", sum(b for _, b in rest)))  # immer zuletzt
    namen, w = [a for a, _ in paare], np.array([b for _, b in paare]) / n.sum() * 100
    kum = np.cumsum(w)
    wichtig = min(int(np.searchsorted(kum, 75 - 1e-9) + 1), len(paare) - bool(rest))
    return namen, w, kum, float(n.sum()), wichtig


def pareto(kategorien, anzahl, titel: str, untertitel="", hervorheben: int | None = None, max_kategorien=8):
    """Pareto auf einer Achse: Balken und Summenlinie beide in % des Totals."""
    namen, w, kum, total, wichtig = pareto_daten(kategorien, anzahl, max_kategorien)
    hervorheben = wichtig if hervorheben is None else hervorheben
    fig, (ax,) = _rahmen(titel, untertitel or f"Anteil am Total, n = {zahl(total)}", 1, 5.0, rechts=0.95)
    x = np.arange(len(w))
    ax.bar(x, w, width=0.5, color=[REIHEN[0] if i < hervorheben else ZURUECK for i in x], zorder=3)
    ax.plot(x, kum, color=TINTE2, lw=2, marker="o", ms=6, mec=FLAECHE, mew=1, zorder=4)
    for i in x:
        ax.text(i, w[i] + 1.2, f"{w[i]:.0f} %", ha="center", va="bottom", fontsize=10, bbox=dict(fc=FLAECHE, ec="none", pad=0.6), zorder=5) if not (i == 0) else ax.text(i, w[i] / 2, f"{w[i]:.0f} %", ha="center", va="center", fontsize=10, color=FLAECHE, zorder=5)
    j = min(max(hervorheben - 1, 1), len(w) - 1)
    ax.annotate(f"Summe {kum[j]:.0f} %", (x[j], kum[j]), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=10)
    import textwrap

    ax.set_xticks(x, [textwrap.fill(a, 14) for a in namen], color=TINTE)
    ax.set_ylim(0, 108)
    ax.set_yticks(range(0, 101, 20), [f"{v} %" for v in range(0, 101, 20)])
    return fig


def _kanten(x, usg=None, osg=None):
    """Klassengrenzen; Spezifikationsgrenzen fallen auf eine Kante, damit kein Balken beide Seiten mischt."""
    k = np.histogram_bin_edges(x, bins="fd" if len(x) >= 50 and np.subtract(*np.quantile(x, [0.75, 0.25])) > 0 else "sturges")
    if len(k) > 41:
        k = np.linspace(x.min(), x.max(), 41)
    g = [v for v in (usg, osg) if v is not None]
    if not g or x.max() == x.min():
        return k
    b = float(k[1] - k[0])
    if len(g) == 2 and osg > usg:
        teile = max(1, int(np.ceil((osg - usg) / b - 1e-9)))
        if teile <= 40:
            b = (osg - usg) / teile
    unten = int(np.floor((x.min() - g[0]) / b + 1e-9))
    oben = max(unten + 1, int(np.ceil((x.max() - g[0]) / b - 1e-9)))
    return g[0] + b * np.arange(unten, oben + 1)


def histogramm(werte, titel: str, untertitel="", usg=None, osg=None, ziel=None, einheit=""):
    """Verteilung mit Spezifikationsgrenzen; Balken ausserhalb sind farblich abgesetzt."""
    x = reihe(werte, minimum=5)
    fig, (ax,) = _rahmen(titel, untertitel or (f"n = {len(x)}" if titel else ""), 1, 4.6, rechts=0.95)
    kanten = _kanten(x, usg, osg)
    h, _ = np.histogram(x, kanten)
    b = np.diff(kanten)
    mitte = kanten[:-1] + b / 2
    aussen = (mitte < (-np.inf if usg is None else usg)) | (mitte > (np.inf if osg is None else osg))
    ax.bar(kanten[:-1], h, width=b, align="edge", color=np.where(aussen, SIGNAL, REIHEN[0]), ec=FLAECHE, lw=1.6, zorder=3)
    grenzen = [(v, t) for v, t in ((usg, "USG"), (osg, "OSG"), (ziel, "Ziel")) if v is not None]
    alle = [x.min(), x.max()] + [v for v, _ in grenzen]
    r = max(alle) - min(alle)
    ax.set_xlim(min(alle) - 0.07 * r, max(alle) + 0.07 * r)
    ax.set_ylim(0, h.max() * 1.18)
    for v, t in grenzen:
        ax.axvline(v, color=TINTE2, lw=1.5, ls=(0, (4, 2.7)), zorder=4)
        ax.text(v, h.max() * 1.18, f"{t} {zahl(v)}", ha="center", va="bottom", fontsize=9.5, color=TINTE2)
    ax.set_xlabel(einheit)
    ax.set_ylabel("Anzahl")
    ax.xaxis.set_major_formatter(lambda v, _: zahl(v))
    return fig


def boxplot(gruppen: dict, titel: str, untertitel="", ylabel="", hervorheben: str | None = None):
    """Gruppen vergleichen: Boxplot plus Einzelwerte bei höchstens 60 je Gruppe."""
    namen = [str(k) for k in gruppen]
    g = [reihe(v, k, 3) for k, v in zip(namen, gruppen.values())]
    fig, (ax,) = _rahmen(titel, untertitel, 1, 4.8, rechts=0.95)
    rng = np.random.default_rng(1)
    for i, (n, v) in enumerate(zip(namen, g)):
        f = REIHEN[0] if hervorheben in (None, n) else ZURUECK
        klein = len(v) <= 60
        ax.boxplot([v], positions=[i], widths=0.36, patch_artist=True, showfliers=not klein, manage_ticks=False,
                   boxprops=dict(facecolor=matplotlib.colors.to_rgba(f, 0.18), edgecolor=f, lw=1.5), medianprops=dict(color=TINTE, lw=2), whiskerprops=dict(color=f, lw=1.5), capprops=dict(color=f, lw=1.5),
                   flierprops=dict(marker="o", ms=5, mfc=f, mec=FLAECHE))
        if klein:
            ax.plot(i + rng.uniform(-0.1, 0.1, len(v)), v, "o", ms=5, color=f, alpha=0.75, mec=FLAECHE, mew=0.7, zorder=3)
        ax.text(i + 0.22, np.median(v), zahl(float(np.median(v))), va="center", fontsize=10)
    ax.set_xticks(range(len(g)), [f"{n}\nn = {len(v)}" for n, v in zip(namen, g)], color=TINTE)
    ax.set_xlim(-0.6, len(g) - 0.4)
    ax.set_ylabel(ylabel)
    return fig


def boxplot_reihe(merkmale: dict[str, dict], titel: str, untertitel="", ylabel="", usg=None, osg=None, hervorheben: str | None = None):
    """Dieselben Werte nach mehreren Merkmalen geschichtet, nebeneinander auf gleicher Skala."""
    m = {str(k): {str(a): reihe(b, f"{k} {a}", 3) for a, b in g.items()} for k, g in merkmale.items()}
    if not 2 <= len(m) <= 4:
        raise DatenFehler("Boxplots nebeneinander: 2 bis 4 Merkmale angeben.")
    fig, (erste,) = _rahmen(titel, untertitel, 1, 4.8, rechts=0.97)
    gs = erste.get_subplotspec().subgridspec(1, len(m), width_ratios=[max(len(g), 3) for g in m.values()], wspace=0.08)
    erste.remove()
    alle = np.concatenate([v for g in m.values() for v in g.values()])
    r = np.ptp(alle) or 1.0
    ax0 = None
    for i, (k, g) in enumerate(m.items()):
        ax = fig.add_subplot(gs[0, i], sharey=ax0)
        ax0 = ax0 or ax
        f = REIHEN[0] if hervorheben in (None, k) else ZURUECK
        for j, v in enumerate(g.values()):
            ax.boxplot([v], positions=[j], widths=0.5, patch_artist=True, manage_ticks=False, boxprops=dict(facecolor=matplotlib.colors.to_rgba(f, 0.18), edgecolor=f, lw=1.5), medianprops=dict(color=TINTE, lw=2),
                       whiskerprops=dict(color=f, lw=1.5), capprops=dict(color=f, lw=1.5), flierprops=dict(marker="o", ms=4, mfc=f, mec=FLAECHE))
        ax.set_xticks(range(len(g)), [f"{a}\nn = {len(v)}" for a, v in g.items()], color=TINTE, fontsize=9.5)
        ax.set_xlim(-0.6, len(g) - 0.4)
        ax.set_title(k, fontsize=12, fontweight="bold", loc="left", color=TINTE if hervorheben in (None, k) else TINTE2)
        ax.yaxis.grid(True, color=GITTER, lw=0.8)
        ax.set_axisbelow(True)
        for v in (usg, osg):
            if v is not None:
                ax.axhline(v, color=TINTE2, lw=1.3, ls=(0, (4, 2.7)), zorder=1)
        if i:
            ax.tick_params(axis="y", labelleft=False, length=0)
            ax.spines["left"].set_visible(False)
    ax0.set_ylim(min(alle.min(), usg if usg is not None else np.inf) - 0.06 * r, max(alle.max(), osg if osg is not None else -np.inf) + 0.06 * r)
    ax0.yaxis.set_major_formatter(lambda v, _: zahl(v))
    ax0.set_ylabel(ylabel)
    return fig


def streudiagramm(x, y, titel: str, untertitel="", xlabel="", ylabel="", gerade=True):
    a, b = reihe(x, "x", 3), reihe(y, "y", 3)
    if len(a) != len(b):
        raise DatenFehler("x und y sind verschieden lang.")
    fig, (ax,) = _rahmen(titel, untertitel or f"n = {len(a)}", 1, 4.8, rechts=0.95)
    ax.plot(a, b, "o", ms=8, color=REIHEN[0], alpha=0.8, mec=FLAECHE, mew=1, zorder=3)
    if gerade:
        from .regression import linear

        m = linear(b, {"x": a})
        k0, k1 = m["koeffizienten"]["const"]["wert"], m["koeffizienten"]["x"]["wert"]
        xs = np.array([a.min(), a.max()])
        ax.plot(xs, k0 + k1 * xs, color=TINTE2, lw=2, zorder=2)
        ax.text(1, 1.02, f"R² = {m['r2']:.2f}", transform=ax.transAxes, ha="right", fontsize=10, color=TINTE2)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.xaxis.set_major_formatter(lambda v, _: zahl(v))
    return fig


def _mit_zeichen() -> list[str]:
    """Verwendete Schrift, dazu eine mit ✔ und ✕ als Ersatz für fehlende Zeichen."""
    from matplotlib import font_manager as fm

    return [fm.FontProperties(fname=fm.findfont(fm.FontProperties())).get_name(), "DejaVu Sans"]


def _umbruch(text, breite, zeilen=2):
    """Längere Texte sind ein Fehler statt still gekürzt."""
    import textwrap

    z = textwrap.wrap(text, breite)
    if len(z) > zeilen:
        raise DatenFehler(f"Ursache kürzer fassen (höchstens etwa {zeilen * breite} Zeichen): {text}")
    return "\n".join(z)


def ishikawa(problem: str, ursachen: dict[str, list], titel: str, untertitel="Mögliche Ursachen. Bestätigt wird erst mit Daten."):
    """Ursache-Wirkungs-Diagramm. Ursache = Text oder (Text, Status) mit Status offen, bestaetigt, verworfen."""
    import textwrap

    if not 2 <= len(ursachen) <= 8:
        raise DatenFehler("2 bis 8 Kategorien verwenden.")
    dicht = max(len(v) for v in ursachen.values())
    if dicht > 6:
        raise DatenFehler("Höchstens 6 Ursachen je Kategorie. Zusammenfassen oder aufteilen.")
    paare = -(-len(ursachen) // 2)
    if titel:
        fig = plt.figure(figsize=(12, 6.2))
        fig.text(0.03, 0.965, titel, fontsize=15, fontweight="bold", va="top")
        fig.text(0.03, 0.905, untertitel, fontsize=10.5, color=TINTE2, va="top")
        ax = fig.add_axes([0.02, 0.07, 0.96, 0.78])
        pt = 10
    else:  # Folie: ganze Fläche nutzen, Schrift so gross wie die Anzahl Ursachen erlaubt
        fig = plt.figure(figsize=(12, 4.5))
        ax = fig.add_axes([0.005, 0.01, 0.99, 0.98])
        pt = 10 if dicht > 3 or paare > 3 else 11.5 if dicht == 3 else 13.5
    ax.axis("off")
    ax.set_xlim(0, 12)
    ax.set_ylim(-3, 3)
    ax.plot([0.2, 9.9], [0, 0], color=TINTE, lw=2.5, solid_capstyle="round")
    ax.text(10.95, 0, textwrap.fill(problem, 17), ha="center", va="center", fontsize=max(11.5, pt), fontweight="bold", bbox=dict(boxstyle="round,pad=0.5", fc="#eef4fc", ec=REIHEN[0], lw=1.5))
    br = 9.4 / paare
    texte = [("" if isinstance(u, str) or u[1] == "offen" else "✔ ") + (u if isinstance(u, str) else u[0]) for v in ursachen.values() for u in v]
    breite_bei = lambda p: max(14, int((br * 9.5 - 4) * 10 / p) + (2 if p > 10 else 0))
    while pt > 10 and any(len(textwrap.wrap(t, breite_bei(pt))) > 2 for t in texte):
        pt -= 0.5
    zeichen = breite_bei(pt)
    status_da, schrift = set(), _mit_zeichen()
    for i, (kat, liste) in enumerate(ursachen.items()):
        oben = 1 if i % 2 == 0 else -1
        xf = 0.4 + (i // 2 + 1) * br
        xk = xf - 0.75
        ax.plot([xk, xf], [2.35 * oben, 0], color=TINTE2, lw=1.5)
        ax.text(xk, 2.62 * oben, kat, ha="center", va="center", fontsize=max(11.5, pt + 0.5), fontweight="bold")
        for j, u in enumerate(liste):
            text, status = (u, "offen") if isinstance(u, str) else u
            if status not in {"offen", "bestaetigt", "verworfen"}:
                raise DatenFehler(f"Unbekannter Status: {status}")
            status_da.add(status)
            t = 0.12 + 0.76 * (j + 0.5) / max(dicht, 2 if pt > 12 else 3)
            y, x = 2.35 * oben * (1 - t), xk + 0.75 * t
            ax.plot([x - 0.22, x], [y, y], color=ACHSE, lw=1.2)
            mark = {"offen": "", "bestaetigt": "✔ ", "verworfen": "✕ "}[status]
            ax.text(x - 0.28, y, _umbruch(mark + text, zeichen), ha="right", va="center", linespacing=1.05, fontsize=pt, color=TINTE2 if status == "verworfen" else TINTE, fontweight="bold" if status == "bestaetigt" else "normal", family=schrift)
    if status_da - {"offen"}:
        ax.text(0.2, -2.98, "✔ mit Daten bestätigt    ✕ verworfen    ohne Zeichen: offen", fontsize=max(9.5, pt - 2.5), color=TINTE2, family=schrift, va="bottom")
    return fig


def wertstrom(e: dict, titel: str, untertitel=""):
    """Wertstrom aus lean.wertstrom: Bestand, Schritte und Zeitleiste."""
    import textwrap

    s = e["schritte"]
    if len(s) > 8:
        raise DatenFehler("Höchstens 8 Schritte je Bild. Schritte zusammenfassen.")
    n = len(s)
    fig = plt.figure(figsize=(max(9, 1.9 * n + 2.4), 5.4))
    fig.text(0.03, 0.96, titel, fontsize=15, fontweight="bold", va="top")
    fig.text(0.03, 0.89, untertitel or f"Taktzeit {zahl(e['taktzeit_min'])} min", fontsize=10.5, color=TINTE2, va="top")
    ax = fig.add_axes([0.02, 0.04, 0.96, 0.79])
    ax.axis("off")
    ax.set_xlim(0, n + 0.75)
    ax.set_ylim(0, 4.2)
    for i, p in enumerate(s + [None]):
        best = p["bestand_davor"] if p else e["bestand_fertig"]
        tage = p["wartezeit_tage"] if p else e["wartezeit_fertig_tage"]
        x = i + 0.2
        if best:
            ax.plot([x - 0.11, x + 0.11, x, x - 0.11], [2.75, 2.75, 3.2, 2.75], color=REIHEN[1], lw=1.8, solid_joinstyle="round")
            ax.text(x, 2.62, f"{zahl(best)} Stk.", ha="center", va="top", fontsize=9.5)
        ax.plot([i, i + 0.4 if p else i + 0.4], [0.95, 0.95], color=TINTE2, lw=1.6)
        ax.text(x, 1.02, f"{zahl(tage)} Tage" if tage else "0", ha="center", va="bottom", fontsize=9.5, color=TINTE2)
        if not p:
            continue
        eng = p["name"] == e["engpass"]
        ueber = p["auslastung_prozent"] > 100
        f = SIGNAL if ueber else REIHEN[0] if eng else ACHSE
        ax.add_patch(matplotlib.patches.FancyBboxPatch((i + 0.44, 2.0), 0.52, 1.6, boxstyle="round,pad=0,rounding_size=0.04", fc="#eef4fc" if eng and not ueber else FLAECHE, ec=f, lw=2 if eng or ueber else 1.4))
        ax.text(i + 0.7, 3.42, textwrap.fill(p["name"], 13), ha="center", va="top", fontsize=10.5, fontweight="bold", linespacing=1.05)
        ax.text(i + 0.7, 2.48, f"{zahl(p['bearbeitungszeit_min'])} min\n{p['auslastung_prozent']:.0f} % Takt", ha="center", va="center", fontsize=9, color=TINTE2, linespacing=1.3)
        if eng or ueber:
            ax.text(i + 0.7, 3.72, " und ".join(x for x, ja in (("Engpass", eng), ("über Takt", ueber)) if ja), ha="center", fontsize=9.5, fontweight="bold")
        ax.plot([i + 0.4, i + 0.4, i + 1, i + 1], [0.95, 0.55, 0.55, 0.95], color=TINTE2, lw=1.6)
        ax.text(i + 0.7, 0.48, f"{zahl(p['bearbeitungszeit_min'])} min", ha="center", va="top", fontsize=9.5, color=TINTE2)
    ax.text(0, 0.02, f"Durchlaufzeit {zahl(e['durchlaufzeit_tage'])} Arbeitstage, davon {zahl(e['wertschoepfend_min'])} min wertschöpfend ({e['wertschoepfend_prozent']:.2f} %)", fontsize=11, fontweight="bold")
    return fig
