"""Projektstand in projekt.yaml: anlegen, lesen und je Phase prüfen."""
from __future__ import annotations

from datetime import date
from pathlib import Path

import yaml

from .daten import DatenFehler

PHASEN = ("define", "measure", "analyze", "improve", "control")
VORLAGE = Path(__file__).resolve().parent.parent / "vorlagen" / "projekt.yaml"


def lade(pfad: str | Path) -> dict:
    pfad = Path(pfad)
    if pfad.is_dir():
        pfad = pfad / "projekt.yaml"
    if not pfad.exists():
        raise DatenFehler(f"Kein Projektstand gefunden: {pfad}")
    d = yaml.safe_load(pfad.read_text(encoding="utf-8"))
    if not isinstance(d, dict):
        raise DatenFehler(f"{pfad} ist kein gültiger Projektstand.")
    return d


def neu(ordner: str | Path, name: str) -> Path:
    ziel = Path(ordner) / "projekt.yaml"
    if ziel.exists():
        raise DatenFehler(f"{ziel} besteht bereits und wird nicht überschrieben.")
    ziel.parent.mkdir(parents=True, exist_ok=True)
    text = VORLAGE.read_text(encoding="utf-8").replace("name: null  # Projektname", f"name: {yaml.safe_dump(name, allow_unicode=True, default_style=chr(34)).strip()}")
    ziel.write_text(text, encoding="utf-8")
    for p in ("daten", "auswertungen", "praesentationen"):
        (ziel.parent / p).mkdir(exist_ok=True)
    return ziel


def _hol(d, pfad):
    for t in pfad.split("."):
        d = d.get(t) if isinstance(d, dict) else None
    return d


def _leer(x):
    return x is None or x == "" or x == [] or x == {}


PFLICHT = {
    "define": {
        "charter.problem": "Problem beschreiben: was, wo, seit wann, wie viel", "charter.ziel": "Ziel messbar mit Termin", "charter.im_umfang": "Umfang abgrenzen",
        "charter.nicht_im_umfang": "Festhalten, was nicht dazugehört", "charter.sponsor": "Sponsor namentlich nennen", "charter.leitung": "Projektleitung nennen",
        "charter.ende": "Endtermin festlegen", "kennzahl.name": "Zielgrösse benennen", "kennzahl.richtung": "Richtung: kleiner, groesser oder zielwert",
        "stakeholder": "Betroffene und ihre Haltung erfassen", "nutzen.berechnung": "Rechenweg für den Nutzen festlegen", "nutzen.art": "Art des Nutzens: zahlungswirksam, kapazitaet oder vermieden",
    },
    "measure": {
        "kennzahl.operationale_definition": "Eindeutig festlegen, wie gemessen wird", "kennzahl.basis.wert": "Ausgangswert bestimmen", "kennzahl.basis.zeitraum": "Zeitraum des Ausgangswerts nennen",
        "kennzahl.basis.n": "Anzahl Messwerte nennen", "messsystem.ergebnis": "Messsystem prüfen", "messsystem.beleg": "Beleg zur Messsystemanalyse ablegen", "kennzahl.basis.stabil": "Stabilität mit Regelkarte prüfen",
    },
    "analyze": {"hypothesen": "Mögliche Ursachen erfassen und prüfen"},
    "improve": {"loesungen": "Lösungen erfassen", "risiken": "Risiken der Lösung bewerten (FMEA)", "pilot.beleg": "Pilot durchführen und belegen"},
    "control": {
        "kennzahl.ergebnis.wert": "Ergebnis nach der Übergabe messen", "kennzahl.ergebnis.zeitraum": "Zeitraum des Ergebnisses nennen", "kontrollplan.beleg": "Kontrollplan ablegen",
        "kontrollplan.prozesseigner": "Prozesseigner nennen", "nutzen.bestaetigt_chf": "Nutzen beziffern", "nutzen.bestaetigt_durch": "Nutzen von Finanzen oder Sponsor bestätigen lassen",
    },
}


