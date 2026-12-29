"""Projektideen vergleichen: Ausschlusskriterien, gewichtete Bewertung, Stabilität der Rangfolge."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .daten import DatenFehler, zahlen

# Gewicht je Kriterium, Bewertung 1 (schlecht) bis 5 (gut)
GEWICHTE = {"nutzen": 5, "strategie": 3, "daten": 4, "einfluss": 4, "dauer": 3, "risiko": 2}
# Muss mit ja beantwortet sein, sonst kein DMAIC-Projekt
MUSS = {"sponsor": "kein Sponsor", "messbar": "Problem nicht messbar", "ursache_unbekannt": "Ursache oder Lösung schon bekannt: direkt umsetzen statt DMAIC"}


def _ja(x) -> bool | None:
    s = str(x).strip().lower()
    return True if s in {"ja", "j", "1", "true", "x"} else False if s in {"nein", "n", "0", "false"} else None


def bewerte(df: pd.DataFrame, gewichte: dict[str, float] | None = None) -> dict:
    g = gewichte or GEWICHTE
    fehlt = [c for c in ["idee", *MUSS, *g] if c not in df]
    if fehlt:
        raise DatenFehler(f"Spalten fehlen: {', '.join(fehlt)}. Vorlage: vorlagen/ideen.csv")
    if df["idee"].isna().any() or df["idee"].duplicated().any():
        raise DatenFehler("Jede Idee braucht einen eigenen Namen.")
    if any(v < 0 for v in g.values()) or sum(g.values()) <= 0:
        raise DatenFehler("Gewichte müssen ab 0 sein und zusammen grösser als 0.")
    raus, offen, drin = {}, {}, []
    for i, z in df.iterrows():
        a = {m: _ja(z[m]) for m in MUSS}
        gruende = [MUSS[m] for m, v in a.items() if v is False]
        fragen = [m for m, v in a.items() if v is None] + [k for k in g if pd.isna(z[k]) or str(z[k]).strip() == ""]
        if gruende:
            raus[z["idee"]] = gruende
        elif fragen:
            offen[z["idee"]] = fragen
        else:
            drin.append(i)
    if not drin:
        return {"rangliste": [], "ausgeschlossen": raus, "angaben_fehlen": offen, "aussage": "Keine Idee ist bewertbar.", "warnungen": []}
    t = df.loc[drin].reset_index(drop=True)
    w = np.column_stack([zahlen(t, k) for k in g])
    if ((w < 1) | (w > 5)).any():
        raise DatenFehler("Bewertungen müssen zwischen 1 und 5 liegen.")
    v = np.array(list(g.values()), float)
    punkte = w @ (v / v.sum())
    # Wie oft bleibt eine Idee vorn, wenn die Gewichte um bis zu 50 % schwanken?
    rng = np.random.default_rng(1)
    vs = v * rng.uniform(0.5, 1.5, (4000, len(v)))
    p = w @ (vs / vs.sum(1, keepdims=True)).T
    vorn = np.bincount(p.argmax(0), minlength=len(t)) / 4000 * 100
    ordnung = np.argsort(-punkte, kind="stable")
    liste = [{"rang": r + 1, "idee": t["idee"][i], "punkte": float(punkte[i]), "vorn_prozent": float(vorn[i])} for r, i in enumerate(ordnung)]
    warn = []
    if len(liste) > 1 and liste[0]["vorn_prozent"] < 70:
        warn.append(f"Rangfolge ist knapp: {liste[0]['idee']} liegt nur in {liste[0]['vorn_prozent']:.0f} % der Gewichtungen vorn. Mit dem Sponsor entscheiden, nicht nach Punkten.")
    schwach = [k for k, x in zip(g, w[ordnung[0]]) if x <= 2]
    if schwach:
        warn.append(f"Schwachstelle der vordersten Idee: {', '.join(schwach)}. Vor dem Start klären.")
    if offen:
        warn.append("Ideen mit fehlenden Angaben sind nicht bewertet und können noch vorne liegen.")
    return {"rangliste": liste, "ausgeschlossen": raus, "angaben_fehlen": offen, "aussage": f"Vorn liegt «{liste[0]['idee']}» mit {liste[0]['punkte']:.1f} von 5 Punkten.", "warnungen": warn}
