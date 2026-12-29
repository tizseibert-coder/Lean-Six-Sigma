"""Wertstrom, Taktzeit und Durchlaufzeit."""
from __future__ import annotations

from pathlib import Path

import yaml

from .daten import DatenFehler


def _positiv(x, name, null=False):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or x < 0 or (x == 0 and not null):
        raise DatenFehler(f"{name}: Zahl {'ab 0' if null else 'grösser als 0'} nötig, vorhanden {x!r}.")
    return float(x)


def lade(pfad) -> dict:
    p = Path(pfad)
    if not p.exists():
        raise DatenFehler(f"Datei nicht gefunden: {p}")
    d = yaml.safe_load(p.read_text(encoding="utf-8"))
    if not isinstance(d, dict) or not d.get("schritte"):
        raise DatenFehler("Wertstrom braucht 'kunde' und 'schritte'. Vorlage: vorlagen/wertstrom.yaml")
    return d


def wertstrom(d: dict) -> dict:
    """Alle Zeiten in Minuten Arbeitszeit. Wartezeit = Bestand geteilt durch Kundenbedarf (Little)."""
    k = d.get("kunde") or {}
    bedarf = _positiv(k.get("bedarf_pro_tag"), "kunde.bedarf_pro_tag")
    arbeit = _positiv(k.get("arbeitszeit_min_pro_tag"), "kunde.arbeitszeit_min_pro_tag")
    takt = arbeit / bedarf
    schritte, warten, bearb, wert = [], 0.0, 0.0, 0.0
    for i, s in enumerate(d["schritte"], 1):
        n = str(s.get("name") or f"Schritt {i}")
        t = _positiv(s.get("bearbeitungszeit_min"), f"{n}: bearbeitungszeit_min")
        ws = _positiv(s.get("wertschoepfend_min", 0) or 0, f"{n}: wertschoepfend_min", True)
        if ws > t:
            raise DatenFehler(f"{n}: Wertschöpfende Zeit ist grösser als die Bearbeitungszeit.")
        best = _positiv(s.get("bestand_davor", 0) or 0, f"{n}: bestand_davor", True)
        ruest = _positiv(s.get("ruestzeit_min", 0) or 0, f"{n}: ruestzeit_min", True)
        los = _positiv(s.get("losgroesse", 1), f"{n}: losgroesse")
        vf = _positiv(s.get("verfuegbarkeit", 1), f"{n}: verfuegbarkeit")
        plaetze = _positiv(s.get("plaetze", 1), f"{n}: plaetze")
        if vf > 1:
            raise DatenFehler(f"{n}: Verfügbarkeit als Anteil bis 1 angeben, z. B. 0.85.")
        eff = (t + ruest / los) / vf / plaetze
        w = best * takt
        warten, bearb, wert = warten + w, bearb + t, wert + ws
        schritte.append({"name": n, "bearbeitungszeit_min": t, "takt_effektiv_min": eff, "auslastung_prozent": 100 * eff / takt, "bestand_davor": best, "wartezeit_tage": best / bedarf})
    w_ende = _positiv(d.get("bestand_fertig", 0) or 0, "bestand_fertig", True)
    warten += w_ende * takt
    dlz = warten + bearb
    eng = max(schritte, key=lambda s: s["takt_effektiv_min"])
    zu = [s["name"] for s in schritte if s["auslastung_prozent"] > 100]
    gross = max(schritte, key=lambda s: s["bestand_davor"])
    warn = ["Bestände sind eine Momentaufnahme. An mehreren Tagen zählen oder einen Mittelwert verwenden."]
    if zu:
        warn.insert(0, f"Über der Taktzeit: {', '.join(zu)}. Der Kundenbedarf ist so nicht in der normalen Arbeitszeit lieferbar.")
    if wert == 0:
        warn.append("Keine wertschöpfende Zeit angegeben; der Anteil ist deshalb 0.")
    return {"taktzeit_min": takt, "durchlaufzeit_min": dlz, "durchlaufzeit_tage": dlz / arbeit, "bearbeitungszeit_min": bearb, "wertschoepfend_min": wert, "wertschoepfend_prozent": 100 * wert / dlz,
            "engpass": eng["name"], "bestand_fertig": w_ende, "wartezeit_fertig_tage": w_ende / bedarf, "schritte": schritte, "warnungen": warn,
            "aussage": f"Durchlaufzeit {dlz / arbeit:.1f} Arbeitstage, davon {wert:.0f} Minuten wertschöpfend ({100 * wert / dlz:.2f} %). Engpass: {eng['name']} ({eng['auslastung_prozent']:.0f} % der Taktzeit)."
                       + (f" Grösster Bestand vor {gross['name']}." if gross["bestand_davor"] else "")}
