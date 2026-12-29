# KPI 1 Lagerbestand

`python -m lss regelkarte bestand.csv --wert Abweichung_pct --phase Phase`: keine Signale, vorher und nachher stabil.

| | vorher | nachher |
|---|---|---|
| Zählungen | 30 | 24 |
| Mittlere Abweichung | 6.7 % | 1.2 % |
| Zählungen über 5 % | 29 | 0 |
| Eingriffsgrenzen | 3.4 bis 9.9 % | −1.4 bis 3.7 % |
| Grösste Abweichung | 9.8 % | 2.7 % |
| Differenz total | 8'236 kg | 1'143 kg |
| Gebuchter Verbrauch | 128'012 kg | 101'588 kg |

Unterschied der Mittel: 5.5 Prozentpunkte weniger (95-%-Bereich 5.0 bis 6.0), also 83 % weniger.

## Nebenkennzahlen

- **Materialwert der Korrekturen vorher:** 8'236 kg x CHF 3.20 = CHF 26'355. Das ist kein Verlust und keine Einsparung: Das Material wurde verbraucht, nur falsch gebucht.
- **Korrekturen:** Korrigiert wird ab 2 % Abweichung. Vorher war das bei 30 von 30 Zählungen nötig, nachher bei 3 von 24. Auf 104 Zählungen im Jahr sind das 104 gegen 13.

## Nutzen

`python -m lss nutzen --unterschied 91 --von 70 --bis 101 --menge 2 --satz 70 --art kapazitaet`: 91 Korrekturen weniger x 2 Stunden x CHF 70 = CHF 12'740 pro Jahr (Bereich 9'800 bis 14'140, weil 3 von 24 eine kleine Fallzahl ist). Es ist freie Arbeitszeit, kein ausgezahltes Geld.
