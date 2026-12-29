---
name: lss-control
description: Erarbeitet die Control-Phase eines Lean-Six-Sigma-Projekts mit Kontrollplan, Regelkarte im Betrieb, Reaktionsplan, Übergabe an den Prozesseigner, bestätigtem Nutzen und Abschluss. Wird verwendet, wenn eine Verbesserung dauerhaft gesichert, ein Projekt übergeben, der Nutzen oder die Einsparung in Franken berechnet oder bestätigt oder der Abschlussbericht vorbereitet werden soll.
---

# Control: Bleibt die Verbesserung ohne das Projektteam?

Ergebnis: `kontrollplan`, `kennzahl.ergebnis` und `nutzen` in `projekt.yaml`.

## Ablauf

1. **Standard** anpassen: Arbeitsanweisung, Schulung, Systeme. Alte Fassung ausser Kraft setzen.
2. **Kontrollplan** nach `vorlagen/kontrollplan.csv`. So wenige Merkmale wie möglich, bevorzugt die Ursache statt nur das Ergebnis überwachen.
3. **Reaktionsplan:** Wer tut was innert welcher Zeit, wenn ein Signal kommt? Eine Regelkarte ohne Reaktion ist Dekoration.
4. **Übergabe:** Prozesseigner mit Namen, Zeitbedarf und Zustimmung.
5. **Ergebnis messen, nachdem das Projektteam sich zurückgezogen hat,** mit gleicher Messdefinition wie der Ausgangswert.
6. **Nutzen** nach dem Rechenweg aus Define: `python -m lss nutzen …` mit `--von` und `--bis` aus dem 95-%-Bereich. Bestätigung durch Finanzen oder Sponsor einholen.
7. **Lehren** festhalten: Was würden wir anders machen, wo ist die Lösung übertragbar?
8. **Abschlusspräsentation oder A3** mit Skill `lss-praesentation`.
9. Prüfen: `python -m lss projekt pruefen ORDNER --phase control`.

## Regelkarte im Betrieb

- Grenzen aus dem stabilen neuen Zustand berechnen und **einfrieren**. Neu rechnen nur nach einer bewussten Prozessänderung.
- Regeln 1 und 2 genügen meist. Mehr Regeln bringen mehr Fehlalarme.
- Regelgrenzen und Spezifikationsgrenzen nie auf derselben Karte vermischen.

| Signal | Sofort | Danach |
|---|---|---|
| Punkt ausserhalb | Teile sichern, Messung wiederholen | Ursache suchen, Eintrag auf der Karte |
| 9 Punkte auf einer Seite | keine Sperre, nachsehen | Was hat sich seit Beginn der Reihe geändert? |

## Nutzen

- Zahlungswirksam, Kapazität und vermiedene Kosten **getrennt** ausweisen, nie zusammenzählen.
- Projektkosten und laufende Kosten abziehen.
- Hochrechnung auf ein Jahr als solche bezeichnen und die Menge belegen.
- `bestaetigt_chf` und `bestaetigt_durch` nur eintragen, wenn die Bestätigung vorliegt.

## Abschluss

Abschlussreif ist ein Projekt, wenn die Zielgrösse über den vereinbarten Zeitraum hält, der Prozesseigner übernommen hat und der Nutzen bestätigt ist. Ziel nicht erreicht? Auch das lässt sich sauber abschliessen, mit Erklärung und Empfehlung.
