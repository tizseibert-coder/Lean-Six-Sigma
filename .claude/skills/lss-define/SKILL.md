---
name: lss-define
description: Erarbeitet die Define-Phase eines Lean-Six-Sigma-Projekts mit Projektauftrag (Charter), Problem und Ziel, SIPOC, Kundenanforderungen (VOC, CTQ), Beteiligten und Rechenweg für den Nutzen. Wird verwendet, wenn ein Projekt gestartet, eine Problembeschreibung verbessert, der Umfang abgegrenzt oder ein Sponsor gewonnen werden soll.
---

# Define: Was wollen wir lösen, und warum lohnt es sich?

Ergebnis: ausgefüllte Abschnitte `charter`, `kennzahl`, `stakeholder` und `nutzen.berechnung` in `projekt.yaml`.

## Zwei Versionen des Charters

**v1.0 kommt vor der Befragung** und enthält nur Schmerz, Auftrag, Sponsor, erste Kennzahl und groben Umfang. **v2.0 kommt danach** mit beziffertem Problem, allen KPI, Zielwerten, angepasstem Umfang und Team; der Sponsor gibt sie frei. In `projekt.yaml` steht immer die gültige Version, die Änderung unter `entscheide`.

## Ablauf

1. **Fragen statt ausfüllen.** Höchstens drei Fragen aufs Mal, mit der wichtigsten beginnen.
2. **Problem** schreiben, dann **Ziel**, dann **Umfang**.
3. **SIPOC** mit fünf bis sieben Prozessschritten: Lieferant, Eingang, Prozess, Ergebnis, Kunde. Als Mermaid oder Tabelle.
4. **Kundenanforderung** in eine messbare Zielgrösse übersetzen. Bei jedem Zitat nachfragen: Was ist damit gemeint?
5. **Beteiligte** mit Haltung und Massnahme erfassen.
6. **Nutzen:** Rechenweg jetzt festlegen, Betrag erst mit Ausgangswert.
7. Prüfen: `python -m lss projekt pruefen ORDNER --phase define`, danach Skill `lss-gate-review`.

## Problem

Muster: *Seit [Zeitraum] beträgt [Kennzahl] in [Ort/Prozess] [Wert], erwartet ist [Wert]. Das führt zu [Folge für Kunde oder Betrieb].*

- Enthält **keine Ursache, keine Lösung und keine Schuldigen.** «Weil das Personal schlecht geschult ist» gehört als Hypothese nach Analyze.
- Fehlt der Ausgangswert, «noch zu messen» schreiben, nicht schätzen.

## Ziel

Muster: *[Kennzahl] von [Basis] auf [Ziel] bis [Datum], ohne [Gegenkennzahl] zu verschlechtern.*

- Der Zielwert braucht eine Begründung: Kundenforderung, bester bisheriger Zustand oder Vergleichslinie. Eine runde Zahl ohne Herleitung ist ein Wunsch.
- **Gegenkennzahl** immer nennen, zum Beispiel Ausschuss bei kürzerer Rüstzeit.

## Vom Kundenwunsch zur Zielgrösse

| Stimme | Bedürfnis | messbare Grösse |
|---|---|---|
| «Ich weiss nie, wann die Ware kommt» | Verlässlichkeit | Anteil Lieferungen am zugesagten Tag |
| «Das Teil klemmt» | Passung | Durchmesser in mm, Grenzen aus Zeichnung |

Aussagen von Kunden nur verwenden, wenn sie tatsächlich vorliegen, mit Quelle und Datum.

## Beteiligte

Widerstand und fehlende Unterstützung der Leitung gehören zu den häufigsten Gründen, warum Projekte scheitern. Für jede wichtige Person: Haltung heute, nötige Haltung, eine konkrete Massnahme, wer sie übernimmt. Wer den Prozess später führt, gehört von Anfang an dazu.

## Nutzen

Art festlegen: **zahlungswirksam**, **kapazitaet** (freie Zeit, zählt erst bei Nutzung oder Abbau) oder **vermieden**. Rechenweg und Kostensatz mit Finanzen oder Sponsor vereinbaren. Rechnen: `python -m lss nutzen --help`.

## Gate-Fragen

- Bestätigt der Sponsor Problem, Ziel, Umfang und Zeitbedarf des Teams?
- Ist das Projekt in drei bis sechs Monaten machbar?
- Ist klar, was **nicht** dazugehört?
