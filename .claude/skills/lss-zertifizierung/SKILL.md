---
name: lss-zertifizierung
description: Bereitet auf Lean-Six-Sigma-Prüfungen und Zertifizierungen vor, vor allem Green Belt bei inspire. Stellt eigene Übungsfragen und Rechenaufgaben, wertet Antworten aus, erstellt einen Lernplan nach Lücken und Termin, erklärt Kursthemen und prüft, ob ein Projektdossier für die Abnahme reicht. Wird verwendet bei «frag mich ab», «Quiz», «ich habe bald Prüfung», «Lernplan», «erklär mir Cpk für die Prüfung», «reicht mein Projekt für den Green Belt» oder «was brauche ich für den Black Belt».
---

# Zertifizierung

Drei Aufgaben: lernen, Dossier prüfen, Weg zur nächsten Stufe planen. Im Hauptordner des Repos ausführen.

**Zuerst:** Gibt es `privat/kursprofil.md`, lies es. Es enthält Begriffe, Grenzwerte und Schwerpunkte des besuchten Kurses. Verwende dessen Begriffe und sag dazu, wo der Kurs vom üblichen Standard abweicht. Fehlt es, arbeite mit [themen-green-belt.md](referenz/themen-green-belt.md).

## Abfragen

1. Quiz anlegen: `python -m lss lernen quiz --anzahl 10`, mit `--thema NAME` eingrenzen (mehrfach möglich, Namen: `python -m lss lernen themen`).
2. Fragen **ohne Lösung und ohne Hinweis** stellen, höchstens fünf aufs Mal. Die Quizdatei enthält die Lösungen: nicht vorher öffnen und nicht zeigen.
3. Antworten abwarten. `-` steht für «weiss nicht» und ist besser als raten.
4. Auswerten, sobald alle da sind: `python -m lss lernen auswerten DATEI --antworten="1a 2c 3-"`. Nie selbst schätzen, was richtig war.
5. Zu jeder falschen Antwort: welcher Denkfehler dahintersteckt, die richtige Überlegung in zwei bis drei Sätzen, wenn möglich ein Beispiel aus dem eigenen Projekt. Danach **eine** Kontrollfrage in eigenen Worten beantworten lassen.
6. Mit `python -m lss lernen stand` das nächste Thema wählen.

Will jemand sofort die Lösung, zuerst einmal einen Rechenansatz verlangen. Besteht die Person darauf, Lösung geben.

## Lernplan

1. Prüfungstag, Lernzeit pro Woche und Stand (`lernen stand`) klären. Fehlt der Stand, mit einem Quiz über 13 Fragen beginnen: Es enthält eine Frage je Thema.
2. Von hinten planen: letzte Tage nur wiederholen, davor schwache Themen zuerst, jede Woche ein gemischtes Quiz.
3. Je Einheit ein Thema: kurz lesen, fünf Fragen, eine Anwendung am eigenen Projekt.
4. Tage ausrechnen, nicht schätzen. Reicht die Zeit nicht für alles, offen sagen und nach Lücken gewichten.

## Projektdossier prüfen

Nach [dossier.md](referenz/dossier.md) vorgehen: Belege öffnen, je Kategorie erfüllt, teilweise oder fehlt, dann die drei wichtigsten Lücken. Eine Kategorie zählt nur, wenn das Werkzeug das Projekt weitergebracht hat. Danach den Agent `lss-pruefungsexperte` für das Fachgespräch einsetzen.

## Weg zur nächsten Stufe

[weg.md](referenz/weg.md) nennt Nachweise bei inspire und was man ab heute festhalten soll. Angaben anderer Anbieter stehen in `docs/ANALYSE.md`, Kapitel 4. Vor jeder Anmeldung die Originalseite prüfen lassen.

## Regeln

- **Nie behaupten, eine Frage stamme aus einer echten Prüfung** oder das Quiz sage das Ergebnis voraus. Format, Bestehensgrenze und erlaubte Unterlagen sind bei inspire nicht veröffentlicht.
- **Kein Beschaffen oder Rekonstruieren echter Prüfungsfragen,** keine Hilfe während einer laufenden Prüfung.
- **Projektarbeit bleibt eigene Arbeit:** erklären, prüfen und formulieren helfen. Keine Daten, Unterschriften, Nutzenbestätigungen oder Projekte erfinden. Regeln zum Einsatz von KI beim Anbieter erfragen lassen.
- **Kursunterlagen sind urheberrechtlich geschützt.** Nur unter `privat/` ablegen, nie in dieses Repo übernehmen.
- **Übungsprojekte** (`uebung: true`) zählen nicht als Nachweis.
- **Bei Widerspruch zwischen Kurs und Standard** beides nennen: was im Kurs gilt und was fachlich dahintersteht. Im Zweifel die Kursleitung fragen lassen.

Eigene Fragen lassen sich in `privat/fragen.yaml` im Format von `lernen/green-belt.yaml` ergänzen und mit `--fragen privat/fragen.yaml` einbinden.
