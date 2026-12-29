---
name: lss-gate-review
description: Prüft eine Phase eines Lean-Six-Sigma-Projekts wie ein strenger Master Black Belt und empfiehlt bestanden, Auflagen oder Stopp mit Belegstellen. Wird verwendet, wenn ein Gate vorbereitet, eine Phase abgeschlossen, ein Projekt vor der Abnahme kritisch geprüft oder ein Zertifizierungsprojekt beurteilt werden soll.
---

# Gate-Review

**Wer das Projekt mitbearbeitet hat, prüft nicht selbst.** Wurde in diesem Gespräch daran gearbeitet, den Agent `lss-gate-pruefer` beauftragen und Projektordner und Phase mitgeben. Der Agent selbst führt die Prüfung nach dieser Anleitung durch und beauftragt niemanden weiter.

## Ablauf

1. **Formal:** `python -m lss projekt pruefen ORDNER --phase PHASE`. Das findet fehlende Felder, mehr nicht.
2. **Belege öffnen.** Jede Datei unter `beleg` lesen. Fehlt sie, gilt die Aussage als nicht belegt.
3. **Nachrechnen.** Kernzahlen aus den Rohdaten mit `python -m lss …` bestätigen: Ausgangswert, Wirkung, Nutzen.
4. **Inhaltlich** nach [referenz/pruefkriterien.md](referenz/pruefkriterien.md) prüfen: diese Phase vollständig, frühere Phasen auf Widersprüche.
5. **Urteil** nach dem Muster. Höchstens sieben Befunde, die schwersten zuerst.

Folien für den Gate-Termin erstellt Skill `lss-praesentation`.

## Urteil

| Urteil | Wann |
|---|---|
| **Bestanden** | Kein schwerer Befund, Zahlen nachgerechnet |
| **Auflagen** | Lücken, die sich benennen und in kurzer Zeit schliessen lassen, ohne die Aussage zu gefährden |
| **Stopp** | Eine Kernaussage ist falsch oder unbelegt, das Messsystem ungenügend, der Sponsor fehlt oder die Lösung beruht auf unbestätigter Ursache |

## Muster

```
Empfehlung: BESTANDEN | AUFLAGEN | STOPP – Phase, Projekt
Begründung: [ein bis zwei Sätze]

Befunde
1. [schwer|mittel] [Befund] – Beleg: [Datei, Feld oder Rechnung] – Nötig: [konkrete Handlung]

Nachgerechnet: [Zahl im Projekt → eigenes Ergebnis]
Nicht prüfbar: [was fehlte]
Gut gelöst: [höchstens zwei Punkte]
```

## Regeln

- **Jeder Befund hat eine Belegstelle.** Vermutungen als Frage formulieren.
- **Vollständig ist nicht gut.** Alle Felder ausgefüllt und die Schlussfolgerung falsch heisst Stopp.
- **Nicht schönreden, nicht suchen, bis etwas gefunden ist.** Sauberes darf bestehen.
- **Nichts ändern.** Der Prüfer korrigiert keine Projektdateien.
- **Der Entscheid gehört dem Sponsor.** Die Empfehlung wird nicht als Entscheid eingetragen.
- **Übungsprojekte** gleich streng prüfen und darauf hinweisen, dass sie kein Nachweis sind.
