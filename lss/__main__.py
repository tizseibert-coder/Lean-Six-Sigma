"""Befehlszeile: python -m lss <befehl> --help"""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np

from . import auswahl, bewertung, daten, fallzahl, faehigkeit, hypothesen, lean, lernen, msa, projekt, regelkarten, regression
from .daten import DatenFehler, lade, zahlen


def _json(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def _bereinige(o):
    if isinstance(o, dict):
        return {str(k): _bereinige(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_bereinige(v) for v in o]
    if isinstance(o, (float, np.floating)):
        return None if not np.isfinite(o) else float(f"{o:.6g}")
    return o


def _lernen(a):
    if a.aktion == "themen":
        for k, (titel, skill) in lernen.THEMEN.items():
            print(f"{k:18} {titel} ({skill})")
    elif a.aktion == "stand":
        e = lernen.stand(a.ablage)
        if a.json:
            return ausgabe(e, True)
        print("ERGEBNIS:", e["aussage"])
        for x in e["themen"]:
            print(f"  {x['thema']:18} {x['stufe']:20} zuletzt {x['zuletzt_richtig']} richtig")
        for w in e["warnungen"]:
            print("ACHTUNG:", w)
    elif a.aktion == "quiz":
        e = lernen.quiz(a.anzahl, a.thema, a.seed, a.ablage, a.fragen)
        print(f"QUIZ: {e['datei']} (enthält die Lösungen, nicht vorher öffnen)")
        if len(e["fragen"]) < e["gewuenscht"]:
            print(f"ACHTUNG: Zu dieser Auswahl gibt es nur {len(e['fragen'])} Fragen.")
        for i, q in enumerate(e["fragen"], 1):
            print(f"\n{i}. {q['frage']}")
            for k, v in q["antworten"].items():
                print(f"   {k}) {v}")
    else:
        if not a.quizdatei or not a.antworten:
            raise DatenFehler('Quizdatei und --antworten="1a 2c 3-" angeben.')
        e = lernen.auswerten(a.quizdatei, a.antworten)
        if a.json:
            return ausgabe(e, True)
        print("ERGEBNIS:", e["aussage"])
        for x in e["ergebnis"]:
            print(f"\n{x['nr']}. {'richtig' if x['richtig'] else 'FALSCH'} [{x['thema']}] {x['frage']}")
            if not x["richtig"]:
                print(f"   deine Antwort: {x['gegeben']}\n   richtig: {x['loesung']}")
            print(f"   {x['erklaerung']}")


def ausgabe(d: dict, als_json: bool):
    d = _bereinige(d)
    if als_json:
        print(json.dumps(d, ensure_ascii=False, indent=2, default=_json))
        return
    if d.get("aussage"):
        print("ERGEBNIS:", d["aussage"])
    for w in d.get("warnungen", []):
        print("ACHTUNG:", w)
    print("WERTE:")
    for k, v in d.items():
        if k not in {"aussage", "warnungen"}:
            print(f"  {k}: {json.dumps(v, ensure_ascii=False, default=_json)}")


def _tabelle(a):
    df = lade(a.datei)
    if getattr(a, "ohne_zeilen", None):
        try:
            weg = sorted({int(x) for x in a.ohne_zeilen.split(",")})
        except ValueError:
            raise DatenFehler("--ohne-zeilen als Zahlen mit Komma angeben, z. B. 5,12") from None
        if weg[0] < 2 or weg[-1] > len(df) + 1:
            raise DatenFehler(f"--ohne-zeilen: Zeilen 2 bis {len(df) + 1} möglich (Zeile 1 ist die Kopfzeile).")
        print(f"GEGENPROBE ohne Dateizeile {', '.join(map(str, weg))}. Immer zusammen mit dem Ergebnis aus allen Daten berichten.")
        df = df.drop(index=[z - 2 for z in weg])
    if getattr(a, "zeit", None):
        if a.zeit not in df:
            raise DatenFehler(f"Spalte '{a.zeit}' fehlt.")
        import pandas as pd

        try:
            schluessel = zahlen(df, a.zeit)
        except DatenFehler:
            s = df[a.zeit].astype(str)
            iso = s.str.match(r"^\d{4}-").all()
            schluessel = pd.to_datetime(s, dayfirst=not iso, format="ISO8601" if iso else "mixed", errors="coerce")
        if schluessel.isna().any():
            raise DatenFehler(f"Spalte '{a.zeit}' enthält nicht lesbare Zeitangaben.")
        df = df.loc[schluessel.sort_values(kind="stable").index].reset_index(drop=True)
    return df


def _wert(df, spalte):
    s = zahlen(df, spalte)
    if s.isna().any():
        raise DatenFehler(f"Spalte '{spalte}': {int(s.isna().sum())} von {len(s)} Werten fehlen. Erst klären, warum; danach bewusst bereinigen.")
    return s


def _gruppen(a):
    df = _tabelle(a)
    w = _wert(df, a.wert)
    if a.gruppe not in df:
        raise DatenFehler(f"Spalte '{a.gruppe}' fehlt.")
    if df[a.gruppe].isna().any():
        raise DatenFehler(f"Spalte '{a.gruppe}' hat Lücken.")
    return {str(k): w[df[a.gruppe] == k].to_numpy() for k in dict.fromkeys(df[a.gruppe])}


def _bild(a, bau):
    if a.bild:
        if not a.titel:
            raise DatenFehler("Ein Bild braucht --titel mit der Aussage des Diagramms.")
        from . import diagramme

        print("BILD:", diagramme.speichere(bau(diagramme), a.bild))


def _karten_dict(e):
    warn = list(e.warnungen)
    sig = [f"{k.name}: Regel {r} ({regelkarten.REGELN[r]}) bei Punkt {', '.join(str(i + 1) for i in idx)}" for k in e.karten for r, idx in k.signale.items() if idx]
    phasen = []
    for k in e.karten:
        for p in dict.fromkeys(k.phase):
            i = np.flatnonzero(k.phase == p)
            fest = np.ptp(k.og[i]) < 1e-12
            phasen.append({"karte": k.name, "phase": p or None, "n": len(i), "mitte": k.mitte[i[0]], "ug": k.ug[i[0]] if fest else "je Punkt", "og": k.og[i[0]] if fest else "je Punkt"})
    return {"karte": e.art, "stabil": e.stabil, "grenzen": phasen, "signale": sig,
            "aussage": "Keine Signale: Der Prozess ist stabil im Sinn der geprüften Regeln." if e.stabil else "Signale vorhanden: Besondere Ursachen suchen.", "warnungen": warn}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="lss", description="Geprüfte Auswertungen für Lean-Six-Sigma-Projekte")
    s = p.add_subparsers(dest="befehl", required=True)

    def neu(name, hilfe, datei=True, bild=False, **k):
        q = s.add_parser(name, help=hilfe, description=hilfe, **k)
        q.add_argument("--json", action="store_true")
        if datei:
            q.add_argument("datei")
        if bild:
            q.add_argument("--bild", help="Zieldatei .png, .svg oder .pdf")
            q.add_argument("--titel", help="Aussage des Diagramms als ganzer Satz")
            q.add_argument("--untertitel", default="", help="Was, Fallzahl, Zeitraum, Quelle")
        return q

    q = neu("lernen", "Übungsfragen stellen, auswerten und Lernstand zeigen", datei=False)
    q.add_argument("aktion", choices=["themen", "quiz", "auswerten", "stand"])
    q.add_argument("quizdatei", nargs="?", help="bei auswerten: die angelegte Quizdatei")
    q.add_argument("--anzahl", type=int, default=10)
    q.add_argument("--thema", action="append", help="mehrfach möglich")
    q.add_argument("--seed", type=int, help="gleiche Zahl, gleiches Quiz")
    q.add_argument("--ablage", default="privat/lernen", help="Ordner für Quiz und Lernstand")
    q.add_argument("--fragen", action="append", default=[], help="zusätzliche Fragendatei")
    q.add_argument("--antworten", help='zum Beispiel "1a 2c 3-"')
    q = neu("ansehen", "Spalten, Lücken und Kennwerte einer Datei zeigen")
    q = neu("regelkarte", "Stabilität prüfen", bild=True)
    q.add_argument("--art", choices=["imr", "xbar", "p", "np", "c", "u"], default="imr")
    q.add_argument("--wert", required=True, help="Messwert oder Anzahl")
    q.add_argument("--umfang", help="Spalte mit geprüfter Menge (p, np, u)")
    q.add_argument("--gruppe", help="Spalte der Untergruppe (xbar)")
    q.add_argument("--phase", help="Spalte mit vorher/nachher")
    q.add_argument("--zeit", help="Spalte zum Sortieren")
    q.add_argument("--regeln", default="1,2", help="Regelnummern, z. B. 1,2,3,5,6. Mehr Regeln = mehr Fehlalarme")
    q.add_argument("--einheit", default="")
    q = neu("faehigkeit", "Stabilität, Verteilung und Fähigkeit", bild=True)
    q.add_argument("--wert", required=True)
    q.add_argument("--usg", type=float)
    q.add_argument("--osg", type=float)
    q.add_argument("--ziel-cpk", type=float, default=1.33)
    q.add_argument("--signale-geklaert", metavar="GRUND", help="Begründung, wenn Signale untersucht und unbedenklich sind")
    q.add_argument("--gruppe")
    q.add_argument("--zeit")
    q.add_argument("--einheit", default="")
    q = neu("gage", "Gage R&R, gekreuzt")
    for x in ("teil", "pruefer", "wert"):
        q.add_argument(f"--{x}", required=True)
    q.add_argument("--toleranz", type=float)
    q = neu("typ1", "Messmittelfähigkeit an einem Referenzteil")
    q.add_argument("--wert", required=True)
    q.add_argument("--referenz", type=float, required=True)
    q.add_argument("--toleranz", type=float, required=True)
    q = neu("attributiv", "Attributive Messsystemanalyse")
    for x in ("teil", "pruefer", "urteil"):
        q.add_argument(f"--{x}", required=True)
    q.add_argument("--referenz")
    q = neu("vergleich", "2 oder mehr Gruppen vergleichen", bild=True)
    q.add_argument("--wert", required=True)
    q.add_argument("--gruppe", required=True)
    q.add_argument("--einheit", default="")
    q = neu("sollwert", "Mittelwert mit einem festen Sollwert vergleichen")
    q.add_argument("--wert", required=True)
    q.add_argument("--soll", type=float, required=True)
    q = neu("gepaart", "Vorher/nachher an denselben Teilen")
    q.add_argument("--vorher", required=True)
    q.add_argument("--nachher", required=True)
    q = neu("anteile", "Zwei Fehleranteile vergleichen", datei=False)
    for x in ("k1", "n1", "k2", "n2"):
        q.add_argument(f"--{x}", type=int, required=True)
    q.add_argument("--name1", default="vorher")
    q.add_argument("--name2", default="nachher")
    q = neu("zusammenhang", "Chi-Quadrat-Test zweier Kategorien")
    q.add_argument("--zeile", required=True)
    q.add_argument("--spalte", required=True)
    q = neu("regression", "Lineare oder logistische Regression")
    q.add_argument("--y", required=True)
    q.add_argument("--x", required=True, help="Spalten, mit Komma getrennt")
    q.add_argument("--logistisch", action="store_true")
    q = neu("streudiagramm", "Zusammenhang zweier Messgrössen zeichnen", bild=True)
    q.add_argument("--x", required=True)
    q.add_argument("--y", required=True)
    q = neu("pareto", "Häufigkeiten ordnen", bild=True)
    q.add_argument("--kategorie", required=True)
    q.add_argument("--anzahl", help="Spalte mit Anzahl; ohne Angabe werden Zeilen gezählt")
    q = neu("dpmo", "DPMO und Sigma-Niveau", datei=False)
    q.add_argument("--fehler", type=int, required=True)
    q.add_argument("--einheiten", type=int, required=True)
    q.add_argument("--moeglichkeiten", type=int, default=1)
    q = neu("fallzahl", "Fallzahl planen", datei=False)
    q.add_argument("--art", choices=["mittelwerte", "gepaart", "anteile", "schaetzung"], required=True)
    q.add_argument("--unterschied", type=float)
    q.add_argument("--s", type=float)
    q.add_argument("--p1", type=float)
    q.add_argument("--p2", type=float)
    q.add_argument("--genauigkeit", type=float)
    q.add_argument("--power", type=float, default=0.8)
    q.add_argument("--alpha", type=float, default=0.05)
    q = neu("holm", "p-Werte mehrerer Hypothesen korrigieren", datei=False)
    q.add_argument("werte", nargs="+", help="Name=p, z. B. H1=0.03")
    q = neu("projekt", "Projektstand anlegen oder prüfen", datei=False)
    q.add_argument("aktion", choices=["neu", "status", "pruefen"])
    q.add_argument("ordner")
    q.add_argument("--name")
    q.add_argument("--phase", help="Standard: aktuelle Phase")

    for name in ("regelkarte", "faehigkeit", "vergleich"):
        s.choices[name].add_argument("--ohne-zeilen", help="Gegenprobe ohne diese Dateizeilen, z. B. 5,12 (Kopf ist Zeile 1)")
    q = neu("folien", "PowerPoint aus dem Projektstand: entwurf, bauen oder pruefen", datei=False)
    q.add_argument("aktion", choices=["entwurf", "bauen", "pruefen"])
    q.add_argument("pfad", help="Projektordner (entwurf) oder Foliendatei .yaml (bauen, pruefen)")
    q.add_argument("--format", choices=["gate", "abschluss", "zertifizierung", "a3"], default="gate")
    q.add_argument("--phase", help="Phase für das Gate, sonst die aktuelle")
    q.add_argument("--ziel", help="Zieldatei .pptx")
    q.add_argument("--pdf", action="store_true", help="zusätzlich PDF, braucht LibreOffice")
    q = neu("ishikawa", "Ursache-Wirkungs-Diagramm zeichnen (Vorlage: vorlagen/ishikawa.yaml)", bild=True)
    neu("auswahl", "Projektideen vergleichen (Vorlage: vorlagen/ideen.csv)")
    q = neu("wertstrom", "Taktzeit, Durchlaufzeit und Engpass (Vorlage: vorlagen/wertstrom.yaml)", bild=True)
    neu("fmea", "Risiken ordnen (Vorlage: vorlagen/fmea.csv)")
    q = neu("nutzen", "Jährlichen Nutzen mit Bereich rechnen", datei=False)
    q.add_argument("--unterschied", type=float, required=True, help="Verbesserung je Vorgang, positiv")
    q.add_argument("--von", type=float, help="untere Grenze der Verbesserung")
    q.add_argument("--bis", type=float, help="obere Grenze der Verbesserung")
    q.add_argument("--menge", type=float, required=True, help="Vorgänge pro Jahr")
    q.add_argument("--satz", type=float, required=True, help="CHF je Einheit der Verbesserung")
    q.add_argument("--art", choices=list(bewertung.ARTEN), required=True)
    q.add_argument("--kosten", type=float, default=0, help="einmalige Kosten")
    q.add_argument("--laufend", type=float, default=0, help="laufende Kosten pro Jahr")

    a = p.parse_args(argv)
    try:
        return _lauf(a)
    except DatenFehler as e:
        print("FEHLER:", e, file=sys.stderr)
        return 2


def _lauf(a) -> int:
    b = a.befehl
    if b == "ansehen":
        df = lade(a.datei)
        sp = {}
        for c in df:
            e = {"fehlend": int(df[c].isna().sum()), "verschieden": int(df[c].nunique())}
            try:
                z = zahlen(df, c).dropna()
                e |= {"typ": "Zahl", "min": z.min(), "median": z.median(), "max": z.max()} if len(z) else {"typ": "leer"}
            except DatenFehler:
                e |= {"typ": "Text", "beispiele": [str(v) for v in df[c].dropna().unique()[:5]]}
            sp[c] = e
        ausgabe({"zeilen": len(df), "doppelte_zeilen": int(df.duplicated().sum()), "spalten": sp}, a.json)
    elif b == "regelkarte":
        df = _tabelle(a)
        w, ph = _wert(df, a.wert), df[a.phase] if a.phase else None
        if a.phase and ph.isna().any():
            raise DatenFehler(f"Spalte '{a.phase}' hat Lücken.")
        try:
            regeln = tuple(int(r) for r in a.regeln.split(","))
        except ValueError:
            raise DatenFehler("--regeln als Zahlen mit Komma angeben, z. B. 1,2,3") from None
        if a.art == "imr":
            e = regelkarten.imr(w, ph, regeln)
        elif a.art == "xbar":
            if not a.gruppe:
                raise DatenFehler("xbar braucht --gruppe.")
            e = regelkarten.xbar(w, df[a.gruppe], ph, regeln=regeln)
        else:
            e = regelkarten.attribut(w, _wert(df, a.umfang) if a.umfang else None, a.art, ph, regeln=regeln)
        ausgabe(_karten_dict(e), a.json)
        _bild(a, lambda d: d.regelkarte(e, a.titel, a.untertitel, ylabel=a.einheit, xlabel=f"Reihenfolge nach {a.zeit}" if a.zeit else "Reihenfolge in der Datei"))
    elif b == "faehigkeit":
        df = _tabelle(a)
        w = _wert(df, a.wert)
        ausgabe(faehigkeit.analyse(w, a.usg, a.osg, df[a.gruppe] if a.gruppe else None, a.ziel_cpk, signale_geklaert=a.signale_geklaert), a.json)
        _bild(a, lambda d: d.histogramm(w, a.titel, a.untertitel, a.usg, a.osg, einheit=a.einheit))
    elif b in {"gage", "typ1", "attributiv"}:
        df = lade(a.datei)
        if b == "typ1":
            ausgabe(msa.typ1(_wert(df, a.wert), a.referenz, a.toleranz), a.json)
        else:
            sp = [a.teil, a.pruefer] + ([a.wert] if b == "gage" else [a.urteil] + ([a.referenz] if a.referenz else []))
            fehlt = [c for c in sp if c not in df]
            if fehlt:
                raise DatenFehler(f"Spalte(n) fehlen: {', '.join(fehlt)}")
            if b == "gage":
                df[a.wert] = _wert(df, a.wert)
                ausgabe(msa.gage_rr(df, a.teil, a.pruefer, a.wert, a.toleranz), a.json)
            else:
                ausgabe(msa.attributiv(df, a.teil, a.pruefer, a.urteil, a.referenz), a.json)
    elif b == "vergleich":
        g = _gruppen(a)
        if len(g) < 2:
            raise DatenFehler("Mindestens 2 Gruppen nötig.")
        n = list(g)
        ausgabe(hypothesen.zwei_gruppen(g[n[0]], g[n[1]], n[0], n[1]) if len(g) == 2 else hypothesen.mehrere_gruppen(g), a.json)
        _bild(a, lambda d: d.boxplot(g, a.titel, a.untertitel, a.einheit))
    elif b == "sollwert":
        ausgabe(hypothesen.sollwert(_wert(lade(a.datei), a.wert), a.soll, a.wert), a.json)
    elif b == "gepaart":
        df = lade(a.datei)
        ausgabe(hypothesen.gepaart(_wert(df, a.vorher), _wert(df, a.nachher)), a.json)
    elif b == "anteile":
        ausgabe(hypothesen.zwei_anteile(a.k1, a.n1, a.k2, a.n2, a.name1, a.name2), a.json)
    elif b == "zusammenhang":
        import pandas as pd

        df = lade(a.datei)
        for c in (a.zeile, a.spalte):
            if c not in df:
                raise DatenFehler(f"Spalte '{c}' fehlt.")
        ausgabe(hypothesen.kreuztabelle(pd.crosstab(df[a.zeile], df[a.spalte])), a.json)
    elif b == "regression":
        import pandas as pd

        df = lade(a.datei)
        X = pd.DataFrame({c.strip(): _wert(df, c.strip()) for c in a.x.split(",")})
        ausgabe((regression.logistisch if a.logistisch else regression.linear)(_wert(df, a.y), X), a.json)
    elif b == "streudiagramm":
        df = lade(a.datei)
        x, y = _wert(df, a.x), _wert(df, a.y)
        ausgabe(regression.linear(y, {a.x: x}), a.json)
        _bild(a, lambda d: d.streudiagramm(x, y, a.titel, a.untertitel, a.x, a.y))
    elif b == "pareto":
        df = lade(a.datei)
        if a.kategorie not in df:
            raise DatenFehler(f"Spalte '{a.kategorie}' fehlt.")
        r = (_wert(df, a.anzahl).groupby(df[a.kategorie]).sum() if a.anzahl else df[a.kategorie].value_counts()).sort_values(ascending=False)
        kum = (r.cumsum() / r.sum() * 100).round(1)
        lk = int(df[a.kategorie].isna().sum())
        ausgabe({"total": r.sum(), "kategorien": {k: {"anzahl": r[k], "summe_prozent": kum[k]} for k in r.index}, "warnungen": [f"{lk} Zeilen ohne Kategorie sind nicht enthalten."] if lk else []}, a.json)
        _bild(a, lambda d: d.pareto(r.index, r.values, a.titel, a.untertitel))
    elif b == "dpmo":
        w = faehigkeit.dpmo(a.fehler, a.einheiten, a.moeglichkeiten)
        u, o = faehigkeit.anteil_grenzen(a.fehler, a.einheiten * a.moeglichkeiten)
        d = {"dpmo": w, "dpmo_95": [u * 1e6, o * 1e6]}
        if 0 < w < 1e6:
            d |= {"sigma_ohne_verschiebung": faehigkeit.sigma_niveau(w, 0), "sigma_mit_1.5_verschiebung": faehigkeit.sigma_niveau(w)}
        d["warnungen"] = ["Beim Sigma-Niveau immer angeben, ob mit oder ohne die Verschiebung von 1.5 gerechnet wurde."]
        ausgabe(d, a.json)
    elif b == "fallzahl":
        def noetig(*n):
            f = [x for x in n if getattr(a, x) is None]
            if f:
                raise DatenFehler("Es fehlt: " + ", ".join("--" + x for x in f))
        if a.art in {"mittelwerte", "gepaart"}:
            noetig("unterschied", "s")
            n, was = fallzahl.mittelwerte(a.unterschied, a.s, a.power, a.alpha, gepaart=a.art == "gepaart"), "Paare" if a.art == "gepaart" else "je Gruppe"
        elif a.art == "anteile":
            noetig("p1", "p2")
            n, was = fallzahl.anteile(a.p1, a.p2, a.power, a.alpha), "je Gruppe"
        else:
            noetig("genauigkeit")
            n, was = fallzahl.schaetzung(a.genauigkeit, a.s, a.p1), "insgesamt"
        ausgabe({"aussage": f"{n} Fälle {was}.", "n": n}, a.json)
    elif b == "holm":
        try:
            pw = {k: float(v) for k, v in (x.split("=") for x in a.werte)}
        except ValueError:
            raise DatenFehler("Format: Name=p, z. B. H1=0.03") from None
        if any(not 0 <= v <= 1 for v in pw.values()):
            raise DatenFehler("p-Werte müssen zwischen 0 und 1 liegen.")
        ausgabe(hypothesen.korrigiere(pw), a.json)
    elif b == "folien":
        from . import folien

        if a.aktion == "entwurf":
            print("ANGELEGT:", folien.entwurf(a.pfad, a.format, a.phase))
            return 0
        if a.aktion == "pruefen":
            import tempfile
            from pathlib import Path

            with tempfile.TemporaryDirectory() as t:
                r = folien.baue(a.pfad, Path(t) / "probe.pptx")
            r["aussage"] = f"{len(r['maengel'])} Mängel gefunden." if len(r["maengel"]) != 1 else "1 Mangel gefunden."
            r.pop("datei")
        else:
            r = folien.baue(a.pfad, a.ziel)
            if a.pdf:
                p = folien.pdf(r["datei"])
                r["pdf"] = str(p) if p else None
                if p is None:
                    r["warnungen"].append("Kein PDF: LibreOffice fehlt oder scheiterte. In PowerPoint öffnen, ansehen und dort als PDF speichern.")
        if a.json:
            ausgabe(r, True)
            return 0
        print("ERGEBNIS:", r["aussage"])
        for m in r["maengel"]:
            print("MANGEL:", m)
        for w in r["warnungen"]:
            print("HINWEIS:", w)
        if r.get("pdf"):
            print("PDF:", r["pdf"])
    elif b == "ishikawa":
        from .folien import lies_ishikawa

        d = lies_ishikawa(a.datei)
        if not a.bild:
            raise DatenFehler("--bild und --titel angeben.")
        _bild(a, lambda g: g.ishikawa(d["problem"], d["ursachen"], a.titel, *([a.untertitel] if a.untertitel else [])))
    elif b == "lernen":
        _lernen(a)
    elif b == "auswahl":
        ausgabe(auswahl.bewerte(lade(a.datei)), a.json)
    elif b == "wertstrom":
        d = lean.lade(a.datei)
        e = lean.wertstrom(d)
        ausgabe(e, a.json)
        _bild(a, lambda g: g.wertstrom(e, a.titel, a.untertitel))
    elif b == "fmea":
        ausgabe(bewertung.fmea(lade(a.datei)), a.json)
    elif b == "nutzen":
        ausgabe(bewertung.nutzen(a.unterschied, a.menge, a.satz, a.art, a.von, a.bis, a.kosten, a.laufend), a.json)
    elif b == "projekt" and a.aktion == "status":
        ausgabe(projekt.status(projekt.lade(a.ordner)), a.json)
    elif b == "projekt":
        if a.aktion == "neu":
            if not a.name:
                raise DatenFehler("--name angeben.")
            print("ANGELEGT:", projekt.neu(a.ordner, a.name))
        else:
            d = projekt.lade(a.ordner)
            ph = a.phase or projekt.aktuelle_phase(d) or "control"
            r = projekt.pruefe(d, ph)
            print(f"PHASE {r['phase']}: " + ("formal vollständig, bereit für das Gate-Review" if r["bereit"] else f"{len(r['offen'])} offene Punkte"))
            for x in r["offen"]:
                print("  offen:", x)
            for x in r["hinweise"]:
                print("  Hinweis:", x)
            return 0 if r["bereit"] else 1
    return 0


if __name__ == "__main__":
    import signal

    if hasattr(signal, "SIGPIPE"):  # «| head» soll keine Fehlermeldung auslösen
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
