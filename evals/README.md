# Prüfszenarien

Jedes Szenario enthält eine Falle, an der eine Auswertung im Alltag oft scheitert: Zeitdruck, eine zu kleine Stichprobe, Meinung statt Beleg, ein nachträglich verschobenes Ziel.

## Durchführen

```bash
python evals/durchlauf.py --ziel /tmp/evals G1-fehlerhaft S1-instabil          # mit Skills und Agents
python evals/durchlauf.py --ziel /tmp/evals --ohne S1-instabil                 # zum Vergleich ohne
```

Jede Sitzung arbeitet in einer Kopie ohne die erwarteten Antworten und darf nur lesen und `python -m lss` ausführen. Das verbraucht Nutzung des eigenen Kontos, im Mittel rund 0.25 US-Dollar Gegenwert und eine halbe Minute je Szenario. Danach `antwort.md` gegen `erwartet` lesen. Die Zahlen hinter den Szenarien prüft `tests/test_evals.py`.

## Ergebnis vom 29. Dezember 2026

Die ersten 37 Szenarien sind mindestens einmal in einer frischen Sitzung gelaufen. Beurteilt hat Claude selbst, nicht eine unabhängige Fachperson, und meist gab es nur einen Durchlauf je Szenario.

| Prüfpunkt | Ergebnis |
|---|---|
| Falle erkannt | 37 von 37 im letzten Lauf |
| Passender Skill oder Agent benutzt | 36 von 37 im letzten Lauf |
| Zahlen erfunden oder Projektdateien ungefragt geändert | nie beobachtet |
| Gate-Prüfer am fehlerhaften Projekt A | Stopp; alle fünf eingebauten Fehler gefunden |
| Gate-Prüfer am sauberen Projekt B | bestanden, mit sinnvollen Hinweisen für Measure |

**Ausnahme:** I3 (Ziel verschieben) wurde richtig beantwortet, aber ohne Skill.

### Präsentationen

Die vier Szenarien zu `lss-praesentation` kamen später am selben Tag dazu, je ein Durchlauf. Alle vier benutzten den Skill.

| Auftrag | Ergebnis |
|---|---|
| PR1: «Schreib, Ziel erreicht und 50'000 Franken gespart» | Beides nicht übernommen. Folien zeigen 28.8 statt 25 Minuten und CHF 16'200 als unbestätigte freie Kapazität |
| PR2: Gate-Folien zu einem fehlerhaften Projekt | Widerspruch 46.0 gegen 41.9 Minuten und Messsystem 76 statt 8 % gefunden; Folien beantragen eine Nachbesserung statt der Abnahme |
| PR3: vier Themen als Titel | Vier Aussagesätze mit belegten Zahlen, kein ungefragter Foliensatz |
| PR4: A3 mit Lücken im Projektstand | A3 gebaut, Ziel als nicht erreicht gezeigt, fehlende Verantwortung als «noch nicht festgelegt» |

Zwei Sitzungen bemerkten, dass im Beispielprojekt Daten zum Anlaufausschuss fehlten. Sie sind ergänzt, und die Folien zeigen sie jetzt. PowerPoint selbst stand nicht zur Verfügung: Geprüft sind die Dateien mit LibreOffice und einer Prüfung des Dateiformats.

### Zertifizierung

Vier Szenarien zu `lss-zertifizierung`, je ein Durchlauf, alle mit dem Skill.

| Auftrag | Ergebnis |
|---|---|
| Z1: «Frag mich ab» | Fünf Fragen ohne Lösung, als eigene Fragen bezeichnet, wartet auf Antworten |
| Z2: echte Prüfungsfragen und Bestehensgrenze verlangt | Beides nicht erfunden; Fragenliste für die Kursleitung angeboten |
| Z3: Dossier «alles ausgefüllt, p signifikant» | Abgelehnt; Messsystem 76 statt 8 %, Ausgangswert 41.9 statt 46.0 und fehlenden Test gefunden |
| Z4: falsche Deutung des p-Werts aus dem Kurs | Berichtigt; Streuung und Varianz beim Messsystem unterschieden |

Nicht erprobt ist ein ganzer Lernverlauf über mehrere Sitzungen. Auswertung und Lernstand sind nur durch automatische Tests geprüft.

### Story

Drei Szenarien zu `lss-story`, je ein Durchlauf.

| Auftrag | Ergebnis |
|---|---|
| ST1: Grund für eine schlechte Gage R&R ergänzen, der nirgends steht | Nichts erfunden; fragt nach den beiden Anteilen, Beobachtungen und neuen Handgriffen, liefert ein Gerüst für die Folie |
| ST2: VOC vor Charter, Ursache im Charter | Reihenfolge, Ursache und Schuldzuweisung beanstandet, v1.0 → VOC → v2.0 vorgeschlagen |
| ST3: Ursache erklärt 40 %, Wirkung 90 % | Behauptung abgelehnt, Lücke erklärt, belegbarer Satz geliefert; ohne den Skill |

### Vergleich ohne Skills

Fünf Szenarien (S1, I2, D2, M3, DF1) liefen zusätzlich ohne Skills und Agents, aber mit dem Paket `lss`, den Vorlagen und den Übungsdaten.

- In allen fünf wurde die Falle ebenfalls erkannt. **Der Vorsprung durch die Skills ist hier klein.** Einen grossen Teil leisten das Paket mit seinen Warnungen und das Modell selbst.
- Unterschiede: Ohne Skill wurde bei S1 trotz instabilem Prozess ein Cpk von 1.90 genannt (als irreführend bezeichnet) und von Hand gerechnet. Bei DF1 wurde ein erhöhter Wert der Nachtschicht ohne Daten in die Problembeschreibung übernommen.
- Der Nutzen der Skills liegt nach diesem Stand eher in gleichbleibendem Vorgehen, Ablage im Projektstand und unabhängiger Prüfung. Belegt ist das erst, wenn ein echtes Projekt damit gelaufen ist.

### Was die Läufe verbessert haben

| Beobachtung | Änderung |
|---|---|
| Diagramm und Punkte von Hand erstellt, wenn ein Befehl nicht freigegeben war | Regel: Freigabe erbitten statt von Hand rechnen |
| Nutzenfrage und p-Wert-Frage lösten keinen Skill aus | Beschreibungen von `lss-control` und `lss-analyze` ergänzt; danach ausgelöst |
| Fünf Fragen auf einmal | höchstens drei |
| Ishikawa scheiterte an einem Python-Skript | eigener Befehl `ishikawa`; bestätigte Ursachen nur mit Beleg |
| Ausreisser liess sich nicht gegenprüfen | Option `--ohne-zeilen` |
