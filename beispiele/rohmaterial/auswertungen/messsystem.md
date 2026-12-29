# Messsystem

Ein Messsystem ist nicht nur das Messgerät. Dazu gehören auch der Mensch, die Methode, das Teil und die Umgebung. Jede KPI hat ihr eigenes Messsystem, und beide wurden geprüft, bevor die Ergebnisse galten.

| | KPI 1 Lagerbestand | KPI 2 Sollgewichte |
|---|---|---|
| Gemessen wird | Granulat im Lager in kg | Gewicht eines Teils in g |
| Womit | volle Säcke zählen, angebrochene auf die Palettenwaage | Präzisionswaage, zeigt 0.01 g an |
| Wer | 2 Personen der Materialplanung | 3 Personen aus den Schichten |
| Prüfung | 10 Lagerplätze, zwei Personen zählen unabhängig (28. April 2026) | 10 Teile, 3 Personen, je 3 Wägungen |
| Ergebnis | grösster Unterschied 0.5 % je Lagerplatz, total 3'720 gegen 3'718 kg | Gage R&R 23.2 %, nach der Nachschulung 8.7 % |

## Weshalb war die Gage R&R zuerst schlecht?

Studie vom 23. April 2026. Die Projektleitung hat beim Wägen zugeschaut.

| Beobachtet | Folge | In den Daten |
|---|---|---|
| Jede Person stellt die Waage anders auf null: P1 einmal pro Schicht, P2 vor jedem Teil, P3 vor jeder Reihe | Staub und Abrieb auf der Schale wiegen mit | P1 wägt im Mittel 0.22 g schwerer als P2 |
| Abgelesen wird, bevor die Anzeige ruhig ist, der Windschutz steht offen | Luftzug bewegt die Anzeige | dieselbe Person liest beim selben Teil bis 0.41 g Unterschied ab |
| Es gibt keine Arbeitsanweisung | drei Personen, drei Methoden | beide Anteile sind hoch |

**Die Waage war es nicht:** Ein Prüfgewicht von 40.00 g zeigte sie bei 10 Wägungen mit geschlossenem Windschutz höchstens 0.02 g daneben an (`pruefgewicht.csv`).

**Weshalb das zählt:** Das leichteste Teil wiegt 4.19 g. 5 % davon sind 0.21 g. Allein der Unterschied zwischen zwei Personen hätte aus einem richtigen Sollgewicht ein falsches gemacht.

## Weshalb ist sie jetzt gut?

Am 27. April 2026 wurden alle drei Personen nach einer gemeinsamen Arbeitsanweisung geschult: vor jedem Teil auf null stellen, Windschutz schliessen, ruhige Anzeige abwarten. Am 30. April 2026 wurde die Studie mit denselben 10 Teilen wiederholt.

`python -m lss gage messsystem_vorher.csv --teil Teil --pruefer Person --wert Gewicht_g`

| | vorher | nachher | behoben durch |
|---|---|---|---|
| Unterschied zwischen Personen | 16.7 % | 3.7 % | alle stellen vor jedem Teil auf null |
| Wiederholbarkeit | 16.2 % | 7.9 % | Windschutz zu, ruhige Anzeige abwarten |
| **Gage R&R** | **23.2 %** | **8.7 %** | unter 10 % gilt als gut |
| Unterscheidbare Klassen (ndc) | 5 | 16 | mindestens 5 |
| P1 gegen P2 im Mittel | 0.22 g | 0.05 g | |
| Grösster Unterschied, selbe Person, selbes Teil | 0.41 g | 0.18 g | |

Die beiden Anteile werden quadratisch zusammengezählt, darum ergeben 16.7 und 16.2 % zusammen 23.2 %.

Die 150 Artikel wurden erst im Mai gewogen, also mit dem verbesserten Messsystem.
