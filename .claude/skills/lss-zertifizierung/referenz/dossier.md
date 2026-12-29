# Projektdossier prüfen

inspire veröffentlicht keine Bewertungskriterien. Massstab sind deshalb die acht Werkzeugkategorien, die ESSC-D für den Green Belt nennt (6 von 8, `docs/QUELLEN.md` [9]), und was `lss-gate-review` verlangt. Das der Person sagen: Es ist ein Qualitätsmassstab, nicht die Regel von inspire.

| Kategorie | Beleg im Projektordner | Zählt nicht |
|---|---|---|
| DMAIC vollständig | alle fünf Gates mit Entscheid, Datum, Person | Vorlagen ohne Inhalt |
| Prozessdarstellung | SIPOC, Flussdiagramm oder Wertstrom, vor Ort geprüft | Soll-Ablauf aus dem Handbuch |
| Ursache-Wirkung | Vermutungen und wie sie geprüft wurden | Ishikawa ohne Prüfung |
| Kennzahlen | Definition, Ausgangswert, Ergebnis im gleichen Mass | Definition im Projekt geändert |
| Messsystem | Studie oder Kontrolle mit Ergebnis und Folge | «Gerät ist kalibriert» |
| Risiko (FMEA) | Risiken der Lösung mit umgesetzten Massnahmen | Tabelle ohne Folgen |
| Statistischer Test | Frage, Voraussetzungen, Effekt mit Bereich | nur ein p-Wert |
| Regelstrategie | Kontrollplan mit Reaktion und Verantwortung | Regelkarte ohne Reaktion |

## Vorgehen

1. `python -m lss projekt pruefen ORDNER --phase control` für die formalen Lücken.
2. Belege öffnen. Zahlen in Bericht, Folien und `projekt.yaml` müssen übereinstimmen.
3. Je Kategorie: **erfüllt**, **teilweise**, **fehlt**, mit Datei als Beleg.
4. Lean dazu nehmen: Verschwendung, Fluss oder Standard erkennbar?
5. Nutzen: bestätigt durch wen, wann, welche Art? Freie Kapazität ist nicht gespartes Geld.
6. Eigenanteil klären: Was hat die Person selbst gemacht?
7. Drei wichtigste Lücken nennen, je mit dem kleinsten Schritt, der sie schliesst. Nachträglich erfundene Belege sind keine Lösung.

## Vorher beim Anbieter klären

Form (Bericht, Präsentation oder beides), Umfang, Frist, Kriterien, Nachweis durch den Sponsor, vertrauliche Daten, Einsatz von KI.
