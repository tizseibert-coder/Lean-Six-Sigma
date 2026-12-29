"""Übungsfragen: Wissensfragen aus lernen/*.yaml und gerechnete Aufgaben mit frischen Zahlen."""
from __future__ import annotations

import csv
import math
import random
import re
from datetime import date
from pathlib import Path

import yaml

from .daten import DatenFehler

WURZEL = Path(__file__).resolve().parent.parent
BANK = WURZEL / "lernen" / "green-belt.yaml"
THEMEN = {
    "grundlagen": ("Lean, Six Sigma und DMAIC", "lss-projekt"),
    "define": ("Auftrag, Kunde, Prozessgrenzen", "lss-define"),
    "prozesskennzahlen": ("Takt, Durchlaufzeit, Engpass", "lss-lean"),
    "beschreibend": ("Lage, Streuung, Diagramme", "lss-statistik"),
    "messen": ("Datenerhebung und Messsystem", "lss-measure"),
    "regelkarten": ("Stabilität und Regelkarten", "lss-statistik"),
    "faehigkeit": ("Cp, Cpk, DPMO, Ausbeute", "lss-statistik"),
    "ursachen": ("Ishikawa, 5-mal Warum, FMEA", "lss-analyze"),
    "schliessend": ("Bereiche, Tests, Zusammenhänge", "lss-statistik"),
    "lean": ("Verschwendung, 5S, SMED, Poka Yoke, TPM", "lss-lean"),
    "fluss": ("Fliessfertigung, Pull und Kanban", "lss-lean"),
    "loesungen": ("Lösungen, Pilot und Veränderung", "lss-improve"),
    "control": ("Kontrollplan und Übergabe", "lss-control"),
}
AUFGABEN = {}


def aufgabe(thema):
    def merke(f):
        AUFGABEN[f.__name__] = (thema, f)
        return f
    return merke


def z(x, st=2, einheit=""):
    """Zahl in Schweizer Schreibweise."""
    t = f"{x:,.{st}f}".replace(",", "'")
    return t + (f" {einheit}" if einheit else "")


@aufgabe("prozesskennzahlen")
def taktzeit(r):
    schicht, pause = r.choice([480, 510, 540]), r.choice([30, 45, 60])
    bedarf = r.choice([150, 180, 200, 225, 250, 300])
    t = (schicht - pause) * 60 / bedarf
    return (f"Eine Schicht dauert {schicht} Minuten, davon sind {pause} Minuten Pause. Der Kunde braucht {bedarf} Stück pro Schicht. Wie gross ist die Taktzeit?",
            z(t, 0, "Sekunden je Stück"), [z(schicht * 60 / bedarf, 0, "Sekunden je Stück"), z((schicht + pause) * 60 / bedarf, 0, "Sekunden je Stück"), z(bedarf * 60 / (schicht - pause), 0, "Sekunden je Stück")],
            f"Verfügbare Zeit ({schicht} − {pause}) × 60 s geteilt durch den Bedarf {bedarf}. Pausen zählen nicht zur verfügbaren Zeit.")


