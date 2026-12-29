"""Gliederung je Format. Setzt nur ein, was im Projektstand steht; alles andere bleibt OFFEN."""
from __future__ import annotations

from .folien import _num, abgeleitet
from .projekt import PHASEN

BASIS, ZIEL, ERG = "{kennzahl.basis.wert} {kennzahl.einheit}", "{kennzahl.zielwert} {kennzahl.einheit}", "{kennzahl.ergebnis.wert} {kennzahl.einheit}"
NAECHSTE = dict(zip(PHASEN, (*PHASEN[1:], None)))


def _ergebnissatz(d):
    k, a = d.get("kennzahl") or {}, abgeleitet(d)
    if a["aenderung"] is None:
        return "OFFEN: Ergebnis als Satz mit Zahl"
    b, e = k["basis"]["wert"], k["ergebnis"]["wert"]
    verb = "sinkt" if e < b else "steigt" if e > b else "bleibt"
    ziel = {True: " und erreicht das Ziel", False: ", das Ziel ist noch nicht erreicht", None: ""}[a["erreicht"]]
    return f"Die Zielgrösse {verb} von {{kennzahl.basis.wert}} auf {ERG}{ziel}"


def _ausgang(d, phase):
    return {"art": "kennzahlen", "phase": phase, "titel": "OFFEN: Problem als Satz mit Zahl, ohne Ursache und ohne Lösung",
            "werte": [{"zahl": BASIS, "text": "{kennzahl.name} heute ({kennzahl.basis.zeitraum})"}, {"zahl": ZIEL, "text": "Ziel bis {charter.ende}", "stark": True}], "text": "{charter.problem}"}


def _wirkung(d, phase):
    a = abgeleitet(d)
    w = [{"zahl": BASIS, "text": "vorher ({kennzahl.basis.zeitraum})"}, {"zahl": ERG, "text": "nachher ({kennzahl.ergebnis.zeitraum})", "stark": True}, {"zahl": ZIEL, "text": "Ziel"}]
    t = "Das Ziel ist erreicht." if a["erreicht"] else "Das sind {abgeleitet.zielerreichung} % der geplanten Verbesserung." if a["erreicht"] is False else "OFFEN: Einordnung in einem Satz"
    return {"art": "kennzahlen", "phase": phase, "titel": _ergebnissatz(d), "werte": w, "text": t}


def _auftrag(d, phase="define"):
    return {"art": "tabelle", "phase": phase, "titel": "OFFEN: Auftrag und Grenzen als Satz", "tabelle": {"kopf": ["Punkt", "Vereinbarung"], "anteile": [1.4, 8], "zeilen": [
        ["Ziel", "{charter.ziel}"], ["Im Umfang", "{charter.im_umfang}"], ["Nicht im Umfang", "{charter.nicht_im_umfang}"], ["Sponsor", "{charter.sponsor}"], ["Leitung", "{charter.leitung}"], ["Dauer", "{charter.start} bis {charter.ende}"]]}}


def _betroffene(d):
    h = {"unterstuetzt": "unterstützt", "neutral": "neutral", "dagegen": "dagegen"}
    z = [[str(s.get("name") or "OFFEN"), str(s.get("rolle") or "OFFEN"), h.get(s.get("haltung"), "OFFEN"), str(s.get("massnahme") or "OFFEN: Massnahme")] for s in d.get("stakeholder") or []]
    return {"art": "tabelle", "phase": "define", "titel": "OFFEN: Wer steht hinter dem Projekt, und wer noch nicht?", "tabelle": {"kopf": ["Wer", "Rolle", "Haltung", "Was wir tun"], "anteile": [2, 2.5, 1.3, 5], "zeilen": z}}


def _nutzen(d, phase):
    best = (d.get("nutzen") or {}).get("bestaetigt_chf") is not None and (d.get("nutzen") or {}).get("bestaetigt_durch")
    return {"art": "nutzen", "phase": phase, "titel": "Der Nutzen von CHF {nutzen.bestaetigt_chf} pro Jahr ist bestätigt" if best else "Der Nutzen ist berechnet, aber noch nicht bestätigt"}


def _messsystem():
    return {"art": "karten", "phase": "measure", "titel": "OFFEN: Urteil zum Messsystem als Satz", "karten": [
        {"titel": "Was wir messen", "text": "{kennzahl.operationale_definition}"}, {"titel": "Wie gut wir messen", "text": "Urteil: {messsystem.ergebnis}. OFFEN: Kennwert aus der Auswertung"}, {"titel": "Was das bedeutet", "text": "OFFEN: Folge für das Projekt"}]}


def _verlauf(phase, titel, stuetzt, phasen=False):
    dia = {"art": "regelkarte", "datei": None, "wert": None, "einheit": "{kennzahl.einheit}", "stuetzt": stuetzt, "quelle": None}
    if phasen:
        dia["phase"] = "Phase"
    return {"art": "diagramm", "phase": phase, "titel": titel, "diagramm": dia, "punkte": ["OFFEN: Was zeigt das Bild?", "OFFEN: Was folgt daraus?"]}


