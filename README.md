# Lean Six Sigma

Eine Werkstatt für [Claude Code](https://code.claude.com/docs/en/overview), mit der du Lean-Six-Sigma-Projekte von der Idee bis zum Abschluss führst, Präsentationen daraus erstellst und dich auf die Zertifizierung vorbereitest. Du schreibst in eigenen Worten, was du brauchst. Claude wählt das passende Vorgehen, und geprüfte Skripte rechnen.

![Regelkarte der Rüstzeit vor und nach der Umstellung](docs/bilder/regelkarte.png)

*Aus dem [Übungsprojekt Rüstzeit](beispiele/ruestzeit/) mit künstlichen Daten.*

**So wird aus einem Projekt eine verständliche Geschichte:** Der [Story-Ratgeber](docs/STORY-RATGEBER.md) führt von Charter v1.0 bis zur Abnahme.

**So sieht ein fertiges Projekt aus:** Das [Vorzeigeprojekt Rohmaterialdifferenz](beispiele/rohmaterial/) führt von Define bis Control, mit [14 Folien als PDF](beispiele/rohmaterial/praesentationen/zertifizierung.pdf). Alle Zahlen sind erfunden.

## Was du damit machen kannst

| Du schreibst | Du bekommst |
|---|---|
| «Hilf mir, mein Green-Belt-Projekt zu starten.» | Projektordner, Auftrag und den nächsten Schritt |
| «Ist dieser Prozess stabil?» mit CSV- oder Excel-Datei | Regelkarte, Deutung und Warnungen, wenn die Daten nicht reichen |
| «Lass den Gate-Prüfer meine Analyze-Phase prüfen.» | unabhängiges Urteil: bestanden, Auflagen oder Stopp |
| «Mach mir Folien für das Measure-Gate.» | bearbeitbare PowerPoint-Datei aus deinem Projektstand |
| «Frag mich ab, ich habe bald Prüfung.» | Übungsfragen mit Auswertung und Lernstand |

## Einrichten

Du brauchst Python ab Version 3.10 und Claude Code.

```bash
git clone https://github.com/tizseibert-coder/Lean-Six-Sigma.git
cd Lean-Six-Sigma
pip install -e .
python -m lss --help
```

Danach Claude Code in diesem Ordner starten. Skills und Agents werden automatisch erkannt.

## Ein Projekt führen

1. **Starten:** «Hilf mir, mein Projekt zu starten.» Claude klärt zuerst, ob sich ein Projekt lohnt, und legt es unter `projekte/` an.
2. **Phase bearbeiten:** Define, Measure, Analyze, Improve und Control haben je einen eigenen Skill.
3. **Gate prüfen:** Vor jeder nächsten Phase prüft ein Agent die Belege. Den Entscheid trifft immer ein Mensch.
4. **Weiterarbeiten:** «Wo stehen wir?» genügt. Der ganze Stand liegt in einer Datei, `projekt.yaml`.

## Skills

| Wofür | Skill |
|---|---|
| Einstieg, Stand, nächster Schritt | `lss-projekt` |
| Projektideen vergleichen, auswählen oder ablehnen | `lss-auswahl` |
| Die fünf DMAIC-Phasen | `lss-define`, `lss-measure`, `lss-analyze`, `lss-improve`, `lss-control` |
| Wertstrom, Rüsten (SMED), 5S, Kanban | `lss-lean` |
| Regelkarten, Prozessfähigkeit, Messsystem, Tests, Regression | `lss-statistik` |
| Diagramme mit klarer Aussage | `lss-diagramme` |
| Phase streng prüfen | `lss-gate-review` |
| Roter Faden: Ist die Projektgeschichte schlüssig? | `lss-story` |
| PowerPoint für Gate, Abschluss und Zertifizierung, A3 | `lss-praesentation` |
| Übungsfragen, Lernplan, Dossierprüfung | `lss-zertifizierung` |

## Agents

Agents kennen dein Gespräch nicht und urteilen deshalb unabhängig.

| Aufgabe | Agent |
|---|---|
| Öffnet die Belege, rechnet nach und empfiehlt einen Gate-Entscheid | `lss-gate-pruefer` |
| Stellt die Fragen der Geschäftsleitung zu Nutzen und Aufwand | `lss-sponsor` |
| Übt mit dir das Fachgespräch zur Projektabnahme | `lss-pruefungsexperte` |
| Wertet umfangreiche Dateien aus | `lss-statistiker` |

## Für die Prüfung üben

Zurzeit gibt es Lerninhalte für den **Green Belt**: 73 Wissensfragen und 21 Rechenaufgaben mit wechselnden Zahlen zu 13 Themen. Das geht im Gespräch oder direkt:

```bash
python -m lss lernen quiz --anzahl 10
python -m lss lernen auswerten privat/lernen/quiz-NUMMER.yaml --antworten="1a 2c 3-"
python -m lss lernen stand
```

Alle Fragen sind selbst geschrieben. Sie stammen nicht aus echten Prüfungen und sagen kein Ergebnis voraus.

## Deine Daten

**Dieses Repo ist öffentlich.** Zwei Ordner schliesst Git aus. Sie bleiben auf deinem Gerät und werden nicht gesichert, sorge also selbst für eine Kopie:

- `projekte/` für echte Projekte
- `privat/` für Lernstand, Kursunterlagen und eigene Fragen

Lege nirgends sonst Firmendaten oder Kursunterlagen ab. Mehr dazu im [Plan, Abschnitt 5](docs/PLAN.md#5-regeln-für-daten-urheberrecht-und-redlichkeit).

## Wie weit du dich darauf verlassen kannst

- **Statistik:** geprüft mit Referenzwerten des US-Normeninstituts NIST, Handrechnungen und Simulationen. Die Tests laufen bei jeder Änderung automatisch.
- **Skills und Agents:** mit Aufgaben erprobt, die absichtlich Fallen enthalten, meist je einmal. Beurteilt hat Claude selbst, keine Fachperson. Ergebnisse und Grenzen stehen in den [Prüfszenarien](evals/README.md).
- **Noch offen:** Ein echtes Projekt ist damit noch nicht durchgelaufen.
- **Zertifizierer** haben eigene Regeln, auch zum Einsatz von KI. Kläre sie vor der Abgabe.

## Stand und nächste Etappen

13 von 15 geplanten Skills sind gebaut. Es fehlen:

- Versuchsplanung (DoE) und Lerninhalte für den Black Belt
- Programmführung und Coaching für den Master Black Belt
- Design for Six Sigma

## Aufbau

| Ordner | Inhalt |
|---|---|
| [`beispiele/rohmaterial/`](beispiele/rohmaterial/) | Vorzeigeprojekt im Spritzguss, vollständig von Define bis Control, mit [Zertifizierungspräsentation](beispiele/rohmaterial/praesentationen/zertifizierung.pptx), erfundene Daten |
| [`beispiele/ruestzeit/`](beispiele/ruestzeit/) | Übungsprojekt mit künstlichen Daten bis vor das letzte Gate, mit [Abschlusspräsentation](beispiele/ruestzeit/praesentationen/abschluss.pptx) und [A3](beispiele/ruestzeit/praesentationen/a3.pptx) |
| [`docs/`](docs/) | [Analyse](docs/ANALYSE.md) der Methode und Zertifizierungen, [Plan](docs/PLAN.md), [Quellen](docs/QUELLEN.md) mit Prüfstand |
| [`lernen/`](lernen/) | Übungsfragen |
| [`vorlagen/`](vorlagen/) | Projektstand, Datenplan, FMEA, Ishikawa, Kontrollplan, Wertstrom, Ideenliste |
| [`lss/`](lss/), [`tests/`](tests/) | Rechenprogramm und seine Tests |
| [`evals/`](evals/) | Prüfszenarien für Skills und Agents |
| `.claude/` | Skills und Agents |

## Mitarbeiten am Code

```bash
pip install -e ".[test]"
pytest -q
```

Regeln für Sprache, neue Rechnungen und neue Skills stehen in [CLAUDE.md](CLAUDE.md).
