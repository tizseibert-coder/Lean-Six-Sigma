---
name: lss-praesentation
description: Erstellt PowerPoint-Präsentationen und A3-Einseiter für Lean-Six-Sigma-Projekte direkt aus dem Projektstand, mit Aussagetiteln, bearbeitbaren Diagrammen und Abgleich jeder Zahl. Wird verwendet, wenn Folien, ein Foliensatz, ein A3, ein Gate-Review, eine Abschlusspräsentation, ein Sponsorentermin oder die Projektpräsentation für die Zertifizierung vorbereitet, gekürzt oder verbessert werden soll.
---

# Präsentation: Was soll danach entschieden sein?

Folien entstehen mit `python -m lss folien`. Die Zahlen kommen aus `projekt.yaml`, die Diagramme aus den Rohdaten. So passen Folie, Bericht und Auswertung zusammen.

## Format wählen

| Anlass | Format | Umfang |
|---|---|---|
| Phase abnehmen lassen | `gate` (mit `--phase`) | 5 bis 8 Folien, endet mit einem Antrag |
| Ergebnis vor der Leitung | `abschluss` | 8 bis 12 Folien, Ergebnis zuerst |
| Projekt für die Zertifizierung zeigen | `zertifizierung` | ganzer DMAIC-Weg, 12 bis 14 Folien für 10 bis 15 Minuten, Einzelheiten in einer Anhangdatei. Form beim Anbieter klären |
| Team, Werkstatt, schneller Überblick | `a3` | eine Seite A3 quer |

## Ablauf

1. **Publikum, Entscheid, Dauer** klären. Fehlt der Entscheid, danach fragen: Er bestimmt den Aufbau. Alles andere aus dem Projektstand nehmen.
2. **Entwurf:** `python -m lss folien entwurf ORDNER --format gate --phase measure`. Es entsteht `praesentationen/gate-measure.yaml`. Was fehlt, steht als `OFFEN` da.
3. **Geschichte zuerst** mit Skill `lss-story`: Nur die Titel schreiben und nacheinander lesen. Sie müssen ohne Folieninhalt eine verständliche Geschichte ergeben. Dann streichen, was sie nicht braucht.
4. **Folien füllen** nach [referenz/foliendatei.md](referenz/foliendatei.md). Zahlen als Platzhalter wie `{kennzahl.basis.wert}` einsetzen, nicht abtippen. Zu jeder Folie eine kurze Sprechnotiz.
5. **Bauen:** `python -m lss folien bauen DATEI.yaml --pdf`. Jeden `MANGEL` beheben, dann erneut bauen.
6. **Ansehen:** PDF mit dem Lesewerkzeug öffnen und jede Folie prüfen (Prüfliste). Ohne LibreOffice gibt es kein PDF: Dann sagen, dass das Bild nicht geprüft ist.
7. **Kritisch lesen lassen:** vor wichtigen Terminen den Agent `lss-sponsor` beauftragen und Foliendatei samt gewünschtem Entscheid mitgeben, vor der Abnahme auch `lss-pruefungsexperte`.

## Mängel richtig beheben

| Meldung | Bedeutet | Richtig |
|---|---|---|
| `OFFEN` | Angabe fehlt | Person fragen oder Angabe in `projekt.yaml` ergänzen. **Nie erfinden** |
| `nicht belegt` | Zahl steht weder im Projektstand noch in den Auswertungen oder Daten | Herkunft suchen und als Auswertung ablegen, oder Zahl streichen |
| `WIDERSPRUCH` | Projektstand und Rohdaten passen nicht zusammen | Klären, welcher Wert stimmt. Nicht die Folie anpassen, bis die Meldung verschwindet |
| `zu lang` | Text passt nicht in lesbarer Grösse | Kürzen oder aufteilen |

Solange Mängel offen sind, steht «ENTWURF» auf jeder Folie. Der Abgleich zeigt, dass eine Zahl irgendwo steht. Ob sie im richtigen Zusammenhang steht, muss man lesen.

## Regeln

