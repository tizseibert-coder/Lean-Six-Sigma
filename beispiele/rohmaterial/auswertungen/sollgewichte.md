# KPI 2 Sollgewichte (erfundene Übungsdaten)

`sollgewichte.csv`: 150 Artikel, je Artikel ein Mittel aus fünf Schüssen. Sie machen 92 % des Verbrauchs aus. Toleranz ±5 % um das Sollgewicht.

`python -m lss faehigkeit DATEI --wert Abweichung_pct --usg -5 --osg 5`, je Phase getrennt

| | vorher (Mai 2026) | nachher (September 2026) |
|---|---|---|
| Artikel ausserhalb ±5 % | 61 von 150 (40.7 %) | 0 von 150 |
| Mittlere Abweichung | 4.9 % | 0.0 % |
| Standardabweichung | 5.5 % | 1.0 % |
| Cpk | 0.01 | 1.66 (95-%-Bereich 1.42 bis 1.91) |

**Zum Cpk vorher:** Die Werte sind nicht normalverteilt, weil zwei Gruppen gemischt sind. Der Cpk ist deshalb nur eine Grössenordnung, massgebend ist der Anteil ausserhalb. Dass es zwei Gruppen sind, war der wichtigste Hinweis auf die Ursache.

**Zum Ergebnis:** Null Fehler in 150 Artikeln heisst nicht null für immer. Mit 95 % Sicherheit liegt der wahre Anteil unter 2.5 %. Gemessen wurde mit neuen Schüssen, nicht mit den Werten der Korrektur.
