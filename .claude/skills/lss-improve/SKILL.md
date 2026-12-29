---
name: lss-improve
description: Erarbeitet die Improve-Phase eines Lean-Six-Sigma-Projekts mit Lösungen zu bestätigten Ursachen, Auswahl, Risikobewertung (FMEA), Pilot und Wirkungsnachweis. Wird verwendet, wenn Lösungen entwickelt oder verglichen, eine FMEA erstellt, ein Pilot geplant oder geprüft werden soll, ob eine Massnahme gewirkt hat.
---

# Improve: Was beseitigt die Ursache, und wirkt es?

Ergebnis: `loesungen`, `risiken` und `pilot` in `projekt.yaml`.

## Ablauf

1. **Ausgangspunkt prüfen:** Nur Ursachen mit Status `bestaetigt`. Sonst zurück zu `lss-analyze`.
2. **Mehrere Lösungen je Ursache** suchen, auch eine ohne Investition. Bei Verschwendung Skill `lss-lean`.
3. **Auswählen** nach Wirkung auf die Ursache, Aufwand, Zeit und Akzeptanz. Das Team im Prozess entscheidet mit.
4. **Risiken** nach `vorlagen/fmea.csv` bewerten: `python -m lss fmea DATEI`. Sicherheit zuerst.
5. **Pilot planen, bevor er beginnt** (unten).
6. **Wirkung nachweisen** mit `lss-statistik`: Regelkarte mit Phasen **und** Unterschied mit 95-%-Bereich.
7. Prüfen: `python -m lss projekt pruefen ORDNER --phase improve`.

## Stärke einer Lösung

Von stark nach schwach: Ursache entfernen → Fehler unmöglich machen (Poka Yoke) → automatisch erkennen → Standard und Sichtbarkeit → Schulung und Ermahnung.

Besteht die Lösung nur aus Schulung oder «besser aufpassen», eine stärkere suchen.

## Pilotplan

Vor dem Start schriftlich festlegen:

- Wo, wie lange, mit welchen Personen und Produkten
- Zielgrösse, Gegenkennzahl, nötige Fallzahl (`python -m lss fallzahl`)
- Ab welchem Ergebnis eingeführt, angepasst oder abgebrochen wird
- Wer bei Problemen stoppt und wie man zurückkehrt
- Was in dieser Zeit sonst noch ändert

## Wirkung beurteilen

Alle fünf Fragen beantworten:

1. Ist der Unterschied nachgewiesen und gross genug für das Ziel?
2. Sind beide Phasen stabil und gleich gemessen?
3. Hat sich sonst etwas geändert (Produktmix, Personal, Saison)?
4. Ist die Gegenkennzahl gleich geblieben?
5. Ist die bestätigte Ursache tatsächlich verschwunden, oder nur das Ergebnis besser?

Ist das Ziel nicht erreicht, das so berichten. Kein Nachjustieren von Zeitraum, Zielwert oder Ausreissern nach dem Blick auf das Ergebnis.

## Mehrere Einflussgrössen

Hängt die Lösung von Einstellungen ab, die zusammenwirken, ist ein geplanter Versuch (DoE) nötig. Das Paket rechnet noch keine Versuchspläne; das offen sagen und nicht Einflüsse einzeln durchprobieren.