- **Titel = Aussage** als Satz, höchstens zwei Zeilen, ohne Punkt. Nicht «Analyse», sondern «Werkzeuge holen braucht ein Drittel der Rüstzeit».
- **Redezeit bestimmt den Umfang:** höchstens eine Folie pro Minute. `dauer: 15` in der Foliendatei setzen, dann prüft das Programm Folienzahl und Länge der Sprechnotizen. Den Aufbau für 10 bis 15 Minuten gibt der [Story-Ratgeber](../../../docs/STORY-RATGEBER.md) vor.
- **Jede Phase hat Anfang und Schluss:** Die Leiste oben zeigt die Phase, die letzte Folie der Phase trägt einen `merksatz`. Bei `zertifizierung` über 20 Minuten oder ohne `dauer` verlangt das Programm eigene Deckblätter (`phase`) und eine Zusammenfassung (`mitnehmen` oder `merksatz`).
- **Eine Aussage je Folie,** darunter der Beleg: Diagramm, Zahl oder kurze Tabelle.
- **Entscheid zuerst denken:** Die letzte Folie sagt, wer was bis wann freigibt und was ohne Entscheid geschieht.
- **Werkzeuge gehören in den Anhang.** Die Leitung will Problem, Ursache, Wirkung, Geld und Risiko sehen. Nachweise mit `anhang: true` ans Ende stellen, bei mehr als drei in eine eigene Datei `NAME_anhang.yaml`.
- **Verlauf statt zwei Balken:** Eine Regelkarte über die Umstellung hinweg ist der stärkste Beleg.
- **Gegenkennzahl zeigen:** Verlangt das Ziel «ohne mehr Ausschuss», gehört die Zahl dazu auf die Wirkungsfolie. Fehlt sie, das auf der Folie sagen.
- **Nutzen getrennt zeigen:** erwartet oder bestätigt, zahlungswirksam oder freie Kapazität. Beträge nie zusammenzählen.
- **Schwächen selbst nennen:** Ziel verfehlt, kleine Fallzahl, offene Ursache. Das schützt vor der ersten kritischen Frage.
- **Wunsch gegen Daten:** Soll eine Folie mehr behaupten, als belegt ist, die belegbare Fassung liefern und den Unterschied in einem Satz erklären.
- **Vertraulich:** Rollen statt Namen, keine Kundennamen, wenn die Folien das Haus verlassen.

## Prüfliste vor der Abgabe

- [ ] Erzählen die Titel allein die Geschichte?
- [ ] Ist nach einer Minute klar, was entschieden werden soll?
- [ ] Keine Mängel, kein «ENTWURF» in der Fusszeile?
- [ ] Jede Folie angesehen: nichts überdeckt, abgeschnitten oder unlesbar?
- [ ] Nicht mehr Folien als Minuten, Zeit für Fragen eingerechnet?
- [ ] Versteht jemand von aussen jede Kennzahl beim ersten Lesen? Frage in Alltagssprache, Rechenbeispiel, Ziel
- [ ] Folgt jede Folie aus der vorherigen? Zuerst das Problem, dann die Frage «Warum?», das Ergebnis erst in Control
- [ ] Passt die Wirkung zur Ursache? Erklärt eine Ursache 70 %, darf die Verbesserung nicht ohne Begründung 90 % sein
- [ ] Bei künstlichen Daten: Hinweis auf jeder Folie sichtbar? Ausschalten (`kennzeichnung: false`) nur auf ausdrücklichen Wunsch und wenn die beurteilende Person weiss, dass die Zahlen angenommen sind

## Zertifizierung

Umfang, Form und Bewertung gibt der Anbieter vor. Bei inspire sind sie nicht veröffentlicht: vor dem Ausarbeiten nachfragen, auch ob KI-Hilfe erlaubt ist. Die Folien stützen den Vortrag. Verstehen und erklären muss die Person das Projekt selbst.

Beispiele mit künstlichen Daten: Zertifizierung unter `beispiele/rohmaterial/praesentationen/`, Abschluss und A3 unter `beispiele/ruestzeit/praesentationen/`.
