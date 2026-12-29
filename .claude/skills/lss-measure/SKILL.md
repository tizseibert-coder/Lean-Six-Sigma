---
name: lss-measure
description: Erarbeitet die Measure-Phase eines Lean-Six-Sigma-Projekts mit Prozessaufnahme, eindeutiger Messdefinition, Datenerfassungsplan, Prüfung des Messsystems und belastbarem Ausgangswert. Wird verwendet, wenn Daten für ein Projekt geplant oder erhoben, vorhandene Systemdaten beurteilt oder die Ausgangslage bestimmt werden sollen.
---

# Measure: Wie gross ist das Problem wirklich?

Ergebnis: `messsystem` und `kennzahl.basis` in `projekt.yaml`, Datenplan und Auswertung im Projektordner.

## Ablauf

1. **Vor Ort ansehen.** Prozess so aufnehmen, wie er läuft, nicht wie er beschrieben ist.
2. **Messdefinition** schreiben: Was genau, Start, Ende, Einheit, Messmittel, Sonderfälle. Prüfstein: Zwei Personen kommen unabhängig zum gleichen Wert.
3. **Datenplan** nach `vorlagen/datenplan.csv`. Mögliche Einflüsse gleich miterfassen (Schicht, Produkt, Maschine, Person als Kürzel, Zeitpunkt); nachträglich sind sie verloren.
4. **Messsystem prüfen, bevor alle Daten erhoben werden** (Tabelle).
5. **Umfang planen:** `python -m lss fallzahl`. Zeitraum so wählen, dass alle Schichten und typischen Produkte vorkommen.
6. **Ausgangswert** mit Skill `lss-statistik`: Regelkarte, dann Verteilung, dann Fähigkeit oder Fehleranteil.
7. Prüfen: `python -m lss projekt pruefen ORDNER --phase measure`.

## Welches Messsystem, welche Prüfung

| Daten | Prüfung |
|---|---|
| Messmittel, ein Merkmal | zuerst `typ1`, dann `gage` |
| Gestoppte Zeiten | mehrere Personen werten dieselben Videos aus: `gage` mit Video als Teil |
| Urteil gut/schlecht | `attributiv` mit Grenzfällen und Referenz |
| Zeitstempel oder Buchungen im System | Stichprobe gegen die Wirklichkeit prüfen: Wie viele stimmen? Wann wird gebucht, sofort oder am Schichtende? |
| Ausgezählte Fehler | zwei Personen zählen dieselbe Stichprobe unabhängig |

**Ergebnis erklären, nicht nur nennen.** Beim Messen zuschauen und je Anteil Beobachtung und Zahl festhalten: Unterschied zwischen Personen (Methode, Nullstellen, Ablesung) und Wiederholbarkeit (Gerät, Umgebung, Lage des Teils). Gerät mit Prüfgewicht oder Prüfstück ausschliessen. Danach dieselben Teile nochmals messen und zeigen, welcher Anteil durch welche Massnahme sank. Beispiel: `beispiele/rohmaterial/auswertungen/messsystem.md`.

**Messsystem ungenügend:** zuerst verbessern (Definition, Schulung, Vorrichtung, Messmittel), dann neu prüfen. Bereits erhobene Daten nicht als Ausgangswert verwenden, ohne diese Einschränkung zu nennen.

## Ausgangswert

- Immer mit **Zeitraum, n, Streuung und Stabilität**, nie nur ein Mittelwert.
- Ist der Prozess nicht stabil, das festhalten. Besondere Ursachen klären; sie sind oft schon der halbe Weg zur Lösung.
- Der Ausgangswert wird nach dem Gate nicht mehr geändert. Muss er doch, als Entscheid mit Grund eintragen.

## Typische Fehler

- Vorhandene Daten verwenden, weil sie da sind, obwohl sie die Frage nicht beantworten.
- Mittelwert über verschiedene Produkte bilden, die nichts gemeinsam haben.
- Das Team weiss von der Messung und arbeitet anders. Zweck erklären, länger messen.
- Personen statt Prozess bewerten. Kürzel verwenden, Regeln des Betriebs zu Personendaten klären.