@aufgabe("prozesskennzahlen")
def little(r):
    er, tage = r.choice([15, 20, 25, 40]), r.choice([4, 5, 6, 8, 12])
    a, b = r.randint(2, tage * er // 10 - 1) * 5, 0
    b = er * tage - a
    return (f"Vor zwei Arbeitsschritten liegen {a} und {b} Teile, sonst ist kein Bestand im Prozess. Fertig werden {er} Teile pro Tag. Wie lang ist die mittlere Durchlaufzeit?",
            z(tage, 1, "Tage"), [z(max(a, b) / er, 1, "Tage"), z(tage * 2, 1, "Tage"), z(er / tage, 1, "Tage")],
            f"Gesetz von Little: Bestand ÷ Ausstoss = ({a} + {b}) ÷ {er}. Es gilt im Mittel bei eingeschwungenem Prozess.")


@aufgabe("prozesskennzahlen")
def wertschoepfung(r):
    va, tage, std = r.choice([12, 18, 24, 36]), r.choice([2, 3, 4, 5]), 8
    ges = tage * std * 60
    return (f"Ein Auftrag braucht {tage} Arbeitstage zu {std} Stunden vom Start bis zum Ende. Davon sind {va} Minuten wertschöpfend. Wie gross ist der Wertschöpfungsanteil (PCE)?",
            z(100 * va / ges, 2, "%"), [z(100 * va / (tage * 24 * 60), 2, "%"), z(100 * va / (std * 60), 2, "%"), z(va / ges, 4, "%")],
            f"{va} ÷ ({tage} × {std} × 60) Minuten. Zeiten in derselben Einheit und in Arbeitszeit rechnen.")


@aufgabe("prozesskennzahlen")
def engpass(r):
    ct = r.sample([24, 30, 36, 40, 45, 48, 60, 72], 4)
    return (f"Vier Schritte laufen nacheinander mit Zykluszeiten von {', '.join(map(str, ct))} Sekunden. Wie viele Teile pro Stunde schafft die Linie höchstens?",
            z(3600 / max(ct), 1), [z(3600 / min(ct), 1), z(3600 / (sum(ct) / 4), 1), z(3600 / sum(ct), 1)],
            f"Der langsamste Schritt bestimmt den Ausstoss: 3600 ÷ {max(ct)}.")


@aufgabe("fluss")
def werker(r):
    takt, k, frei = r.choice([50, 55, 60]), r.randint(3, 6), r.choice([0.2, 0.3, 0.4])
    inhalt = round(takt * (k - 1 + frei))
    return (f"Ein Produkt braucht {inhalt} Sekunden Handarbeit, die Taktzeit ist {takt} Sekunden. Wie viele Personen braucht die Zelle mindestens?",
            str(k), [str(k - 1), str(k + 1), str(k + 2)], f"{inhalt} ÷ {takt} = {z(inhalt / takt, 2)}. Aufrunden, sonst wird der Takt verfehlt.")


@aufgabe("fluss")
def maschinentakt(r):
    m, e, ru, los = r.choice([35, 40, 45]), r.choice([6, 8, 10]), r.choice([20, 30, 40]), r.choice([100, 200, 300])
    return (f"Eine Maschine bearbeitet ein Teil in {m} Sekunden, Einlegen und Entnehmen dauern zusammen {e} Sekunden. Gerüstet wird {ru} Minuten je Los zu {los} Teilen. Wie gross ist die effektive Zykluszeit je Teil?",
            z(m + e + ru * 60 / los, 1, "Sekunden"), [z(m + e, 1, "Sekunden"), z(m + ru * 60 / los, 1, "Sekunden"), z(m + e + ru / los, 1, "Sekunden")],
            f"{m} + {e} + {ru} × 60 ÷ {los}. Die Rüstzeit wird auf die Teile des Loses verteilt.")


@aufgabe("lean")
def ruesten(r):
    ges = r.choice([60, 75, 90])
    ext, um = r.choice([12, 15, 18]), r.choice([8, 10, 14])
    return (f"Beim Rüsten steht die Maschine {ges} Minuten. {ext} Minuten davon sind Holen und Wegbringen, das auch bei laufender Maschine geht. Weitere {um} Minuten lassen sich durch Vorwärmen ausserhalb der Maschine verlagern. Wie lange steht die Maschine danach?",
            z(ges - ext - um, 0, "Minuten"), [z(ges - ext, 0, "Minuten"), z(ges - um, 0, "Minuten"), z(ext + um, 0, "Minuten")],
            f"{ges} − {ext} − {um}. Beide Anteile werden extern, die Maschine steht nur noch für den internen Rest.")


@aufgabe("faehigkeit")
def dpmo(r):
    n, o = r.choice([400, 500, 800]), r.choice([5, 8, 10])
    e1, e2 = r.randint(4, 9), r.randint(2, 6)
    d = e1 + 3 * e2
    return (f"In {n} geprüften Geräten gibt es je {o} Fehlermöglichkeiten. {e1} Geräte haben je einen Fehler, {e2} Geräte je drei Fehler. Wie gross ist DPMO?",
            z(d / n / o * 1e6, 0), [z((e1 + e2) / n / o * 1e6, 0), z(d / n * 1e6, 0), z((e1 + e2) / n * 1e6, 0)],
            f"DPMO zählt Fehler: {e1} × 1 + {e2} × 3 = {d}. Dann {d} ÷ ({n} × {o}) × 1'000'000.")


@aufgabe("faehigkeit")
def ppm(r):
    n, e1, e2 = r.choice([400, 500, 800]), r.randint(4, 9), r.randint(2, 6)
    return (f"In {n} geprüften Geräten haben {e1} Geräte je einen Fehler und {e2} Geräte je drei Fehler. Wie viele fehlerhafte Teile pro Million (DPPM) sind das?",
            z((e1 + e2) / n * 1e6, 0), [z((e1 + 3 * e2) / n * 1e6, 0), z((e1 + 3 * e2) / (n * 3) * 1e6, 0), z(e2 / n * 1e6, 0)],
            f"DPPM zählt fehlerhafte Einheiten, nicht Fehler: ({e1} + {e2}) ÷ {n} × 1'000'000.")


@aufgabe("faehigkeit")
def ausbeute(r):
    y = r.sample([90, 92, 94, 95, 96, 97, 98, 99], 3)
    p = math.prod(v / 100 for v in y) * 100
    return (f"Drei Schritte haben eine Ausbeute von {y[0]} %, {y[1]} % und {y[2]} %. Welcher Anteil läuft ohne Nacharbeit durch alle drei?",
            z(p, 1, "%"), [z(sum(y) / 3, 1, "%"), z(min(y), 1, "%"), z(sum(y) - 200 - 3, 1, "%")],
            "Die Ausbeuten der Schritte werden multipliziert (Rolled Throughput Yield).")


@aufgabe("faehigkeit")
def cp(r):
    m, tol, s = r.choice([20, 50, 80]), r.choice([0.6, 0.9, 1.2]), r.choice([0.1, 0.15, 0.2])
    v = r.choice([0.1, 0.15, 0.2])
    return (f"Die Toleranz reicht von {z(m - tol)} bis {z(m + tol)} mm. Der stabile Prozess hat den Mittelwert {z(m + v)} mm und die Streuung σ = {z(s)} mm. Wie gross ist Cp?",
            z(2 * tol / (6 * s)), [z((tol - v) / (3 * s)), z(2 * tol / (3 * s)), z((tol + v) / (3 * s))],
            f"Toleranzbreite {z(2 * tol)} ÷ (6 × {z(s)}). Cp berücksichtigt die Lage des Mittelwerts nicht.")


@aufgabe("faehigkeit")
def cpk(r):
    m, tol, s = r.choice([20, 50, 80]), r.choice([0.6, 0.9, 1.2]), r.choice([0.1, 0.15, 0.2])
    v = r.choice([-0.2, -0.15, 0.15, 0.2])
    return (f"Die Toleranz reicht von {z(m - tol)} bis {z(m + tol)} mm. Der stabile Prozess hat den Mittelwert {z(m + v)} mm und die Streuung σ = {z(s)} mm. Wie gross ist Cpk?",
            z((tol - abs(v)) / (3 * s)), [z(2 * tol / (6 * s)), z((tol + abs(v)) / (3 * s)), z((tol - abs(v)) / (6 * s))],
            f"Abstand zur näheren Grenze {z(tol - abs(v))} ÷ (3 × {z(s)}).")


@aufgabe("regelkarten")
def einzelwertkarte(r):
    m, mr = r.choice([42, 55, 68]), r.choice([2.0, 3.0, 4.0])
    return (f"Eine Einzelwertkarte hat den Mittelwert {m} Minuten und die mittlere gleitende Spannweite {z(mr, 1)} Minuten. Wo liegt die obere Eingriffsgrenze? (Faktor 2.66)",
            z(m + 2.66 * mr, 1, "Minuten"), [z(m + 3 * mr, 1, "Minuten"), z(m + 3.267 * mr, 1, "Minuten"), z(3.267 * mr, 1, "Minuten")],
            f"{m} + 2.66 × {z(mr, 1)}. Der Faktor 2.66 ist 3 ÷ 1.128; 3.267 gehört zur Karte der Spannweiten.")


@aufgabe("schliessend")
def vertrauensbereich(r):
    n, t = r.choice([(16, 2.13), (25, 2.06), (36, 2.03)])
    m, s = r.choice([20.4, 35.2, 60.5]), r.choice([1.2, 1.8, 2.4])
    h, q = t * s / math.sqrt(n), lambda h: f"{z(m - h)} bis {z(m + h)}"
    return (f"Eine Stichprobe mit n = {n} hat den Mittelwert {m} und die Standardabweichung {s}. Der t-Wert für 95 % ist {t}. Wie lautet der 95-%-Vertrauensbereich für den Mittelwert?",
            q(h), [q(t * s), q(s / math.sqrt(n)), q(t * s / n)], f"{m} ± {t} × {s} ÷ √{n}. Der Bereich gilt für den Mittelwert, nicht für einzelne Werte.")


@aufgabe("ursachen")
def rpz(r):
    b, a, e = r.sample([2, 3, 4, 5, 6, 7, 8, 9], 3)
    n = r.choice([x for x in range(1, a + e) if x < e] or [1])
    return (f"Ein Risiko hat Bedeutung {b}, Auftreten {a} und Entdeckung {e}. Eine neue Prüfung verbessert die Entdeckung auf {n}. Wie gross ist die Risikoprioritätszahl danach?",
            str(b * a * n), [str(b * a * e), str(b + a + n), str(b * a * (e + n))], f"{b} × {a} × {n}. Die Bedeutung des Fehlers ändert sich durch eine Prüfung nicht.")


@aufgabe("messen")
def gage(r):
    anteil = r.choice([4, 9, 16, 25])
    ges = r.choice([1.0, 4.0])
    return (f"Die Varianz des Messsystems beträgt {z(ges * anteil / 100)}, die gesamte Varianz {z(ges)}. Wie gross ist die Messstreuung in Prozent der gesamten Streuung (% Study Variation)?",
            z(10 * math.sqrt(anteil), 0, "%"), [z(anteil, 0, "%"), z(100 - anteil, 0, "%"), z(100 - 10 * math.sqrt(anteil), 0, "%")],
            f"Streuung ist die Wurzel der Varianz: √({z(ges * anteil / 100)} ÷ {z(ges)}). Die {anteil} % sind der Anteil an der Varianz (% Contribution). Beide Angaben nicht verwechseln.")


@aufgabe("beschreibend")
def median(r):
    w = sorted(r.sample(range(12, 30), 6))
    w.append(w[-1] + r.choice([30, 40, 50]))
    g = w[:]
    r.shuffle(g)
    return (f"Sieben Bearbeitungszeiten in Minuten: {', '.join(map(str, g))}. Wie gross ist der Median?",
            z(w[3], 1, "Minuten"), [z(sum(w) / 7, 1, "Minuten"), z(g[3] if g[3] != w[3] else w[4], 1, "Minuten"), z((w[0] + w[-1]) / 2, 1, "Minuten")],
            f"Sortiert: {', '.join(map(str, w))}. Der mittlere Wert zählt, der Ausreisser {w[-1]} verändert ihn nicht.")


@aufgabe("beschreibend")
def normalanteil(r):
    m, s = r.choice([40, 60, 100]), r.choice([2, 3, 5])
    k, p = r.choice([(1, "68 %"), (2, "95 %"), (3, "99.7 %")])
    return (f"Ein Merkmal ist normalverteilt mit Mittelwert {m} und Standardabweichung {s}. Welcher Anteil liegt ungefähr zwischen {m - k * s} und {m + k * s}?",
            p, [x for x in ("50 %", "68 %", "95 %", "99.7 %") if x != p], f"Die Grenzen liegen {k} Standardabweichungen neben dem Mittelwert.")


KARTEN = {"I-MR-Karte": "Einmal pro Tag wird eine einzelne Ofentemperatur gemessen.",
          "X̄-R-Karte": "Jede Stunde werden fünf Wellen gemessen und als Gruppe ausgewertet.",
          "p-Karte": "Täglich wird der Anteil unvollständiger Anträge erfasst, die Zahl der Anträge schwankt.",
          "np-Karte": "Aus jedem Los werden genau 100 Teile geprüft und die fehlerhaften Teile gezählt.",
          "c-Karte": "An jedem gleich grossen Blech werden die Kratzer gezählt.",
          "u-Karte": "An unterschiedlich langen Stoffbahnen wird die Zahl der Webfehler je Meter erfasst."}
TESTS = {"t-Test für eine Stichprobe": "Weicht die mittlere Füllmenge einer Anlage vom Sollwert 500 ml ab?",
         "t-Test für zwei Stichproben": "Unterscheiden sich die mittleren Lieferzeiten zweier unabhängiger Lieferanten?",
         "gepaarter t-Test": "Dieselben 12 Teile werden vor und nach dem Polieren gemessen. Hat sich der Mittelwert geändert?",
         "Varianzanalyse (ANOVA)": "Unterscheiden sich die mittleren Durchmesser von vier Maschinen?",
         "Chi-Quadrat-Test": "Unterscheidet sich der Anteil fehlerhafter Teile zwischen drei Schichten?"}


@aufgabe("regelkarten")
def kartenwahl(r):
    k = r.choice(list(KARTEN))
    return (f"{KARTEN[k]} Welche Regelkarte passt?", k, r.sample([x for x in KARTEN if x != k], 3),
            "Zuerst fragen: gemessen oder gezählt? Gemessen: Einzelwert oder Gruppe. Gezählt: fehlerhafte Einheiten (np, p) oder Fehler (c, u), mit gleicher (np, c) oder schwankender Menge (p, u).")


@aufgabe("schliessend")
def testwahl(r):
    k = r.choice(list(TESTS))
    return (f"{TESTS[k]} Die Voraussetzungen sind geprüft. Welches Verfahren passt?", k, r.sample([x for x in TESTS if x != k], 3),
            "Zuerst fragen: Mittelwert oder Anteil? Dann: ein Sollwert, zwei Gruppen, dieselben Teile zweimal oder mehr als zwei Gruppen?")


@aufgabe("schliessend")
def entscheid(r):
    p = r.choice([0.002, 0.012, 0.03, 0.08, 0.21, 0.46])
    sig = p < 0.05
    ja, nein = "Der Unterschied ist signifikant; ob er wichtig ist, zeigt seine Grösse.", "Ein Unterschied ist nicht nachgewiesen; ausgeschlossen ist er damit nicht."
    return (f"Ein Vergleich zweier Mittelwerte ergibt p = {p}. Vorher vereinbart war ein Niveau von 5 %. Was stimmt?", ja if sig else nein,
            [nein if sig else ja, "Es ist bewiesen, dass die beiden Mittelwerte gleich sind.", f"Mit {z(100 * (1 - p), 1)} % Wahrscheinlichkeit gibt es einen Unterschied."],
            f"p {'<' if sig else '≥'} 0.05. Der p-Wert sagt, wie ungewöhnlich die Daten wären, wenn es keinen Unterschied gäbe. Er ist nicht die Wahrscheinlichkeit einer Hypothese.")


def bank(pfad=BANK) -> list[dict]:
    """Wissensfragen lesen und prüfen."""
    try:
        d = yaml.safe_load(Path(pfad).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as e:
        raise DatenFehler(f"Fragen nicht lesbar: {pfad} ({e})") from e
    aus = []
    for i, q in enumerate((d or {}).get("fragen", []), 1):
        fehlt = [k for k in ("thema", "frage", "richtig", "falsch", "erklaerung") if not q.get(k)]
        if fehlt or q["thema"] not in THEMEN or len(q["falsch"]) != 3 or len({str(x) for x in [q["richtig"], *q["falsch"]]}) != 4:
            raise DatenFehler(f"{pfad}, Frage {i}: Thema, Frage, eine richtige und drei verschiedene falsche Antworten und eine Erklärung angeben.")
        aus.append({**q, "id": q.get("id") or f"{Path(pfad).stem}-{i}"})
    return aus


def rechenaufgabe(name: str, r: random.Random) -> dict:
    thema, f = AUFGABEN[name]
    for _ in range(50):  # neue Zahlen, falls zwei Antworten gleich wären
        frage, richtig, falsch, erkl = f(r)
        if len({richtig, *falsch}) == 4:
            return {"id": name, "thema": thema, "frage": frage, "richtig": richtig, "falsch": falsch, "erklaerung": erkl}
    raise DatenFehler(f"Aufgabe {name} liefert keine vier verschiedenen Antworten.")


def _csv(pfad) -> list[dict]:
    p = Path(pfad)
    if not p.exists():
        return []
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def stand(ablage) -> dict:
    """Treffer je Thema aus den letzten zehn Antworten."""
    z_ = _csv(Path(ablage) / "lernstand.csv")
    aus = []
    for k, (titel, skill) in THEMEN.items():
        a = [int(x["richtig"]) for x in z_ if x["thema"] == k][-10:]
        q = sum(a) / len(a) if a else None
        aus.append({"thema": k, "titel": titel, "skill": skill, "beantwortet": sum(x["thema"] == k for x in z_), "zuletzt_richtig": f"{sum(a)} von {len(a)}",
                    "stufe": "nicht geübt" if not a else "zu wenig Antworten" if len(a) < 5 else "sicher" if q >= 0.8 else "üben", "quote": q})
    rang = {"üben": 0, "nicht geübt": 1, "zu wenig Antworten": 2, "sicher": 3}
    n = sorted(aus, key=lambda x: (rang[x["stufe"]], x["quote"] or 0))
    offen = [x["thema"] for x in n if x["stufe"] != "sicher"]
    return {"themen": aus, "naechste": offen[:3], "aussage": f"{sum(x['stufe'] == 'sicher' for x in aus)} von {len(aus)} Themen sicher, {len(z_)} Antworten insgesamt." + (f" Als Nächstes: {', '.join(offen[:3])}." if offen else ""),
            "warnungen": ["Der Stand zeigt, was du hier geübt hast. Er sagt nicht voraus, ob du eine Prüfung bestehst."]}


def quiz(anzahl=10, themen=None, seed=None, ablage="privat/lernen", zusatz=()) -> dict:
    """Fragen mischen und mit Lösungen ablegen. Schwache Themen kommen häufiger."""
    unbekannt = [t for t in themen or [] if t not in THEMEN]
    if unbekannt:
        raise DatenFehler(f"Unbekanntes Thema: {', '.join(unbekannt)}. Möglich: {', '.join(THEMEN)}")
    if not 1 <= anzahl <= 100:
        raise DatenFehler("--anzahl zwischen 1 und 100 wählen.")
    seed = random.SystemRandom().randrange(10_000, 100_000) if seed is None else seed
    r = random.Random(seed)
    wissen = bank() + [q for p in zusatz for q in bank(p)]
    ab = Path(ablage)
    sicher = {x["thema"] for x in stand(ab)["themen"] if x["stufe"] == "sicher"}
    zuletzt = {x["frage"]: int(x["richtig"]) for x in _csv(ab / "lernstand.csv")}
    wahl, vorrat = themen or list(THEMEN), {}
    for t in wahl:
        w = [q for q in wissen if q["thema"] == t]
        r.shuffle(w)
        w.sort(key=lambda q: zuletzt.get(q["id"], 0))  # richtig Beantwortetes zuletzt
        c = [n for n, (tt, _) in AUFGABEN.items() if tt == t]
        r.shuffle(c)
        vorrat[t] = [x for i in range(max(len(w), len(c))) for x in (w[i:i + 1] + c[i:i + 1])]
    reihe = []
    runde = 0
    while len(reihe) < anzahl and any(vorrat.values()):
        folge = [t for t in wahl if vorrat[t] and not (t in sicher and runde % 2 and not themen)]
        r.shuffle(folge)
        for t in folge:
            if len(reihe) < anzahl:
                reihe.append(vorrat[t].pop(0))
        runde += 1
    fragen = []
    for q in reihe:
        q = rechenaufgabe(q, r) if isinstance(q, str) else q
        opt = [q["richtig"], *q["falsch"]]
        r.shuffle(opt)
        fragen.append({"id": q["id"], "thema": q["thema"], "frage": q["frage"], "antworten": dict(zip("abcd", map(str, opt))), "loesung": "abcd"[opt.index(q["richtig"])], "erklaerung": q["erklaerung"]})
    ab.mkdir(parents=True, exist_ok=True)
    datei = ab / f"quiz-{seed}.yaml"
    if datei.exists():
        raise DatenFehler(f"{datei} gibt es schon. Anderen --seed wählen.")
    datei.write_text(yaml.safe_dump({"seed": seed, "erstellt": date.today().isoformat(), "ausgewertet": False, "fragen": fragen}, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    return {"datei": str(datei), "fragen": fragen, "gewuenscht": anzahl}


def lies_antworten(text: str, n: int) -> list[str]:
    """«1a 2c 3-» oder «a c -» oder «ac-»."""
    t = text.lower().strip()
    paare = re.findall(r"(\d+)\s*[.:)]?\s*([abcd-])", t)
    if paare:
        if re.sub(r"(\d+)\s*[.:)]?\s*([abcd-])|[\s,;]", "", t):
            raise DatenFehler("Antworten nicht verstanden. Beispiel: --antworten=\"1a 2c 3-\"")
        d = {int(i): a for i, a in paare}
        if len(d) != len(paare) or not set(d) <= set(range(1, n + 1)):
            raise DatenFehler(f"Jede Nummer von 1 bis {n} höchstens einmal angeben.")
        return [d.get(i, "-") for i in range(1, n + 1)]
    a = re.sub(r"[\s,;]", "", t)
    if len(a) != n or set(a) - set("abcd-"):
        raise DatenFehler(f"{n} Antworten erwartet, je a, b, c, d oder - für «weiss nicht». Beispiel: --antworten=\"1a 2c 3-\"")
    return list(a)


def auswerten(datei, antworten: str) -> dict:
    p = Path(datei)
    try:
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        fragen = d["fragen"]
    except (OSError, yaml.YAMLError, KeyError, TypeError) as e:
        raise DatenFehler(f"Kein lesbares Quiz: {datei}") from e
    a = lies_antworten(antworten, len(fragen))
    erg = [{"nr": i, "thema": q["thema"], "frage": q["frage"], "gegeben": q["antworten"].get(g, "weiss nicht"), "richtig": g == q["loesung"], "loesung": f"{q['loesung']}) {q['antworten'][q['loesung']]}", "erklaerung": q["erklaerung"], "id": q["id"]} for i, (q, g) in enumerate(zip(fragen, a), 1)]
    neu = not d.get("ausgewertet")
    if neu:
        s = p.parent / "lernstand.csv"
        kopf = not s.exists()
        with s.open("a", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter=";", lineterminator="\n")
            if kopf:
                w.writerow(["datum", "quiz", "thema", "frage", "richtig"])
            w.writerows([date.today().isoformat(), d.get("seed", ""), x["thema"], x["id"], int(x["richtig"])] for x in erg)
        d["ausgewertet"] = True
        p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    k = sum(x["richtig"] for x in erg)
    return {"ergebnis": erg, "gezaehlt": neu, "aussage": f"{k} von {len(erg)} richtig ({100 * k / len(erg):.0f} %)." + ("" if neu else " Dieses Quiz war schon ausgewertet und zählt nicht noch einmal.")}