def pruefe(d: dict, phase: str) -> dict:
    """Offene Punkte bis und mit phase. Formale Prüfung; sie ersetzt kein fachliches Gate-Review."""
    phase = phase.lower()
    if phase not in PHASEN:
        raise DatenFehler(f"Unbekannte Phase '{phase}'. Möglich: {', '.join(PHASEN)}")
    bis = PHASEN[: PHASEN.index(phase) + 1]
    offen: list[str] = []
    for p in bis:
        offen += [f"{p}: {text} ({feld})" for feld, text in PFLICHT[p].items() if _leer(_hol(d, feld))]
    hyp = {str(h.get("id")): h for h in d.get("hypothesen") or []}
    if "analyze" in bis and hyp:
        for i, h in hyp.items():
            if h.get("status") not in {"offen", "bestaetigt", "verworfen"}:
                offen.append(f"analyze: Hypothese {i} braucht den Status offen, bestaetigt oder verworfen")
            elif h["status"] != "offen" and _leer(h.get("beleg")):
                offen.append(f"analyze: Hypothese {i} ist {h['status']}, aber ohne Beleg")
        if not any(h.get("status") == "bestaetigt" for h in hyp.values()):
            offen.append("analyze: Noch keine Ursache mit Daten bestätigt")
    if "improve" in bis:
        for l in d.get("loesungen") or []:
            u = hyp.get(str(l.get("ursache")))
            if u is None:
                offen.append(f"improve: Lösung {l.get('id')} verweist auf keine erfasste Ursache")
            elif u.get("status") != "bestaetigt":
                offen.append(f"improve: Lösung {l.get('id')} beruht auf der nicht bestätigten Ursache {l.get('ursache')}")
    for p in bis[:-1]:
        if (_hol(d, f"gates.{p}.entscheid") or "") != "bestanden":
            offen.append(f"{p}: Gate ist nicht bestanden")
    hinweise = []
    if _hol(d, "messsystem.ergebnis") == "ungenuegend" and len(bis) > 1:
        offen.append("measure: Messsystem ist ungenügend. Zuerst verbessern")
    if _hol(d, "kennzahl.basis.stabil") is False:
        hinweise.append("Ausgangsprozess ist nicht stabil: Fähigkeitskennzahlen sind nicht zulässig, besondere Ursachen zuerst klären.")
    if d.get("uebung"):
        hinweise.append("Übungsprojekt mit künstlichen Daten: nicht als Zertifizierungsnachweis verwenden.")
    ende = _hol(d, "charter.ende")
    if isinstance(ende, date) and ende < date.today() and _hol(d, "gates.control.entscheid") != "bestanden":
        hinweise.append(f"Endtermin {ende:%d.%m.%Y} ist überschritten.")
    return {"phase": phase, "bereit": not offen, "offen": offen, "hinweise": hinweise}


SKILL = {p: f"lss-{p}" for p in PHASEN}


def status(d: dict) -> dict:
    """Kurzer Stand für den Einstieg: Phase, Gates, offene Punkte, nächster Skill."""
    ph = aktuelle_phase(d)
    r = pruefe(d, ph or "control")
    eigene = [x for x in r["offen"] if x.startswith((ph or "control") + ":")]
    if ph is None:
        weiter = "Projekt ist abgeschlossen: Lehren festhalten und Nachweis fürs Portfolio ablegen."
    elif r["bereit"]:
        weiter = f"Gate {ph} prüfen lassen (Skill lss-gate-review)."
    else:
        frueher = [x for x in r["offen"] if x not in eigene]
        weiter = f"Zuerst Lücken früherer Phasen schliessen: {frueher[0]}" if frueher else f"Mit Skill {SKILL[ph]} weiterarbeiten: {eigene[0]}"
    hyp = d.get("hypothesen") or []
    return {"projekt": d.get("name"), "phase": ph or "abgeschlossen", "gates": {p: _hol(d, f"gates.{p}.entscheid") or "offen" for p in PHASEN},
            "kennzahl": {"name": _hol(d, "kennzahl.name"), "basis": _hol(d, "kennzahl.basis.wert"), "zielwert": _hol(d, "kennzahl.zielwert"), "ergebnis": _hol(d, "kennzahl.ergebnis.wert"), "einheit": _hol(d, "kennzahl.einheit")},
            "ursachen": {s: sum(h.get("status") == s for h in hyp) for s in ("bestaetigt", "verworfen", "offen")}, "ende": _hol(d, "charter.ende"),
            "offene_punkte": r["offen"], "aussage": weiter, "warnungen": r["hinweise"]}


def aktuelle_phase(d: dict) -> str | None:
    """Erste Phase ohne bestandenes Gate; None nach Abschluss."""
    return next((p for p in PHASEN if _hol(d, f"gates.{p}.entscheid") != "bestanden"), None)
