---
name: lss-auswahl
description: Bewertet Projektideen für Lean Six Sigma, wählt die passende Methode (sofort umsetzen, Kaizen, DMAIC, DMADV) und lehnt ungeeignete Vorhaben begründet ab. Wird verwendet, wenn Verbesserungsideen verglichen, ein Green- oder Black-Belt-Projekt gesucht oder geprüft werden soll, ob sich ein Thema als Projekt eignet.
---

# Projekt auswählen

## Ablauf

1. **Je Idee klären:** Was ist das Problem, wen stört es, woran sieht man es in Zahlen, wer könnte Sponsor sein?
2. **Methode bestimmen** (Tabelle). Viele Ideen brauchen kein DMAIC.
3. **Bewerten:** Ideen nach Vorlage `vorlagen/ideen.csv` erfassen, dann `python -m lss auswahl DATEI`. Bewertungen gibt der Mensch oder das Team ab; eigene Vorschläge als solche kennzeichnen.
4. **Ergebnis deuten:** Die Rangliste ist eine Gesprächshilfe. Bei knapper Rangfolge entscheidet der Sponsor.
5. **Empfehlung** geben: eine Idee, warum sie, was vor dem Start zu klären ist, und was mit den übrigen geschieht.

## Methode

| Lage | Weg |
|---|---|
| Ursache und Lösung bekannt | direkt umsetzen |
| Verschwendung sichtbar, Team kann selbst entscheiden | Kaizen-Workshop, Skill `lss-lean` |
| Problem messbar, Ursache unbekannt, Prozess besteht | **DMAIC** |
| Prozess oder Produkt gibt es noch nicht | DMADV |
| Akuter Ausfall | zuerst Sofortmassnahme, dann neu beurteilen |

## Muss-Kriterien

Fehlt eines, ist es kein DMAIC-Projekt: **Sponsor**, der Zeit und Mittel freigibt · **messbares Problem** · **Ursache unbekannt**.

## Bewertung 1 bis 5

| Kriterium | 1 | 5 |
|---|---|---|
| nutzen | kaum spürbar | deutlich für Kunden oder Ergebnis |
| strategie | kein Bezug zu Zielen | trifft ein erklärtes Ziel |
| daten | müssen neu aufgebaut werden | liegen vor und sind zugänglich |
| einfluss | Lösung liegt ausserhalb des Bereichs | Team kann selbst ändern |
| dauer | über ein Jahr | drei bis sechs Monate |
| risiko | Eingriff gefährdet Kunden oder Sicherheit | gut umkehrbar |

## Für die Zertifizierung

- Der Prozess läuft **oft genug**, um in der Projektzeit genügend Werte vorher und nachher zu liefern. Grob überschlagen: `python -m lss fallzahl`.
- Kleiner Umfang ist besser: ein Produkt, eine Linie, ein Schritt.
- Ein Projekt wählen, dessen Zahlen gezeigt werden dürfen.
- Form und Frist der Arbeit vor dem Start beim Zertifizierer erfragen.

## Typische Fehler

- Die Lösung steckt im Titel («Software einführen»). Nach dem Problem dahinter fragen.
- Zu gross («Lieferzeit im Werk halbieren»). Mit Wertstrom oder Pareto auf den grössten Anteil eingrenzen.
- Punkte so anpassen, dass der Favorit gewinnt. Ausschlüsse nicht wegdiskutieren.
