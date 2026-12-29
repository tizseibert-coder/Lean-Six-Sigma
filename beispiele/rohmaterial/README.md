# Vorzeigeprojekt: Rohmaterialdifferenz im Spritzguss

Ein vollständiges Green-Belt-Projekt von Define bis Control. **Betrieb, Aussagen und alle Zahlen sind erfunden.** Es zeigt, wie ein gutes Projekt aussieht, und gilt nicht als Zertifizierungsnachweis.

**Die Geschichte:** Das System zeigt mehr Granulat an, als im Lager ist. Die Ursache liegt aber nicht im Lager: Nach einem Werkzeugumbau wiegt das Teil mehr, im System steht noch das alte Sollgewicht, und es wird zu wenig abgebucht.

| | vorher | nachher | Ziel |
|---|---|---|---|
| **KPI 1 Lagerbestand:** Bestand im System gegen gezählten Bestand | 6.7 % | 1.2 % | höchstens 5 % |
| **KPI 2 Sollgewichte:** Artikel mit mehr als 5 % Abweichung | 40.7 % | 0 % | höchstens 5 % |

**Präsentation:** [PDF ansehen](praesentationen/zertifizierung.pdf) oder [PowerPoint herunterladen](praesentationen/zertifizierung.pptx), 14 Folien für 10 bis 15 Minuten, mit Sprechnotizen. Einzelheiten für Rückfragen: [Anhang als PDF](praesentationen/zertifizierung_anhang.pdf) oder [PowerPoint](praesentationen/zertifizierung_anhang.pptx)

## Was in jeder Phase liegt

| Phase | Inhalt | Dateien |
|---|---|---|
| Define | Charter v1.0, Befragung (VOC), SIPOC, Charter v2.0 mit zwei KPI | [projekt.yaml](projekt.yaml), [kpi.md](auswertungen/kpi.md), Folien 2 bis 5 |
| Measure | Zwei Messsysteme, Grund für die schlechte Gage R&R, Schulung und Wirkung, Ausgangslage mit Cpk | [messsystem.md](auswertungen/messsystem.md), [sollgewichte.md](auswertungen/sollgewichte.md), [bestand.md](auswertungen/bestand.md) |
| Analyze | Daten nach Maschine, Schicht und Werkzeug geschichtet, ein Ishikawa je KPI | [ursachen.md](auswertungen/ursachen.md), [Ishikawa Sollgewichte](ishikawa_sollgewichte.yaml), [Ishikawa Lagerbestand](ishikawa_lagerbestand.yaml) |
| Improve | Lösung je bestätigte Ursache, Pilot, Risiken | [pilot.md](auswertungen/pilot.md), [fmea.csv](fmea.csv) |
| Control | Regelkarte, Kontrollplan, Nutzen | [bestand.md](auswertungen/bestand.md), [kontrollplan.csv](auswertungen/kontrollplan.csv) |

## Worauf du achten kannst

- **Jede Phase** ist oben in der Leiste sichtbar und endet mit einem Satz zum Mitnehmen. Folie 14 zeigt die ganze Methodik auf einen Blick.
- **Der rote Faden** folgt dem [Story-Ratgeber](../../docs/STORY-RATGEBER.md).
- **Analyze folgt zwei Fragen.** Warum stimmt der Bestand nicht? Weil die Gewichte falsch sind. Warum sind die Gewichte falsch? Weil ein Umbau keine neue Messung auslöst. Das Ergebnis kommt erst am Schluss.
- **Merkmale vor der Messung festlegen.** Ohne die Spalte «Werkzeug» wäre die Ursache unsichtbar geblieben.
- **Charter v1.0 kennt die Ursache noch nicht.** KPI 2, der engere Umfang und zwei Teammitglieder kommen erst nach der Befragung dazu. Darum gibt es zwei Versionen.
- **Messsystem mit Grund.** Die Waage war genau, aber drei Personen wägten auf drei Arten. Mit gemeinsamer Arbeitsanweisung sank die Gage R&R von 23.2 auf 8.7 %. Erst danach wurden die Artikel gewogen.
- **Ursache und Wirkung passen zusammen.** Die falschen Gewichte erklären 85 % der Differenz, nach der Korrektur sinkt sie um 83 %. Der Rest wird als offen ausgewiesen.
- **Der Cpk vorher ist nur eine Grössenordnung,** weil zwei Gruppen gemischt sind. Massgebend ist der Anteil ausserhalb.
- **Der Nutzen ist nicht der Materialwert.** Das Material wurde verbraucht, nur falsch gebucht. Frei wird Arbeitszeit.
- **Kein Hypothesentest auf den Folien.** Die Gruppen unterscheiden sich so deutlich, dass das Bild genügt. Bei knapperen Unterschieden braucht es einen Test.

## Selbst nachrechnen

```bash
cd beispiele/rohmaterial
python -m lss projekt status .
python -m lss regelkarte bestand.csv --wert Abweichung_pct --phase Phase
python -m lss gage messsystem_nachher.csv --teil Teil --pruefer Person --wert Gewicht_g
python -m lss folien bauen praesentationen/zertifizierung.yaml --pdf
```

`python erzeuge_daten.py` erzeugt genau dieselben Daten neu.
