"""Präsentationen aus dem Projektstand: Entwurf, Zahlenabgleich, PowerPoint und PDF."""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from datetime import date
from functools import lru_cache
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import yaml

from . import diagramme as dg, projekt, regelkarten
from .daten import DatenFehler, lade as lade_tabelle, zahlen
from .diagramme import zahl

FORMATE = {"gate": (5, 8), "abschluss": (8, 12), "zertifizierung": (12, 30), "a3": (1, 1)}
ARTEN = ("phase", "mitnehmen", "charter", "kennzahlen", "karten", "tabelle", "ursachen", "diagramm", "phasen", "nutzen", "entscheid")
STATUS = {"bestaetigt": "bestätigt", "verworfen": "verworfen", "offen": "noch offen"}
NUTZEN_ART = {"zahlungswirksam": "zahlungswirksam", "kapazitaet": "freie Kapazität", "vermieden": "vermiedene Kosten"}
MONATE = ("Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember")
OBEN, UNTEN = 2.15, 6.75
MERK = 0.6  # Höhe der Leiste «Zum Mitnehmen» samt Abstand
KURZ = 20  # bis zu dieser Dauer in Minuten ersetzen Phasenleiste und Merksatz die Deckblätter
WOERTER = 120  # Sprechtempo je Minute, ruhig vorgetragen


# --- Zahlen und Platzhalter --------------------------------------------------------------
def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def abgeleitet(d: dict) -> dict:
    """Kennwerte, die aus Ausgangswert, Ziel und Ergebnis folgen."""
    k = d.get("kennzahl") or {}
    b, z, e = (k.get("basis") or {}).get("wert"), k.get("zielwert"), (k.get("ergebnis") or {}).get("wert")
    r = {"aenderung": None, "prozent": None, "zielerreichung": None, "erreicht": None}
    if _num(b) and _num(e):
        r["aenderung"] = abs(e - b)
        r["prozent"] = abs(e - b) / abs(b) * 100 if b else None
        if _num(z):
            r["zielerreichung"] = (e - b) / (z - b) * 100 if z != b else None
            r["erreicht"] = {"kleiner": e <= z, "groesser": e >= z}.get(k.get("richtung"))
    return r


def _text(v):
    if isinstance(v, date):
        return f"{v:%d.%m.%Y}"
    if _num(v):
        return zahl(v)
    return str(v)


@lru_cache(maxsize=1)
def _vorlagenfelder() -> frozenset:
    """Alle Felder, die ein Projektstand haben kann."""
    def pfade(d, vor=""):
        for k, v in d.items():
            yield vor + k
            if isinstance(v, dict):
                yield from pfade(v, f"{vor}{k}.")

    return frozenset(pfade(yaml.safe_load(projekt.VORLAGE.read_text(encoding="utf-8"))))


def setze_ein(x, d: dict):
    """{kennzahl.basis.wert} durch den Wert aus dem Projektstand ersetzen."""
    if isinstance(x, dict):
        return {k: setze_ein(v, d) for k, v in x.items()}
    if isinstance(x, list):
        return [setze_ein(v, d) for v in x]
    if not isinstance(x, str):
        return x

    def hol(m):
        w = {**d, "abgeleitet": abgeleitet(d)}
        for t in m.group(1).split("."):
            if not isinstance(w, dict) or t not in w:
                if m.group(1) in _vorlagenfelder():
                    return f"OFFEN: {m.group(1)}"
                raise DatenFehler(f"Platzhalter {{{m.group(1)}}} gibt es im Projektstand nicht.")
            w = w[t]
        if isinstance(w, (dict, list)):
            raise DatenFehler(f"Platzhalter {{{m.group(1)}}} zeigt auf mehrere Werte.")
        if w is None:
            return f"OFFEN: {m.group(1)}"
        return f"{w:.0f}" if m.group(1) in {"abgeleitet.prozent", "abgeleitet.zielerreichung"} else _text(w)

    return re.sub(r"\{(name|[a-z_]+(?:\.[a-z_]+)+)\}", hol, x)


_DATUM = re.compile(r"(\d{1,2})\.\s?(\d{1,2}|" + "|".join(MONATE) + r")\.?\s?(\d{4})|(\d{4})-(\d{2})-(\d{2})")
_ZAHL = re.compile(r"(?<![\w.,'’])(\d{1,3}(?:['’]\d{3})+|\d+)(?:[.,](\d+))?(?![\w'’])")


def lies_zahlen(text: str):
    """Daten und Zahlen in einem Text: ({ISO-Daten}, [(Wert, Nachkommastellen, Fundstelle)])."""
    daten = set()

    def weg(m):
        if m.group(4):
            daten.add(m.group(0))
        else:
            mo = MONATE.index(m.group(2)) + 1 if m.group(2) in MONATE else int(m.group(2))
            daten.add(f"{m.group(3)}-{mo:02d}-{int(m.group(1)):02d}")
        return " "

    text = _DATUM.sub(weg, str(text))
    text = re.sub(r"\b9[059] % Sicherheit", " ", text)
    text = re.sub(r"9[059](?:\.\d)?[- ]?%?-?%-(?:Bereich|Vertrauens\w*|Konfidenz\w*)|\b9[059]-%-\w+", " ", text)
    r = []
    for m in _ZAHL.finditer(text):
        ganz, st = re.sub("['’]", "", m.group(1)), len(m.group(2) or "")
        wert = float(ganz + ("." + m.group(2) if m.group(2) else ""))
        nach = text[m.end(): m.end() + 12].strip()
        r.append((wert, st, (m.group(0) + " " + nach.split(" ")[0]).strip() if nach else m.group(0)))
    return daten, r


def _gedeckt(wert, st, quellen) -> bool:
    for q in quellen:
        if abs(q - wert) < 1e-9:
            return True
        nah = abs(q - wert) / max(abs(q), 1e-12)
        if nah <= 0.05 and abs(round(q, st) - wert) < 1e-9:
            return True
        if st == 0 and wert >= 100 and wert % 10 == 0 and nah <= 0.005:  # rund 16'200
            return True
    return False


