# Ausgangswert und Wirkung (künstliche Übungsdaten)

`python -m lss regelkarte ruestzeit.csv --wert Ruestzeit_min --phase Phase`: keine Signale, vorher und nachher stabil.

`python -m lss vergleich ruestzeit.csv --wert Ruestzeit_min --gruppe Phase`

| | vorher | nachher |
|---|---|---|
| Rüstvorgänge | 45 | 35 |
| Mittel | 42.3 min | 28.8 min |
| Standardabweichung | 3.5 min | 3.4 min |

Unterschied: 13.5 Minuten weniger (95-%-Bereich 11.9 bis 15.0), Welch-t-Test, p < 0.001.

Nutzen: `python -m lss nutzen --unterschied 13.5 --von 11.9 --bis 15 --menge 800 --satz 1.5 --art kapazitaet` ergibt CHF 16'200 pro Jahr (Bereich 14'280 bis 18'000).

## Gegenkennzahl Ausschuss beim Anlauf

`python -m lss vergleich anlaufausschuss.csv --wert Ausschuss_Stk --gruppe Phase`: im Mittel 3.6 Stück vorher und 3.5 Stück nachher je Rüstvorgang. Unterschied −0.2 Stück, 95-%-Bereich −1.0 bis 0.7. Vorher vereinbart: höchstens 1 Stück mehr. Eine Verschlechterung um mehr als 0.7 Stück ist damit unwahrscheinlich.

Hinweis: Die Spalte `Hauptgrund` in `ruestzeit.csv` ist zufällig erzeugt und kennt die Umstellung nicht. Sie eignet sich nur zum Üben des Paretos, nicht als Beleg gegen oder für eine Ursache.
