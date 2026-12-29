# Ausgangswert und Wirkung (künstliche Übungsdaten)

`python -m lss regelkarte daten/ruestzeit.csv --wert Ruestzeit_min --phase Phase`: keine Signale, vorher und nachher stabil.

`python -m lss vergleich daten/ruestzeit.csv --wert Ruestzeit_min --gruppe Phase`

| | vorher | nachher |
|---|---|---|
| Rüstvorgänge | 45 | 35 |
| Mittel | 42.3 min | 28.8 min |
| Standardabweichung | 3.5 min | 3.4 min |

Unterschied: 13.5 Minuten weniger (95-%-Bereich 11.9 bis 15.0), Welch-t-Test, p < 0.001.

Nutzen noch nicht gerechnet.