def _alle_texte(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in {"bis", "art", "phase", "datei", "bild", "wert", "gruppe", "kategorie", "anzahl", "zeit", "usg", "osg", "stuetzt", "anteile", "umfang", "karte", "hervorheben", "spalte", "filter", "einheit"}:
                yield from _alle_texte(v)
    elif isinstance(x, list):
        for v in x:
            yield from _alle_texte(v)
    elif x is not None and not isinstance(x, bool):
        yield _text(x)


class Belege:
    """Alle Zahlen, die der Projektstand, die Auswertungen und die gezeigten Daten hergeben."""

    def __init__(self, d: dict, ordner: Path, extra=()):
        self.werte, self.daten = [], set()
        texte = list(_alle_texte({k: v for k, v in d.items()}))
        dateien = sorted((ordner / "auswertungen").glob("*.md")) + [ordner / e for e in extra]
        for f in dateien:
            if not f.exists():
                raise DatenFehler(f"Quelle nicht gefunden: {f}")
            texte.append(f.read_text(encoding="utf-8"))
        for t in texte:
            da, z = lies_zahlen(t)
            self.daten |= da
            self.werte += [w for w, _, _ in z]
        self.werte += [float(v) for v in abgeleitet(d).values() if _num(v)]
        k = d.get("kennzahl") or {}
        self.werte += [float(v) for v in (k.get("zielwert"), *(k.get("spezifikation") or {}).values()) if _num(v)]
        for n in ("basis", "ergebnis"):
            self.werte += [float(v) for v in (k.get(n) or {}).values() if _num(v)]

    def fehlend(self, text: str) -> list[str]:
        da, z = lies_zahlen(text)
        r = [f"{t[8:]}.{t[5:7]}.{t[:4]}" for t in sorted(da - self.daten)]
        for w, st, stelle in z:
            einheit = re.search(r"\s(%|CHF|Franken|Min|min|Std|Stunden|Tage|Stück|Prozent)", " " + stelle)
            if st == 0 and (w <= 10 and not einheit or 1990 <= w <= 2099):
                continue  # Aufzählungen und Jahreszahlen
            if not _gedeckt(w, st, self.werte):
                r.append(stelle)
        return r


# --- Diagramme vorbereiten ---------------------------------------------------------------
def _daten(sp, ordner):
    if not sp.get("datei") or "OFFEN" in str(sp["datei"]):
        return None
    return ordner / sp["datei"]


def _spalte(df, sp, feld):
    s = sp.get(feld)
    if s not in df:
        raise DatenFehler(f"Diagramm: Feld '{feld}' nennt die Spalte '{s}', vorhanden sind {', '.join(map(str, df.columns))}")
    return df[s]


def _zeichne(deck, s, sp, ordner, x, y, w, h, tmp: Path):
    """Diagramm einsetzen. Gibt (Zahlen aus den Daten, Mittelwerte je Phase, Kurzangabe) zurück."""
    art, alt = sp.get("art"), sp.get("alt") or s.shapes.title.text_frame.text
    if sp.get("bild"):
        p = ordner / sp["bild"]
        if not p.exists():
            raise DatenFehler(f"Bild nicht gefunden: {p}")
        deck.bild(s, p, x, y, w, h, alt)
        return [], {}, ""
    datei = _daten(sp, ordner)
    if datei is None:
        f = deck.flaeche(s, x, y, w, h, name="Platzhalter Diagramm")
        deck.text(s, x + 0.4, y + h / 2 - 0.3, w - 0.8, 0.6, f"OFFEN: Diagramm ({art or 'Art'}) mit Datei und Spalten ergänzen", (16, 14, 12), mitte=True)
        return [], {}, ""
    if art in {"ishikawa", "wertstrom"}:
        ziel = tmp / f"b{len(list(tmp.iterdir()))}.png"
        if art == "ishikawa":
            i = lies_ishikawa(datei)
            fig, werte = dg.ishikawa(i["problem"], i["ursachen"], "", ""), []
        else:
            from . import lean

            e = lean.wertstrom(lean.lade(datei))
            fig, werte = dg.wertstrom(e, "", ""), [float(v) for v in e.values() if _num(v)]
        deck.bild(s, dg.speichere(fig, ziel), x, y, w, h, alt)
        return werte, {}, ""
    df = lade_tabelle(datei)
    if art == "pareto":
        k = _spalte(df, sp, "kategorie")
        r = zahlen(df, sp["anzahl"]).groupby(k).sum() if sp.get("anzahl") else k.value_counts()
        if sp.get("filter"):
            df = _filter(df, sp["filter"])
            k = df[sp["kategorie"]]
            r = zahlen(df, sp["anzahl"]).groupby(k).sum() if sp.get("anzahl") else k.value_counts()
        namen, anteil, kum, total, wichtig = dg.pareto_daten(r.index, r.values)
        deck.pareto(s, namen, anteil, kum, int(sp.get("hervorheben") or wichtig), x, y, w, h, alt)
        return [*anteil, *kum, total, *map(float, r.values)], {}, "" if sp.get("anzahl") else f"n = {zahl(total)}"
    if sp.get("filter"):
        df = _filter(df, sp["filter"])
    if art == "regelkarte":
        if sp.get("zeit"):
            df = df.sort_values(sp["zeit"], kind="stable")
        wert = zahlen(df, sp.get("wert"))
        ph = _spalte(df, sp, "phase").to_numpy() if sp.get("phase") else None
        karte = sp.get("karte", "imr")
        if karte == "imr":
            e = regelkarten.imr(wert, ph)
        elif karte == "xbar":
            e = regelkarten.xbar(wert, _spalte(df, sp, "gruppe"), ph)
        else:
            e = regelkarten.attribut(wert, zahlen(df, sp["umfang"]) if sp.get("umfang") else None, karte, ph)
        deck.regelkarte(s, e, x, y, w, h, sp.get("einheit", ""), alt)
        k = e.karten[0]
        if ph is None:
            m = {"alle": float(np.mean(wert))} if karte == "imr" else {"alle": float(k.mitte.mean())}
        else:
            m = {str(p): float(k.mitte[k.phase == p].mean()) for p in dict.fromkeys(k.phase)}
        n = [float((k.phase == p).sum()) for p in dict.fromkeys(k.phase)]
        return [*m.values(), *map(float, k.og), *map(float, k.ug), *n, float(len(k.punkte))], m, f"n = {len(k.punkte)}"
    if art == "boxplot" and isinstance(sp.get("gruppe"), list):
        v = zahlen(df, sp.get("wert"))
        g = {}
        for name in sp["gruppe"]:
            sl = _spalte(df, {"gruppe": name}, "gruppe")
            g[str(name)] = {str(a): b.to_numpy() for a, b in sorted(v.groupby(sl), key=lambda t: _folge(sp, name, t[0]))}
        fig = dg.boxplot_reihe(g, "", "", sp.get("einheit", ""), sp.get("usg"), sp.get("osg"), sp.get("hervorheben"))
        m, n = {}, len(v)
        werte = [z for x in g.values() for b in x.values() for z in (float(b.mean()), float(np.median(b)), float(len(b)))]
    elif art == "boxplot":
        g = {str(a): b.to_numpy() for a, b in zahlen(df, sp.get("wert")).groupby(_spalte(df, sp, "gruppe"), sort=False)}
        fig = dg.boxplot(g, "", "", sp.get("einheit", ""))
        m = {a: float(b.mean()) for a, b in g.items()}
        werte = [*m.values(), *(float(np.median(b)) for b in g.values()), *(float(len(b)) for b in g.values())]
        n = sum(len(b) for b in g.values())
    elif art == "histogramm":
        v = zahlen(df, sp.get("wert"))
        fig = dg.histogramm(v, "", "", sp.get("usg"), sp.get("osg"), einheit=sp.get("einheit", ""))
        m, n = {"alle": float(v.mean())}, len(v)
        werte = [float(v.mean()), float(v.std()), float(n)]
        if w < 7:  # halbe Folie: kleinere Zeichenfläche, damit die Schrift lesbar bleibt
            fig.set_size_inches(w, h)
    elif art == "streudiagramm":
        a, b = zahlen(df, sp.get("x")), zahlen(df, sp.get("y"))
        fig, m, n = dg.streudiagramm(a, b, "", "", sp["x"], sp["y"]), {}, len(a)
        werte = [float(n), float(np.corrcoef(a, b)[0, 1])]
    else:
        raise DatenFehler(f"Unbekanntes Diagramm '{art}'. Möglich: regelkarte, pareto, boxplot, histogramm, streudiagramm, ishikawa, wertstrom oder bild")
    deck.bild(s, dg.speichere(fig, tmp / f"b{len(list(tmp.iterdir()))}.png"), x, y, w, h, alt)
    return werte, m, f"n = {n}"


def _folge(sp, merkmal, wert):
    """Reihenfolge der Gruppen: wie in 'folge' genannt, sonst alphabetisch."""
    f = [str(x) for x in (sp.get("folge") or {}).get(merkmal, [])]
    return (f.index(str(wert)) if str(wert) in f else len(f), str(wert))


def _filter(df, f: dict):
    for sp, w in f.items():
        if sp not in df:
            raise DatenFehler(f"Filter: Spalte '{sp}' fehlt.")
        df = df[df[sp].astype(str) == str(w)]
    if df.empty:
        raise DatenFehler(f"Filter {f} lässt keine Zeilen übrig.")
    return df.reset_index(drop=True)


def lies_ishikawa(pfad) -> dict:
    if not Path(pfad).exists():
        raise DatenFehler(f"Datei nicht gefunden: {pfad}")
    d = yaml.safe_load(Path(pfad).read_text(encoding="utf-8"))
    if not isinstance(d, dict) or not d.get("problem") or not isinstance(d.get("ursachen"), dict):
        raise DatenFehler("Datei braucht 'problem' und 'ursachen'. Vorlage: vorlagen/ishikawa.yaml")
    ohne = [x["text"] for v in d["ursachen"].values() for x in (v or []) if isinstance(x, dict) and x.get("status") in {"bestaetigt", "verworfen"} and not x.get("beleg")]
    if ohne:
        raise DatenFehler(f"Bestätigt oder verworfen braucht einen Beleg: {', '.join(ohne)}")
    u = {str(k): [(str(x["text"]), x.get("status") or "offen") if isinstance(x, dict) else str(x) for x in (v or [])] for k, v in d["ursachen"].items()}
    return {"problem": d["problem"], "ursachen": u}


# --- Bauen -------------------------------------------------------------------------------
def _lies(pfad: Path):
    if not pfad.exists():
        raise DatenFehler(f"Foliendatei nicht gefunden: {pfad}")
    sp = yaml.safe_load(pfad.read_text(encoding="utf-8"))
    if not isinstance(sp, dict) or sp.get("format") not in FORMATE or not isinstance(sp.get("folien" if sp.get("format") != "a3" else "felder"), list):
        raise DatenFehler(f"Foliendatei braucht 'format' ({', '.join(FORMATE)}) und 'folien' (A3: 'felder'). Mit 'folien entwurf' anlegen.")
    ordner = pfad.resolve().parent
    while not (ordner / "projekt.yaml").exists():
        if ordner.parent == ordner:
            raise DatenFehler("Zur Foliendatei fehlt der Projektstand projekt.yaml in einem übergeordneten Ordner.")
        ordner = ordner.parent
    return sp, projekt.lade(ordner), ordner


def baue(pfad: str | Path, ziel: str | Path | None = None) -> dict:
    pfad = Path(pfad)
    sp, d, ordner = _lies(pfad)
    ziel = Path(ziel) if ziel else pfad.with_suffix(".pptx")
    if ziel.suffix.lower() != ".pptx":
        raise DatenFehler("Zieldatei mit Endung .pptx angeben.")
    r = _baue(sp, d, ordner, entwurf=False)
    if r["maengel"]:
        r = _baue(sp, d, ordner, entwurf=True)
    ziel.parent.mkdir(parents=True, exist_ok=True)
    r.pop("deck").prs.save(ziel)
    n = len(r["maengel"])
    r["aussage"] = f"{ziel} gebaut, {r['folien']} Folie{'n' if r['folien'] != 1 else ''}. " + (f"{n} Mängel offen, deshalb als ENTWURF gekennzeichnet." if n > 1 else "1 Mangel offen, deshalb als ENTWURF gekennzeichnet." if n else "Alle Zahlen sind im Projektstand oder in den Daten gefunden.")
    r["datei"] = str(ziel)
    return r


def _baue(sp, d, ordner, entwurf) -> dict:
    from .pptx_bau import RAND, Deck

    kenn = bool(d.get("uebung")) and sp.get("kennzeichnung") is not False

    maengel, hinweise = [], []
    design = sp.get("design") or {}
    farben = {}
    for k, z in (("dunkel", "dk2"), ("akzent", "accent1")):
        if design.get(k):
            f = str(design[k]).lstrip("#").upper()
            if not re.fullmatch(r"[0-9A-F]{6}", f):
                raise DatenFehler(f"design.{k}: Farbe als sechs Zeichen angeben, in Anführungszeichen, z. B. \"10263A\"")
            farben[z] = f
    fuss = "   |   ".join(t for t in (str(d.get("name") or "OFFEN: Projektname"), "Übungsprojekt, künstliche Daten" if kenn else "", "ENTWURF" if entwurf else "") if t)
    deck = Deck(fuss, design.get("schrift") or "Arial", farben, a3=sp["format"] == "a3")
    bel = Belege(d, ordner, sp.get("quellen") or [])
    alle = []  # (Ort, Texte)
    ohne_notiz = []
    with tempfile.TemporaryDirectory() as t:
        kontext = dict(deck=deck, d=d, ordner=ordner, tmp=Path(t), maengel=maengel, hinweise=hinweise, bel=bel, sp=sp)
        if sp["format"] == "a3":
            _a3(kontext, alle)
            folien = [{}]
        else:
            kopf = setze_ein({k: sp.get(k) for k in ("titel", "untertitel", "notiz")}, d)
            deck.ort = "Titelfolie"
            s = deck.folie("titel", kopf["titel"] or "OFFEN: Titel", kopf["notiz"])
            unter = [kopf["untertitel"] or ""]
            if kenn:
                unter.append("Übungsprojekt mit künstlichen Daten")
            s.placeholders[1].text_frame.text = "\n".join(u for u in unter if u)
            alle.append((deck.ort, [kopf["titel"], kopf["untertitel"], kopf["notiz"]], True))
            folien = sp["folien"]
            for i, f in enumerate(folien, 2):
                if not isinstance(f, dict) or f.get("art") not in ARTEN:
                    raise DatenFehler(f"Folie {i}: 'art' muss eine von {', '.join(ARTEN)} sein.")
                deck.ort = f"Folie {i}"
                f = setze_ein(f, d)
                if f["art"] == "phase":
                    _f_phase(kontext, f)
                    continue
                if not f.get("titel"):
                    f["titel"] = "OFFEN: Aussage der Folie als Satz"
                titel = str(f["titel"])
                if titel.rstrip().endswith("."):
                    maengel.append(f"{deck.ort}: Titel ohne Punkt am Ende schreiben")
                if len(titel.split()) < 4 and "OFFEN" not in titel:
                    maengel.append(f"{deck.ort}: Titel «{titel}» ist ein Thema, keine Aussage")
                s = deck.folie("entscheid" if f["art"] == "entscheid" else "inhalt", titel, f.get("notiz"))
                deck.dmaic(s, f.get("phase") or sp.get("phase"), f["art"] == "entscheid")
                with _platz(deck, titel, bool(f.get("merksatz")) and f["art"] != "mitnehmen"):
                    globals()[f"_f_{f['art']}"](kontext, s, f)
                    if f.get("merksatz") and f["art"] != "mitnehmen":
                        _merksatz(deck, s, f["merksatz"])
                alle.append((deck.ort, list(_alle_texte(f)), True))
                if not f.get("notiz") and not f.get("anhang"):
                    ohne_notiz.append(str(i))
            haupt = [f for f in folien if not f.get("anhang")]
            if sp["format"] == "zertifizierung":
                maengel += _rahmen_je_phase(haupt, sp.get("dauer"))
            lo, hi = FORMATE[sp["format"]]
            n = sum(f["art"] not in {"phase", "mitnehmen"} for f in haupt) + 1  # Deckblätter und Zusammenfassungen brauchen kaum Zeit
            if sp.get("dauer") and haupt:
                hinweise += _passt_zur_dauer(n, sprechzeit([kopf["notiz"], *(f.get("notiz") for f in haupt)]), sp["dauer"])
            if haupt and not lo <= n <= hi:
                hinweise.append(f"{n} Folien ohne Anhang, Deckblätter und Zusammenfassungen; üblich sind für dieses Format {lo} bis {hi}.")
            if sp["format"] == "gate" and (not haupt or haupt[-1].get("art") != "entscheid"):
                maengel.append("Ein Gate-Review endet mit einer Folie der Art «entscheid»")
    for ort, texte, _ in alle:
        for t in texte:
            if t and "OFFEN" in t:
                maengel.append(f"{ort}: {t[t.index('OFFEN'):][:90]}")
            fehlt = bel.fehlend(t) if t else []
            if fehlt:
                maengel.append(f"{ort}: nicht belegt: {', '.join(fehlt)}")
    maengel += deck.zu_lang
    phase = sp.get("phase") or ("control" if sp["format"] in {"abschluss", "zertifizierung"} else None)
    if phase:
        o = projekt.pruefe(d, phase)["offen"]
        if o:
            hinweise.append(f"Projektstand hat {len(o)} offene Punkte bis {phase}, z. B. {o[0]}")
    if d.get("uebung"):
        hinweise.append("Übungsprojekt mit künstlichen Daten: nicht als Zertifizierungsnachweis verwenden.")
        if not kenn:
            hinweise.append("Kennzeichnung auf den Folien ist ausgeschaltet: Wer die Arbeit beurteilt, muss wissen, dass Projekt und Zahlen angenommen sind.")
    if ohne_notiz:
        hinweise.append(f"Ohne Sprechnotiz: Folie {', '.join(ohne_notiz)}")
    return {"deck": deck, "folien": len(folien) + (sp["format"] != "a3"), "maengel": list(dict.fromkeys(maengel)), "warnungen": hinweise}


def sprechzeit(notizen) -> float:
    """Minuten, um die Sprechnotizen ruhig vorzutragen, mit fünf Sekunden je Folienwechsel."""
    return sum(len(str(n or "").split()) for n in notizen) / WOERTER + len(notizen) * 5 / 60


def _passt_zur_dauer(n, minuten, dauer) -> list[str]:
    m = []
    if n > dauer:
        m.append(f"{n} Folien für {zahl(dauer)} Minuten sind zu viele, rund eine Folie pro Minute rechnen. Zusammenlegen oder in den Anhang.")
    if minuten > dauer:
        m.append(f"Die Sprechnotizen dauern rund {minuten:.0f} Minuten, vorgesehen sind {zahl(dauer)}.")
    return m


@contextmanager
def _platz(deck, titel, merksatz):
    """Schafft Platz für den Merksatz: Bei einzeiligem Titel rückt der Inhalt nach oben, sonst wird er niedriger."""
    from .pptx_bau import BREITE, RAND, zeilen

    global OBEN, UNTEN
    alt = OBEN, UNTEN
    if merksatz:
        OBEN, UNTEN = OBEN - (MERK if zeilen(titel, BREITE - 2 * RAND, 26, True) == 1 else 0), UNTEN - MERK
    try:
        yield
    finally:
        OBEN, UNTEN = alt


def _merksatz(deck, s, text):
    """Schluss einer Phase in der Kurzfassung: eine Leiste unter dem Inhalt."""
    from pptx.enum.text import MSO_ANCHOR
    from .pptx_bau import BREITE, RAND

    y = UNTEN + 0.12
    deck.flaeche(s, RAND, y, BREITE - 2 * RAND, MERK - 0.1, "dunkel", name="Leiste Zum Mitnehmen")
    deck.text(s, RAND + 0.2, y, 1.7, MERK - 0.1, "Zum Mitnehmen", (14,), "zurueck", True, anker=MSO_ANCHOR.MIDDLE, name="Titel Zum Mitnehmen")
    deck.text(s, RAND + 1.95, y, BREITE - 2 * RAND - 2.15, MERK - 0.1, text, (18, 16, 15), "weiss", True, anker=MSO_ANCHOR.MIDDLE, name="Zum Mitnehmen")


def _rahmen_je_phase(folien, dauer=None) -> list[str]:
    """Jede Phase endet mit etwas zum Mitnehmen: eigene Folie oder Merksatz. Lange Präsentationen brauchen dazu ein Deckblatt."""
    m = []
    for p in projekt.PHASEN:
        arten = [f["art"] for f in folien if f.get("phase") == p and f["art"] != "entscheid"]
        if arten and arten[0] != "phase" and not (dauer and dauer <= KURZ):
            m.append(f"Phase {p.capitalize()}: Deckblatt fehlt am Anfang (art: phase)")
        letzte = [f for f in folien if f.get("phase") == p and f["art"] != "entscheid"]
        if letzte and letzte[-1]["art"] != "mitnehmen" and not letzte[-1].get("merksatz"):
            m.append(f"Phase {p.capitalize()}: Zusammenfassung fehlt am Schluss (art: mitnehmen, in der Kurzfassung 'merksatz' auf der letzten Folie)")
    return m


def _f_phase(k, f):
    """Deckblatt einer Phase: Name, Frage und Standort im DMAIC-Weg."""
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR
    from .pptx_bau import BREITE, FRAGEN, RAND

    deck, p = k["deck"], f.get("phase") or k["sp"].get("phase")
    if p not in FRAGEN:
        raise DatenFehler(f"{deck.ort}: 'phase' muss eine von {', '.join(FRAGEN)} sein.")
    s = deck.folie("titel", p.capitalize(), f.get("notiz") or f"Nur kurz ansagen: Jetzt beantworten wir die Frage «{FRAGEN[p]}»")
    s.placeholders[1].text_frame.text = FRAGEN[p]
    b, hier = (BREITE - 2 * RAND) / 5, projekt.PHASEN.index(p)
    for i, n in enumerate(projekt.PHASEN):
        r = deck.flaeche(s, RAND + i * b, 5.55, b, 0.62, "akzent" if i == hier else "dunkel", MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON, f"Phase {n.capitalize()}")
        if i != hier:
            _rand(r, "grau")
        deck.text(s, RAND + i * b + 0.3, 5.55, b - 0.6, 0.62, n.capitalize(), (16,), "weiss" if i == hier else "zurueck", i == hier, mitte=True, anker=MSO_ANCHOR.MIDDLE, name=n.capitalize())


def _rand(form, farbe):
    from pptx.util import Pt
    from .pptx_bau import _setze_farbe

    form.line.width = Pt(1)
    _setze_farbe(form.line.color, farbe)


def _f_mitnehmen(k, s, f):
    """Schluss einer Phase: was gemacht wurde, was man sich merken soll, welche Frage folgt."""
    from .pptx_bau import BREITE, FRAGEN, RAND

    deck, g = k["deck"], f.get("gemacht") or []
    if len(g) > 4:
        raise DatenFehler(f"{deck.ort}: 'gemacht' braucht 2 bis 4 Punkte.")
    if len(g) < 2:
        k["maengel"].append(f"{deck.ort}: OFFEN: 'gemacht' mit 2 bis 4 Punkten ergänzen")
    if not f.get("merksatz"):
        k["maengel"].append(f"{deck.ort}: OFFEN: 'merksatz' ergänzen")
    p = f.get("phase")
    nach = projekt.PHASEN[projekt.PHASEN.index(p) + 1] if p in projekt.PHASEN[:-1] else None
    h, bl = 3.55, 7.1
    br = BREITE - 2 * RAND - bl - 0.3
    for x, b, titel, inhalt, stark in ((RAND, bl, "Das haben wir gemacht", g or ["OFFEN"], False), (RAND + bl + 0.3, br, "Zum Mitnehmen", f.get("merksatz") or "OFFEN", True)):
        deck.flaeche(s, x, OBEN, b, h, "dunkel" if stark else "flaeche", name=f"Fläche {titel}")
        deck.text(s, x + 0.3, OBEN + 0.25, b - 0.6, 0.3, titel, (14,), "zurueck" if stark else "grau", True, name=f"Titel {titel}")
        deck.text(s, x + 0.3, OBEN + 0.75, b - 0.6, h - 1.0, inhalt, (24, 22, 20, 18, 16) if stark else (20, 18, 16, 14), "weiss" if stark else "tinte", stark, punkte=not stark, abstand=10, name=titel)
    if nach:
        deck.text(s, RAND, OBEN + h + 0.35, BREITE - 2 * RAND, 0.4, f"Weiter mit {nach.capitalize()}: {FRAGEN[nach]}", (18, 16), "dunkel", True, name="Weiter")


def _diagramm(k, s, sp, x, y, w, h):
    """Diagramm samt Quelle; vergleicht die Daten mit dem Projektstand."""
    deck, d = k["deck"], k["d"]
    werte, mittel, n = _zeichne(deck, s, sp, k["ordner"], x, y, w, h - 0.32, k["tmp"])
    k["bel"].werte += werte
    quelle = sp.get("quelle")
    if not quelle:
        quelle = "OFFEN: Zeitraum und Quelle"
        k["maengel"].append(f"{deck.ort}: OFFEN: Zeitraum und Quelle des Diagramms")
    deck.text(s, x, y + h - 0.24, w, 0.24, "; ".join(t for t in (str(quelle), n if n and "n =" not in str(quelle) else "") if t), (11, 10), "grau", name="Quelle")
    st = sp.get("stuetzt")
    paare = {"alle": st} if isinstance(st, str) else (st or {})
    if not sp.get("bild") and _daten(sp, k["ordner"]) is None:
        return  # Platzhalter: noch nichts zu vergleichen
    for phase, feld in paare.items():
        soll = ((d.get("kennzahl") or {}).get(feld) or {}).get("wert") if feld in {"basis", "ergebnis"} else None
        if feld not in {"basis", "ergebnis"}:
            raise DatenFehler("Diagramm: 'stuetzt' braucht basis oder ergebnis, z. B. {vorher: basis, nachher: ergebnis}")
        if str(phase) not in mittel:
            raise DatenFehler(f"Diagramm: 'stuetzt' nennt '{phase}', in den Daten gibt es {', '.join(mittel) or 'keine Mittelwerte'}")
        ist = mittel[str(phase)]
        if soll is None or not _num(soll):
            k["maengel"].append(f"{deck.ort}: kennzahl.{feld}.wert fehlt; die Daten ergeben im Mittel {zahl(ist)}")
        elif abs(ist - soll) > max(0.02 * abs(soll), 1e-9) and abs(round(ist, 1) - soll) > 1e-9:
            k["maengel"].append(f"{deck.ort}: WIDERSPRUCH: kennzahl.{feld}.wert ist {zahl(soll)}, die Daten ergeben im Mittel {zahl(ist)}")
    if not paare and sp.get("art") == "regelkarte" and werte:
        k["hinweise"].append(f"{deck.ort}: Regelkarte ist nicht mit dem Projektstand abgeglichen. Mit 'stuetzt: basis' prüfen lassen, falls sie den Ausgangswert zeigt.")


def _f_diagramm(k, s, f):
    from .pptx_bau import BREITE, RAND

    if f.get("diagramme"):
        return _zwei_diagramme(k, s, f["diagramme"])
    p = f.get("punkte") or []
    w = 8.35 if p else BREITE - 2 * RAND
    sp = f.get("diagramm") or {}
    _diagramm(k, s, sp, RAND, OBEN - 0.05, w, UNTEN - OBEN + 0.05)
    if p:
        k["deck"].text(s, RAND + w + 0.45, OBEN + 0.15, BREITE - 2 * RAND - w - 0.45, UNTEN - OBEN - 0.5, p, (18, 16, 14), abstand=12, name="Deutung")


def _zwei_diagramme(k, s, liste):
    """Zwei Diagramme nebeneinander, je mit eigener Aussage darüber."""
    from .pptx_bau import BREITE, RAND

    deck = k["deck"]
    if len(liste) != 2:
        raise DatenFehler(f"{deck.ort}: 'diagramme' braucht genau zwei Einträge.")
    b = (BREITE - 2 * RAND - 0.5) / 2
    for i, sp in enumerate(liste):
        x = RAND + i * (b + 0.5)
        deck.text(s, x, OBEN, b, 0.65, sp.get("titel") or "OFFEN: Aussage", (18, 16), "tinte", True, name=f"Aussage {i + 1}")
        if not sp.get("titel"):
            k["maengel"].append(f"{deck.ort}: OFFEN: 'titel' je Diagramm ergänzen")
        _diagramm(k, s, {**sp, "alt": sp.get("alt") or sp.get("titel")}, x, OBEN + 0.72, b, UNTEN - OBEN - 0.72)


def _f_charter(k, s, f):
    """Projektauftrag auf einen Blick: Problem und Auftrag links, ein oder zwei KPI in der Mitte, Team und Zeitplan rechts."""
    from pptx.enum.text import MSO_ANCHOR
    from pptx.util import Pt
    from .pptx_bau import BREITE, RAND, _setze_farbe, texthoehe

    deck, kpi = k["deck"], f.get("kpi") or []
    if not 1 <= len(kpi) <= 2:
        raise DatenFehler(f"{deck.ort}: 'kpi' braucht 1 oder 2 Einträge mit titel, frage und ziel.")
    fehlt = [x for x in ("problem", "auftrag", "team", "zeitplan") if not f.get(x)] + [f"kpi {i}: {x}" for i, e in enumerate(kpi, 1) for x in ("titel", "frage", "ziel") if not e.get(x)]
    if fehlt:
        k["maengel"].append(f"{deck.ort}: OFFEN: {', '.join(fehlt)} ergänzen")
    if f.get("version"):
        deck.flaeche(s, BREITE - RAND - 1.6, 0.36, 1.6, 0.4, "dunkel", name="Version Fläche")
        deck.text(s, BREITE - RAND - 1.6, 0.36, 1.6, 0.4, f"Version {f['version']}", (14,), "weiss", True, mitte=True, anker=MSO_ANCHOR.MIDDLE, name="Version")

    def karte(x, y, b, h, name, stark=False):
        r = deck.flaeche(s, x, y, b, h, "flaeche" if stark else "weiss", name=f"Karte {name}")
        r.line.width = Pt(1.75 if stark else 1)
        _setze_farbe(r.line.color, "dunkel" if stark else "zurueck")
        deck.text(s, x + 0.2, y + 0.16, b - 0.4, 0.28, name, (14,), "dunkel", True, name=f"Titel {name}")

    def zeilen_(x, y, b, h, name, texte, groessen=(16, 15, 14, 13, 12), fett=False):
        """Text; bei Paaren [Begriff, Inhalt] steht der Begriff fett voran."""
        paare = [t for t in texte if isinstance(t, (list, tuple))]
        roh = [f"{t[0]}: {_text(t[1])}" if isinstance(t, (list, tuple)) else _text(t) for t in texte]
        deck.text(s, x + 0.2, y, b - 0.4, h, roh, groessen, fett=fett, name=name)
        if paare:
            for p, t in zip(s.shapes[-1].text_frame.paragraphs, texte):
                if isinstance(t, (list, tuple)):
                    r, pt = p.runs[0], p.runs[0].font.size.pt
                    ganz = r.text
                    r.text, r.font.bold = ganz[: len(str(t[0])) + 1], True
                    deck._absatz(p, ganz[len(str(t[0])) + 1:], pt, "tinte", False)

    liste = lambda v: v if isinstance(v, list) else [v or ""]
    g, y0 = 0.2, OBEN - 0.05
    ganz = UNTEN - y0
    bl, br = 3.15, 3.15
    bm = BREITE - 2 * RAND - bl - br - 2 * g
    xm, xr = RAND + bl + g, RAND + bl + bm + 2 * g
    hh = (ganz - g) / 2
    for x, b, felder in ((RAND, bl, (("Problem", "problem"), ("Auftrag", "auftrag"))), (xr, br, (("Team", "team"), ("Zeitplan und Umfang", "zeitplan")))):
        for i, (titel, feld) in enumerate(felder):
            y = y0 + i * (hh + g)
            karte(x, y, b, hh, titel)
            zeilen_(x, y + 0.52, b, hh - 0.62, titel, liste(f.get(feld)))
    unten = [t for t in (f.get("neben") and f"({f['neben']})", f.get("zusammenhang")) if t]
    hz = texthoehe([f["zusammenhang"]], bm, 14, True) if f.get("zusammenhang") else 0
    hu = (0.1 + (0.28 if f.get("neben") else 0) + hz) if unten else 0
    hk = (ganz - hu - g * (len(kpi) - 1)) / len(kpi)
    for i, e in enumerate(kpi):
        y = y0 + i * (hk + g)
        karte(xm, y, bm, hk, str(e.get("titel") or "OFFEN"), True)
        zeilen_(xm, y + 0.48, bm, hk - 0.95, f"Frage {i + 1}", [e.get("frage") or "OFFEN", *([["Beispiel", e["beispiel"]]] if e.get("beispiel") else [])], (15, 14, 13, 12))
        zeilen_(xm, y + hk - 0.42, bm, 0.32, f"Ziel {i + 1}", [["Ziel", e.get("ziel") or "OFFEN"]], (16, 15, 14), True)
        for r in s.shapes[-1].text_frame.paragraphs[0].runs:
            r.font.bold = True
            _setze_farbe(r.font.color, "dunkel")
    if f.get("neben"):
        deck.text(s, xm, UNTEN - hu + 0.1, bm, 0.24, f"({f['neben']})", (12, 11), "grau", name="Nebenkennzahlen")
    if f.get("zusammenhang"):
        deck.text(s, xm, UNTEN - hz, bm, hz, f["zusammenhang"], (14,), "dunkel", True, name="Zusammenhang")


def _f_kennzahlen(k, s, f):
    from .pptx_bau import BREITE, RAND

    deck, w = k["deck"], f.get("werte") or []
    if not 1 <= len(w) <= 4:
        raise DatenFehler(f"{deck.ort}: 'werte' braucht 1 bis 4 Einträge mit zahl und text.")
    txt = f.get("text")
    txt = [txt] if isinstance(txt, str) else (txt or [])
    h = 2.45 if txt else 3.4
    b = (BREITE - 2 * RAND - 0.3 * (len(w) - 1)) / len(w)
    gz = deck.passend([e.get("zahl", "OFFEN") for e in w], b - 0.6, 1.0, (54, 48, 40, 32, 26, 20), True)
    gt = deck.passend([e.get("text", "") for e in w], b - 0.6, h - 1.6, (18, 16, 14))
    for i, e in enumerate(w):
        x, stark = RAND + i * (b + 0.3), bool(e.get("stark"))
        deck.flaeche(s, x, OBEN, b, h, "dunkel" if stark else "flaeche", name=f"Kennzahl {i + 1}")
        deck.text(s, x + 0.3, OBEN + 0.3, b - 0.6, 1.0, e.get("zahl", "OFFEN"), (gz,), "weiss" if stark else "tinte", True, name=f"Zahl {i + 1}")
        deck.text(s, x + 0.3, OBEN + 1.4, b - 0.6, h - 1.6, e.get("text", ""), (gt,), "weiss" if stark else "grau", name=f"Bedeutung {i + 1}")
    if txt:
        deck.text(s, RAND, OBEN + h + 0.35, BREITE - 2 * RAND, UNTEN - OBEN - h - 0.35, txt, (20, 18, 16, 14), abstand=8, name="Einordnung")


def _f_karten(k, s, f):
    from .pptx_bau import BREITE, RAND, texthoehe

    deck, c = k["deck"], f.get("karten") or []
    if not 2 <= len(c) <= 6:
        raise DatenFehler(f"{deck.ort}: 'karten' braucht 2 bis 6 Einträge mit titel und text.")
    sp = len(c) if len(c) <= 3 else 2 if len(c) == 4 else 3
    zl = -(-len(c) // sp)
    b, h = (BREITE - 2 * RAND - 0.3 * (sp - 1)) / sp, (UNTEN - OBEN - 0.3 * (zl - 1)) / zl
    kt = deck.passend([e.get("titel", "") for e in c], b - 0.56, 0.35, (22, 20, 18, 16), True)
    hk = max(texthoehe([str(e.get("titel", ""))], b - 0.56, kt, True) for e in c)
    ks = deck.passend([e.get("text", "") for e in c], b - 0.8, h - hk - 0.6, (20, 18, 16, 14))
    bedarf = max(texthoehe(e["text"] if isinstance(e.get("text"), list) else [str(e.get("text", ""))], b - 0.8, ks) for e in c) + hk + 0.7
    h = min(h, max(bedarf, 2.4 if zl == 1 else 1.6))
    for i, e in enumerate(c):
        x, y = RAND + (i % sp) * (b + 0.3), OBEN + (i // sp) * (h + 0.3)
        deck.flaeche(s, x, y, b, h, name=f"Karte {i + 1}")
        deck.text(s, x + 0.28, y + 0.25, b - 0.56, max(hk, 0.35), e.get("titel", ""), (kt,), fett=True, name=f"Kartentitel {i + 1}")
        t = e.get("text", "")
        deck.text(s, x + 0.28, y + 0.25 + hk + 0.14, b - 0.56, h - hk - 0.55, t, (ks,), punkte=isinstance(t, list), name=f"Kartentext {i + 1}")


def _f_tabelle(k, s, f):
    from .pptx_bau import BREITE, RAND

    t = f.get("tabelle") or {}
    kopf, zeil = t.get("kopf") or [], t.get("zeilen") or []
    if not zeil:
        kopf, zeil = kopf or ["Inhalt"], [["OFFEN: Zeilen ergänzen"] + [""] * (max(len(kopf), 1) - 1)]
        k["maengel"].append(f"{k['deck'].ort}: OFFEN: Zeilen der Tabelle ergänzen")
    if any(len(z) != len(kopf) for z in zeil):
        raise DatenFehler(f"{k['deck'].ort}: Jede Tabellenzeile braucht {len(kopf)} Felder.")
    k["deck"].tabelle(s, RAND, OBEN - 0.05, BREITE - 2 * RAND, UNTEN - OBEN, kopf, zeil, t.get("anteile"))


def _f_ursachen(k, s, f):
    """Hypothesen mit Status direkt aus dem Projektstand."""
    from .pptx_bau import BREITE, RAND

    nur = f.get("nur")
    hyp = [h for h in k["d"].get("hypothesen") or [] if not nur or h.get("id") in nur]
    if not hyp:
        hyp = [{"id": "", "aussage": "OFFEN: Noch keine Ursachen im Projektstand", "status": "offen"}]
        k["maengel"].append(f"{k['deck'].ort}: OFFEN: keine Ursachen im Projektstand")
    hyp = sorted(hyp, key=lambda h: ("bestaetigt", "verworfen", "offen").index(h.get("status") or "offen"))
    z = [[h.get("aussage"), STATUS[h.get("status") or "offen"], h.get("befund") or ("noch zu prüfen" if (h.get("status") or "offen") == "offen" else "OFFEN: Befund in einem Satz")] for h in hyp]
    if any("OFFEN" in c for r in z for c in r):
        k["maengel"].append(f"{k['deck'].ort}: OFFEN: 'befund' je geprüfter Hypothese in projekt.yaml ergänzen")
    k["deck"].tabelle(s, RAND, OBEN - 0.05, BREITE - 2 * RAND, UNTEN - OBEN, ["Mögliche Ursache", "Status", "Was die Daten zeigen"], z, [4, 1.5, 6])


def _f_phasen(k, s, f):
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR
    from .pptx_bau import BREITE, RAND

    deck, st = k["deck"], f.get("schritte") or {}
    b = (BREITE - 2 * RAND - 0.2 * 4) / 5
    gr = deck.passend([st.get(p) or "" for p in projekt.PHASEN], b - 0.15, 3.0, (18, 16, 14))
    for i, p in enumerate(projekt.PHASEN):
        x = RAND + i * (b + 0.2)
        g = (k["d"].get("gates") or {}).get(p) or {}
        fertig = g.get("entscheid") == "bestanden"
        deck.flaeche(s, x, OBEN, b, 0.75, "dunkel" if fertig else "flaeche", MSO_SHAPE.PENTAGON, f"Pfeil {p.capitalize()}")
        deck.text(s, x + 0.2, OBEN + 0.1, b - 0.55, 0.55, p.capitalize(), (18,), "weiss" if fertig else "grau", True, anker=MSO_ANCHOR.MIDDLE, name=p.capitalize())
        deck.text(s, x + 0.05, OBEN + 1.4, b - 0.15, 3.0, st.get(p) or f"OFFEN: Ergebnis {p.capitalize()}", (gr,), name=f"Ergebnis {p.capitalize()}")
        if not st.get(p):
            k["maengel"].append(f"{deck.ort}: OFFEN: Ergebnis {p.capitalize()}")
        gate = f"Gate am {_text(g['datum'])}" if fertig and g.get("datum") else {"bestanden": "Gate bestanden", "auflagen": "Gate mit Auflagen", "stopp": "Gate gestoppt"}.get(g.get("entscheid"), "Gate steht aus")
        deck.text(s, x + 0.05, OBEN + 0.92, b - 0.1, 0.3, gate, (12,), "grau", name=f"Gate {p.capitalize()}")


def _f_nutzen(k, s, f):
    """Erwarteter und bestätigter Nutzen aus dem Projektstand, nie zusammengezählt."""
    from .pptx_bau import BREITE, RAND

    deck, n = k["deck"], k["d"].get("nutzen") or {}
    chf = lambda v: f"CHF {zahl(round(v))}" if _num(v) else (_text(v) if v else None)
    art = NUTZEN_ART.get(n.get("art")) or "OFFEN: Art des Nutzens"
    best = n.get("bestaetigt_chf") is not None and n.get("bestaetigt_durch")
    e = [(chf(n.get("erwartet_chf")) or "OFFEN: erwartet", f"pro Jahr erwartet, {art}", False)]
    e.append((chf(n["bestaetigt_chf"]), f"pro Jahr bestätigt durch {n['bestaetigt_durch']}, {art}", True) if best else ("offen", "Noch nicht von Finanzen oder Sponsor bestätigt", False))
    for t in (e[0][0], art):
        if "OFFEN" in t:
            k["maengel"].append(f"{deck.ort}: {t} (Abschnitt nutzen in projekt.yaml)")
    b = (BREITE - 2 * RAND - 0.3) / 2
    for i, (zahl_, text, stark) in enumerate(e):
        x = RAND + i * (b + 0.3)
        deck.flaeche(s, x, OBEN, b, 2.0, "dunkel" if stark else "flaeche", name=f"Nutzen {i + 1}")
        deck.text(s, x + 0.3, OBEN + 0.25, b - 0.6, 0.85, zahl_, (44, 36, 28, 20), "weiss" if stark else "tinte", True, name=f"Betrag {i + 1}")
        deck.text(s, x + 0.3, OBEN + 1.15, b - 0.6, 0.7, text, (18, 16, 14), "weiss" if stark else "grau", name=f"Bedeutung {i + 1}")
    y = OBEN + 2.35
    z = [("Rechenweg", n.get("berechnung") or "OFFEN: Rechenweg"), *([("Weiterer Nutzen", n["weich"])] if n.get("weich") else []), *([("Einordnung", f["text"])] if f.get("text") else [])]
    b = (BREITE - 2 * RAND - 0.4 * (len(z) - 1)) / len(z)
    gr = deck.passend([t for _, t in z], b, UNTEN - y - 0.36, (18, 16, 14))
    for i, (kopf, t) in enumerate(z):
        x = RAND + i * (b + 0.4)
        deck.text(s, x, y, b, 0.3, kopf, (14,), "grau", True, name=kopf)
        deck.text(s, x, y + 0.36, b, UNTEN - y - 0.36, t, (gr,), name=f"{kopf} Text")


def _bis(v):
    t = _text(v) if v else ""
    return f"bis {t}" if re.match(r"\d|Ende|Mitte|Anfang", t) else t or None


def _f_entscheid(k, s, f):
    from .pptx_bau import BREITE, RAND

    deck, br = k["deck"], BREITE - 2 * RAND
    p = f.get("punkte") or []
    if not p:
        k["maengel"].append(f"{deck.ort}: OFFEN: 'punkte' mit was, wer und bis ergänzen")
    h = deck.text(s, RAND, OBEN - 0.05, br, 1.1, f.get("antrag") or "OFFEN: Was soll heute entschieden werden?", (24, 22, 20, 18), "weiss", name="Antrag")
    if not f.get("antrag"):
        k["maengel"].append(f"{deck.ort}: OFFEN: 'antrag' formulieren")
    y = OBEN + h + 0.35
    platz = UNTEN - y - (0.85 if f.get("folgen") else 0)
    if p:
        hz = min(platz / len(p), 0.85)
        for i, e in enumerate(p):
            e = e if isinstance(e, dict) else {"was": e}
            yy = y + i * hz
            deck.flaeche(s, RAND, yy, 0.42, 0.42, "akzent", form=9, name=f"Nummer {i + 1}")
            deck.text(s, RAND, yy + 0.09, 0.42, 0.26, i + 1, (14,), "weiss", True, mitte=True, name=f"Ziffer {i + 1}")
            deck.text(s, RAND + 0.65, yy + 0.05, 7.4, hz - 0.1, e.get("was", ""), (18, 16, 14), "weiss", name=f"Punkt {i + 1}")
            deck.text(s, RAND + 8.4, yy + 0.05, br - 8.4, hz - 0.1, ", ".join(_text(v) for v in (e.get("wer"), _bis(e.get("bis"))) if v), (18, 16, 14), "zurueck", name=f"Wer {i + 1}")
    if f.get("folgen"):
        deck.text(s, RAND, UNTEN - 0.6, br, 0.65, f"Ohne Entscheid: {f['folgen']}", (16, 14), "zurueck", name="Folgen")


def _a3(k, alle):
    """Einseiter im Format A3 quer: links Problem bis Ursachen, rechts Massnahmen bis Nutzen."""
    from .pptx_bau import RAND, texthoehe

    deck, sp, d = k["deck"], setze_ein(k["sp"], k["d"]), k["d"]
    deck.ort = "A3"
    s = deck.folie("inhalt", sp.get("titel") or "OFFEN: Titel", None)
    kopf = " | ".join(t for t in (sp.get("untertitel"), "Übungsprojekt mit künstlichen Daten" if d.get("uebung") and sp.get("kennzeichnung") is not False else None) if t)
    deck.text(s, RAND, 1.12, deck.b - 2 * RAND, 0.3, kopf, (14, 12), "grau", name="Untertitel")
    felder = sp["felder"]
    b, oben, unten = (deck.b - 2 * RAND - 0.4) / 2, 1.65, deck.h - 0.65
    spalten = [[f for f in felder if (f.get("spalte") or 1) - 1 == i] for i in (0, 1)]
    liste = lambda f: [str(t) for t in f["text"]] if isinstance(f.get("text"), list) else [str(f.get("text") or "OFFEN: Inhalt")] if f.get("text") or not f.get("diagramm") else []

    def hoehen(fs, pt):
        """Texte erhalten, was sie brauchen; Diagramme teilen sich den Rest."""
        h = [0.75 + texthoehe(liste(f), b - 0.44 - (0.22 if isinstance(f.get("text"), list) else 0), pt) + (0.12 if f.get("diagramm") and f.get("text") else 0) for f in fs]
        rest, dia = unten - oben - 0.25 * (len(fs) - 1) - sum(h), [bool(f.get("diagramm")) for f in fs]
        return [v + (rest / sum(dia) if j else 0 if any(dia) else rest / len(fs)) for v, j in zip(h, dia)], (rest / sum(dia) if any(dia) else rest)

    pt = next((g for g in (16, 15, 14, 13, 12) if all(hoehen(fs, g)[1] >= (2.9 if any(f.get("diagramm") for f in fs) else 0) for fs in spalten if fs)), 12)
    for spalte, fs in enumerate(spalten):
        if not fs:
            continue
        hh, rest = hoehen(fs, pt)
        if rest < (2.2 if any(f.get("diagramm") for f in fs) else 0):
            k["maengel"].append(f"A3: Spalte {spalte + 1} enthält zu viel Text, bitte kürzen")
            hh = [max(v, 1.0) for v in hh]
        y = oben
        for f, h in zip(fs, hh):
            x = RAND + spalte * (b + 0.4)
            deck.ort = f"A3, Feld «{f.get('titel')}»"
            deck.flaeche(s, x, y, b, h, name=str(f.get("titel")))
            deck.text(s, x + 0.22, y + 0.15, b - 0.44, 0.3, f.get("titel") or "OFFEN: Titel", (16,), fett=True, name="Feldtitel")
            yy, hr = y + 0.52, h - 0.67
            t = f.get("text")
            if f.get("diagramm"):
                ht = 0.0
                if t:
                    ht = deck.text(s, x + 0.22, yy, b - 0.44, hr, t, (pt,), punkte=isinstance(t, list), name="Feldtext") + 0.12
                w = deck.flaeche(s, x + 0.22, yy + ht, b - 0.44, hr - ht, "weiss", name="Diagrammfläche")
                _diagramm(k, s, f["diagramm"], x + 0.3, yy + ht + 0.05, b - 0.6, hr - ht - 0.1)
            else:
                deck.text(s, x + 0.22, yy, b - 0.44, hr, t or "OFFEN: Inhalt", (pt,), punkte=isinstance(t, list), name="Feldtext")
                if not t:
                    k["maengel"].append(f"{deck.ort}: OFFEN: Inhalt")
            y += h + 0.25
            alle.append((deck.ort, list(_alle_texte(f)), True))
    alle.append(("A3", [sp.get("titel"), sp.get("untertitel")], True))


# --- PDF ---------------------------------------------------------------------------------
def pdf(pptx: str | Path) -> Path | None:
    """Mit LibreOffice in PDF wandeln; None, wenn es nicht installiert ist oder scheitert."""
    prog = shutil.which("soffice") or shutil.which("libreoffice")
    if not prog:
        return None
    pptx = Path(pptx).resolve()
    with tempfile.TemporaryDirectory() as t:
        try:
            subprocess.run([prog, f"-env:UserInstallation=file://{t}/profil", "--headless", "--convert-to", "pdf", "--outdir", t, str(pptx)], capture_output=True, timeout=180, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return None
        q = Path(t) / f"{pptx.stem}.pdf"
        return Path(shutil.copy(q, pptx.with_suffix(".pdf"))) if q.exists() else None


# --- Entwurf -----------------------------------------------------------------------------
def entwurf(ordner: str | Path, fmt: str, phase: str | None = None) -> Path:
    """Foliendatei aus dem Projektstand vorbereiten. Was fehlt, steht als OFFEN da."""
    from .folien_entwurf import inhalt

    ordner = Path(ordner)
    if ordner.is_file():
        ordner = ordner.parent
    d = projekt.lade(ordner)
    if fmt not in FORMATE:
        raise DatenFehler(f"Format wählen: {', '.join(FORMATE)}")
    if fmt == "gate":
        phase = (phase or projekt.aktuelle_phase(d) or "control").lower()
        if phase not in projekt.PHASEN:
            raise DatenFehler(f"Unbekannte Phase '{phase}'.")
    else:
        phase = None
    ziel = ordner / "praesentationen" / (f"gate-{phase}.yaml" if phase else f"{fmt}.yaml")
    if ziel.exists():
        raise DatenFehler(f"{ziel} besteht bereits und wird nicht überschrieben.")
    ziel.parent.mkdir(exist_ok=True)
    kopf = "# Inhalt der Folien. Bauen: python -m lss folien bauen DATEI --pdf\n# {kennzahl.basis.wert} usw. holt Werte aus projekt.yaml. OFFEN = noch zu ergänzen.\n"
    ziel.write_text(kopf + yaml.safe_dump(inhalt(d, fmt, phase), allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    return ziel