def _ursachen(d):
    n = sum(h.get("status") == "bestaetigt" for h in d.get("hypothesen") or [])
    wort = {1: "Eine Ursache ist", 2: "Zwei Ursachen sind", 3: "Drei Ursachen sind"}.get(n, f"{n} Ursachen sind")
    return {"art": "ursachen", "phase": "analyze", "titel": f"{wort} mit Daten bestätigt" if n else "OFFEN: Noch keine Ursache ist bestätigt"}


def _loesungen(d):
    hyp = {str(h.get("id")): h for h in d.get("hypothesen") or []}
    z = [[str(l.get("aussage") or "OFFEN"), str((hyp.get(str(l.get("ursache"))) or {}).get("aussage") or "OFFEN: Ursache"), str(l.get("status") or "OFFEN: Status")] for l in d.get("loesungen") or []]
    return {"art": "tabelle", "phase": "improve", "titel": "OFFEN: Lösung als Satz, mit der Ursache, an der sie ansetzt", "tabelle": {"kopf": ["Lösung", "setzt an dieser Ursache an", "Stand"], "anteile": [4, 4.5, 2], "zeilen": z}}


def _risiken(d):
    z = [[str(r.get("risiko") or "OFFEN"), str(r.get("massnahme") or "OFFEN: Massnahme"), str(r.get("verantwortlich") or "OFFEN")] for r in d.get("risiken") or []]
    return {"art": "tabelle", "phase": "improve", "titel": "OFFEN: Grösstes Risiko und wie es beherrscht wird", "tabelle": {"kopf": ["Risiko", "Massnahme", "Verantwortlich"], "anteile": [4, 5, 2], "zeilen": z}}


def _sicherung():
    return {"art": "karten", "phase": "control", "titel": "OFFEN: Wer sichert das Ergebnis und wie, als Satz", "karten": [
        {"titel": "Verantwortung", "text": "Prozesseigner: {kontrollplan.prozesseigner}"}, {"titel": "Überwachung", "text": "OFFEN: Was wird wie oft geprüft?"}, {"titel": "Reaktion", "text": "{kontrollplan.reaktionsplan}"}]}


def _phasen():
    return {"art": "phasen", "titel": "OFFEN: Vorgehen in einem Satz", "schritte": {p: None for p in PHASEN}}


def _lehren():
    return {"art": "karten", "phase": "control", "titel": "OFFEN: Wichtigste Lehre als Satz", "karten": [{"titel": "Das hat funktioniert", "text": "OFFEN: Lehre"}, {"titel": "Das würden wir ändern", "text": "OFFEN: Lehre"}, {"titel": "Hier ist es übertragbar", "text": "OFFEN: Bereich"}]}


def _entscheid(antrag, folgen=True):
    f = {"art": "entscheid", "titel": "OFFEN: Entscheidfrage als Satz", "antrag": antrag, "punkte": [{"was": "OFFEN: Schritt oder Freigabe", "wer": "OFFEN: Rolle", "bis": "OFFEN: Datum"}]}
    if folgen:
        f["folgen"] = "OFFEN: Was passiert ohne Entscheid?"
    return f


def _je_phase(folien):
    """Deckblatt vor und Zusammenfassung nach den Folien jeder Phase."""
    r = [f for f in folien if not f.get("phase")]
    for p in PHASEN:
        r += [{"art": "phase", "phase": p}, *[f for f in folien if f.get("phase") == p],
              {"art": "mitnehmen", "phase": p, "titel": f"OFFEN: Ergebnis von {p.capitalize()} als Satz", "gemacht": ["OFFEN: Schritt", "OFFEN: Schritt"], "merksatz": "OFFEN: Was soll das Publikum behalten?"}]
    return r


