"""Risiken (FMEA) und Projektnutzen."""
from __future__ import annotations

import pandas as pd

from .daten import DatenFehler, zahlen


def fmea(df: pd.DataFrame) -> dict:
    """Risiken ordnen. Hohe Bedeutung geht vor, die Risikoprioritätszahl (RPZ) kommt danach."""
    sp = ["schritt", "fehler", "folge", "ursache", "bedeutung", "auftreten", "entdeckung"]
    fehlt = [c for c in sp if c not in df]
    if fehlt:
        raise DatenFehler(f"Spalten fehlen: {', '.join(fehlt)}. Vorlage: vorlagen/fmea.csv")
    if df[sp].isna().any().any():
        raise DatenFehler("Alle Zeilen brauchen Schritt, Fehler, Folge, Ursache und drei Bewertungen.")
    b, a, e = (zahlen(df, c) for c in sp[4:])
    for s in (b, a, e):
        if ((s < 1) | (s > 10) | (s != s.round())).any():
            raise DatenFehler(f"{s.name}: ganze Zahlen von 1 bis 10 verwenden.")
    rpz = b * a * e
    ohne = pd.Series([True] * len(df), index=df.index)
    if "massnahme" in df:
        ohne = df["massnahme"].isna() | (df["massnahme"].astype(str).str.strip() == "")
    if "verantwortlich" in df:
        ohne |= df["verantwortlich"].isna()
    stufe = pd.Series("beobachten", index=df.index)
    stufe[(rpz >= 100) | ((b >= 7) & (a >= 4))] = "handeln"
    stufe[(b >= 9) & (a >= 2)] = "zuerst handeln"
    rang = stufe.map({"zuerst handeln": 0, "handeln": 1, "beobachten": 2})
    o = pd.DataFrame({"r": rang, "b": -b, "z": -rpz}).sort_values(["r", "b", "z"], kind="stable").index
    liste = [{"schritt": df.schritt[i], "fehler": df.fehler[i], "ursache": df.ursache[i], "bedeutung": int(b[i]), "rpz": int(rpz[i]), "stufe": stufe[i], "massnahme_fehlt": bool(ohne[i] and rang[i] < 2)} for i in o]
    n = sum(x["massnahme_fehlt"] for x in liste)
    return {"risiken": liste, "aussage": f"{int((rang < 2).sum())} von {len(df)} Risiken brauchen eine Massnahme, bei {n} fehlt Massnahme oder verantwortliche Person.",
            "warnungen": ["Die Einstufung ist eine einfache Faustregel dieses Repos. Verlangt der Kunde ein bestimmtes FMEA-Verfahren, dessen Tabellen verwenden.",
                          "Die RPZ multipliziert Rangzahlen; gleiche Werte bedeuten nicht gleiches Risiko."]}


ARTEN = {"zahlungswirksam": "senkt Ausgaben oder erhöht Einnahmen", "kapazitaet": "setzt Zeit frei; zählt erst als Geld, wenn sie genutzt oder abgebaut wird", "vermieden": "verhindert künftige Kosten"}


def nutzen(unterschied: float, menge: float, satz: float, art: str, von: float | None = None, bis: float | None = None, kosten: float = 0, laufend: float = 0) -> dict:
    """Jährlicher Nutzen = Verbesserung je Vorgang x Vorgänge pro Jahr x CHF je Einheit."""
    if art not in ARTEN:
        raise DatenFehler(f"Art des Nutzens angeben: {', '.join(ARTEN)}")
    if menge <= 0 or satz <= 0 or kosten < 0 or laufend < 0:
        raise DatenFehler("Menge und Satz müssen grösser als 0 sein, Kosten ab 0.")
    if (von is None) != (bis is None):
        raise DatenFehler("--von und --bis zusammen angeben.")
    if von is not None and not von <= unterschied <= bis:
        raise DatenFehler("Die Verbesserung muss zwischen --von und --bis liegen. Verbesserung positiv angeben.")
    j = unterschied * menge * satz - laufend
    b = [von * menge * satz - laufend, bis * menge * satz - laufend] if von is not None else None
    warn = [f"Art «{art}»: {ARTEN[art]}.", "Der Nutzen gilt erst als bestätigt, wenn Finanzen oder Sponsor den Rechenweg abgenommen haben."]
    if b is None:
        warn.append("Kein Bereich angegeben: Mit --von und --bis die Unsicherheit der Verbesserung mitrechnen.")
    elif b[0] <= 0:
        warn.append("Der Bereich schliesst einen Nutzen von 0 ein.")
    t = f"Nutzen rund CHF {j:,.0f} pro Jahr".replace(",", "'")
    if b:
        t += f" (Bereich CHF {b[0]:,.0f} bis {b[1]:,.0f})".replace(",", "'")
    return {"aussage": t + f", {art}.", "nutzen_pro_jahr_chf": j, "bereich_chf": b, "einmalige_kosten_chf": kosten, "amortisation_monate": kosten / j * 12 if j > 0 and kosten else None,
            "rechenweg": f"{unterschied} x {menge} x {satz} CHF - {laufend} CHF laufende Kosten", "warnungen": warn}
