---
name: lss-statistik
description: Wählt, rechnet und deutet statistische Auswertungen für Lean-Six-Sigma-Projekte, darunter Regelkarten, Prozessfähigkeit (Cp, Cpk, DPMO), Messsystemanalyse (Gage R&R, Kappa), Hypothesentests, Fallzahl und Regression. Wird verwendet, wenn Messdaten ausgewertet, eine Ursache oder Verbesserung nachgewiesen, eine Stichprobe geplant oder Minitab-Ergebnisse gedeutet werden sollen.
---

# Statistik für Lean Six Sigma

Alle Zahlen kommen aus dem geprüften Paket `lss`. **Keine Kennzahl im Kopf rechnen oder schätzen.** Kann das Paket etwas nicht (siehe unten), das offen sagen und mit `scipy` oder `statsmodels` rechnen, nicht von Hand.

Im Hauptordner des Repos ausführen. Fehlt das Paket: `pip install -e .`

## Ablauf

1. **Frage klären.** Welche Entscheidung hängt am Ergebnis? Welcher Unterschied wäre im Betrieb wichtig?
2. **Daten ansehen:** `python -m lss ansehen DATEI`. Lücken, Text in Zahlenspalten, Einheiten und doppelte Zeilen klären. Werte nie still löschen.
3. **Reihenfolge einhalten:** Messsystem → Stabilität → Verteilung → Fähigkeit → Ursachen → Wirkung. Fehlt ein früherer Schritt, das im Ergebnis nennen.
4. **Verfahren wählen** (Tabelle unten; Zweifelsfälle in [referenz/verfahrenswahl.md](referenz/verfahrenswahl.md)).
5. **Rechnen** und alle Zeilen `ACHTUNG` lesen. Jede davon behandeln oder im Ergebnis erwähnen.
6. **Deuten** nach dem Muster unten. Hilfe: [referenz/deutung.md](referenz/deutung.md).
7. **Ablegen:** Gibt es eine `projekt.yaml`, Wert, Zeitraum, n und Beleg dort eintragen. Vorher zeigen, was eingetragen wird.

## Verfahren

| Frage | Befehl |
|---|---|
| Ist der Prozess stabil? Einzelwerte | `regelkarte D --wert W --zeit T` |
| … Untergruppen gleicher Grösse | `regelkarte D --art xbar --wert W --gruppe G` |
| … Anteil fehlerhafter Einheiten | `regelkarte D --art p --wert ANZAHL --umfang MENGE` |
| … Fehler je Einheit | `regelkarte D --art u --wert ANZAHL --umfang MENGE` |
| Hat sich der Prozess verändert? | `regelkarte D --wert W --zeit T --phase P` **und** `vergleich` |
| Erfüllt der Prozess die Spezifikation? | `faehigkeit D --wert W --usg U --osg O --zeit T` |
| Wie viele Fehler je Million? | `dpmo --fehler F --einheiten E --moeglichkeiten M` |
| Taugt die Messung? Messwerte | `gage D --teil T --pruefer P --wert W --toleranz X` |
| … ein Referenzteil | `typ1 D --wert W --referenz R --toleranz X` |
| … gut/schlecht-Urteile | `attributiv D --teil T --pruefer P --urteil U --referenz R` |
| Unterscheiden sich 2 oder mehr Gruppen? | `vergleich D --wert W --gruppe G` |
| Mittelwert gegen festen Sollwert? | `sollwert D --wert W --soll S` |
| Vorher/nachher an denselben Teilen? | `gepaart D --vorher V --nachher N` |
| Unterscheiden sich zwei Fehleranteile? | `anteile --k1 --n1 --k2 --n2` |
| Hängen zwei Kategorien zusammen? | `zusammenhang D --zeile A --spalte B` |
| Hängt Y von Messgrössen ab? | `regression D --y Y --x A,B` (`--logistisch` bei 0/1) |
| Wie viele Daten braucht es? | `fallzahl --art mittelwerte --unterschied D --s S` |
| Mehrere Hypothesen geprüft? | `holm H1=0.01 H2=0.04` |

Jedem Befehl `python -m lss` voranstellen. Alle Optionen: `python -m lss BEFEHL --help`. Rohwerte: `--json`.

## Feste Regeln

- **Lässt sich ein Befehl nicht ausführen,** das sagen und um Freigabe bitten. Nicht von Hand rechnen oder zeichnen: Dann fehlt die Prüfung, für die das Paket da ist.
- **Befehle einzeln aufrufen,** nicht verketten. Das erleichtert die Freigabe und die Wiederholung.
- **Keine Fähigkeit ohne Stabilität.** Das Programm verweigert Cp und Cpk, wenn Signale vorliegen. `--signale-geklaert "Grund"` nur verwenden, wenn der Mensch die Ursache des Signals untersucht hat und den Grund nennt. Nie selbst einen Grund erfinden, auch nicht unter Zeitdruck.
- **Ohne zeitliche Reihenfolge keine Aussage zur Stabilität.** Nach der Reihenfolge fragen.
- **Spezifikationsgrenzen kommen vom Kunden, Regelgrenzen vom Prozess.** Nie vertauschen, nie Grenzen annehmen.
- **Fallzahl vor der Messung planen**, mit dem kleinsten wichtigen Unterschied.
- **Ausreisser** bleiben drin, bis eine belegte Ursache gefunden ist. Als Gegenprobe mit `--ohne-zeilen` rechnen und beide Ergebnisse zeigen.
- **Alle geprüften Hypothesen nennen**, auch verworfene. Ab zwei Tests derselben Frage `holm` verwenden.
- **Zusammenhang ist keine Ursache.** Als Ursache bestätigt gilt erst ein Versuch oder ein Vorher-Nachher-Nachweis mit Regelkarte.
- **Sigma-Niveau** immer mit dem Zusatz «mit» oder «ohne Verschiebung von 1.5».
- **Künstliche Daten** als Übung kennzeichnen. Fehlen echte Daten, nicht ergänzen.

## Muster für das Ergebnis

```
Antwort: [ein Satz zur Entscheidung, mit Zahl und Einheit]
Beleg: [Wert, 95-%-Bereich, n, Zeitraum, Verfahren]
Sicherheit: [was das Ergebnis einschränkt, aus ACHTUNG und Datenlage]
Nächster Schritt: [eine konkrete Handlung]
```

Zuerst den Effekt nennen, dann den p-Wert. «Nicht nachgewiesen» heisst nicht «kein Unterschied»: Der Bereich zeigt, was noch möglich ist.

## Was das Paket nicht kann

Versuchsplanung (DoE), Lebensdauerdaten, verschachtelte (nested) MSA, EWMA- und CUSUM-Karten, Wahrscheinlichkeitsverteilungen ausser der Normalverteilung für Fähigkeitsindizes. Das offen sagen.
