# KPI 1 Lagerbestand (erfundene Übungsdaten)

`python -m lss regelkarte bestand.csv --wert Abweichung_pct --phase Phase`: keine Signale, vorher und nachher stabil.

| | vorher | nachher |
|---|---|---|
| Zählungen | 30 | 24 |
| Mittlere Abweichung | 7.5 % | 0.8 % |
| Zählungen über 5 % | 29 | 0 |
| Eingriffsgrenzen | 3.2 bis 11.9 % | −2.8 bis 4.3 % |
| Differenz total | 9'399 kg | 803 kg |
| Gebuchter Verbrauch | 124'389 kg | 101'354 kg |

Unterschied der Mittel: 6.8 Prozentpunkte weniger (95-%-Bereich 6.1 bis 7.4).

## Nebenkennzahlen

- **Materialwert der Korrekturen vorher:** 9'399 kg x CHF 3.20 = CHF 30'077. Das ist kein Verlust und keine Einsparung: Das Material wurde verbraucht, nur falsch gebucht.
- **Korrekturen:** Korrigiert wird ab 2 % Abweichung. Vorher war das bei 30 von 30 Zählungen nötig, nachher bei 3 von 24. Auf 104 Zählungen im Jahr sind das 104 gegen 13.

## Nutzen

`python -m lss nutzen --unterschied 91 --von 70 --bis 101 --menge 2 --satz 70 --art kapazitaet`: 91 Korrekturen weniger x 2 Stunden x CHF 70 = CHF 12'740 pro Jahr (Bereich 9'800 bis 14'140, weil 3 von 24 eine kleine Fallzahl ist). Es ist freie Arbeitszeit, kein ausgezahltes Geld.