def inhalt(d: dict, fmt: str, phase: str | None) -> dict:
    kopf = {"format": fmt}
    if phase:
        kopf["phase"] = phase
    kopf |= {"titel": "{name}", "untertitel": "OFFEN: Anlass und Datum", "notiz": None, "quellen": []}
    if fmt == "a3":
        dia = lambda s, p=False: _verlauf(None, "", s, p)["diagramm"]
        kopf = {"format": "a3", "titel": _ergebnissatz(d), "untertitel": "{name}, Leitung: {charter.leitung}, Sponsor: {charter.sponsor}", "quellen": []}
        z = lambda st: [str(h.get("aussage")) for h in d.get("hypothesen") or [] if h.get("status") == st]
        kopf["felder"] = [
            {"spalte": 1, "titel": "1  Problem", "text": "{charter.problem}"}, {"spalte": 1, "titel": "2  Ausgangslage", "diagramm": dia("basis")}, {"spalte": 1, "titel": "3  Ziel", "text": "{charter.ziel}"},
            {"spalte": 1, "titel": "4  Ursachen", "text": [f"Bestätigt: {a}" for a in z("bestaetigt")] + [f"Verworfen: {a}" for a in z("verworfen")] or None},
            {"spalte": 2, "titel": "5  Massnahmen", "text": [str(l.get("aussage")) for l in d.get("loesungen") or []] or None}, {"spalte": 2, "titel": "6  Wirkung", "diagramm": dia({"vorher": "basis", "nachher": "ergebnis"}, True)},
            {"spalte": 2, "titel": "7  Absicherung", "text": ["Prozesseigner: {kontrollplan.prozesseigner}", "{kontrollplan.reaktionsplan}"]}, {"spalte": 2, "titel": "8  Nutzen und nächste Schritte", "text": ["Bestätigt: CHF {nutzen.bestaetigt_chf} pro Jahr durch {nutzen.bestaetigt_durch}", "OFFEN: nächster Schritt"]}]
        return kopf
    vergleich = {"vorher": "basis", "nachher": "ergebnis"}
    if fmt == "gate":
        n = NAECHSTE[phase]
        antrag = f"Wir beantragen, die Phase {phase.capitalize()} abzunehmen und {n.capitalize()} freizugeben." if n else "Wir beantragen, das Projekt abzuschliessen und die Verantwortung zu übergeben."
        teile = {
            "define": [_ausgang(d, phase), _auftrag(d), _betroffene(d), _nutzen(d, phase)],
            "measure": [_ausgang(d, phase), _messsystem(), _verlauf(phase, "OFFEN: Aussage zum Verlauf und zur Stabilität", "basis"), {"art": "karten", "phase": phase, "titel": "OFFEN: Was wir als Nächstes untersuchen", "karten": [{"titel": "Vermutung 1", "text": "OFFEN: Ursache und geplante Prüfung"}, {"titel": "Vermutung 2", "text": "OFFEN: Ursache und geplante Prüfung"}]}],
            "analyze": [_ausgang(d, phase), _ursachen(d), {"art": "diagramm", "phase": phase, "titel": "OFFEN: Stärkster Beleg für die wichtigste Ursache", "diagramm": {"art": "pareto", "datei": None, "kategorie": None, "quelle": None}, "punkte": ["OFFEN: Was zeigt das Bild?"]}, {"art": "karten", "phase": phase, "titel": "OFFEN: Was wir in Improve ausprobieren", "karten": [{"titel": "Lösungsrichtung 1", "text": "OFFEN"}, {"titel": "Lösungsrichtung 2", "text": "OFFEN"}]}],
            "improve": [_loesungen(d), _verlauf(phase, "OFFEN: Wirkung im Pilot als Satz mit Zahl", {"vorher": "basis"}, True), _risiken(d), _nutzen(d, phase)],
            "control": [_wirkung(d, phase), _verlauf(phase, "OFFEN: Hält die Verbesserung ohne Projektteam?", vergleich, True), _sicherung(), _nutzen(d, phase)],
        }[phase]
        return kopf | {"folien": [*teile, _entscheid(antrag)]}
    if fmt == "abschluss":
        return kopf | {"folien": [_wirkung(d, None), _ausgang(d, "define"), _phasen(), _ursachen(d), _loesungen(d), _verlauf("control", "OFFEN: Die Verbesserung hält, als Satz mit Zahl", vergleich, True), _nutzen(d, "control"), _sicherung(), _lehren(),
                                  _entscheid("OFFEN: Was soll die Geschäftsleitung entscheiden oder zur Kenntnis nehmen?", False)]}
    return kopf | {"folien": _je_phase([
        _ausgang(d, "define"), _auftrag(d),
        {"art": "tabelle", "phase": "define", "titel": "OFFEN: Prozess vom Lieferanten bis zum Kunden", "tabelle": {"kopf": ["Lieferant", "Eingang", "Prozess", "Ergebnis", "Kunde"], "zeilen": []}}, _betroffene(d),
        _messsystem(), _verlauf("measure", "OFFEN: Aussage zum Ausgangszustand und zur Stabilität", "basis"),
        {"art": "diagramm", "phase": "analyze", "titel": "OFFEN: Welche Ursachen wir geprüft haben", "diagramm": {"art": "ishikawa", "datei": None, "quelle": None}}, _ursachen(d),
        {"art": "diagramm", "phase": "analyze", "titel": "OFFEN: Stärkster Beleg für die wichtigste Ursache", "diagramm": {"art": "pareto", "datei": None, "kategorie": None, "quelle": None}, "punkte": ["OFFEN: Was zeigt das Bild?"]},
        _loesungen(d), _risiken(d), _wirkung(d, "control"), _verlauf("control", "OFFEN: Wirkung als Satz mit Zahl", vergleich, True), _sicherung(), _nutzen(d, "control"), _lehren()]) + [_entscheid("OFFEN: Abnahme und Übergabe beantragen", False)]}
