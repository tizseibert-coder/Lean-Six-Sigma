# Lean Six Sigma

Skills, Vorlagen und geprüfte Statistik-Skripte für Claude Code, um Lean-Six-Sigma-Projekte auszuwählen, zu führen, zu präsentieren und für die Zertifizierung vom Yellow Belt bis zum Master Black Belt zu dokumentieren.

**Stand:** 13 von 15 Skills und vier Agents sind gebaut. Sie decken den ganzen DMAIC-Weg samt Lean, Gate-Prüfung, Präsentation und Lernen für den Green Belt ab. Es fehlen Lerninhalte für den Black Belt, Programmführung und Design for Six Sigma. Testergebnisse: [Prüfszenarien](evals/README.md).

## Loslegen

```bash
pip install -e ".[test]"
pytest -q
python -m lss --help
python -m lss projekt neu projekte/mein-projekt --name "Mein Projekt"
```

Danach Claude Code in diesem Ordner öffnen und in eigenen Worten fragen, zum Beispiel:

- «Hilf mir, mein Green-Belt-Projekt zu starten.»
- «Ist dieser Prozess stabil?» mit einer CSV- oder Excel-Datei
- «Lass den Gate-Prüfer meine Analyze-Phase prüfen.»
- «Mach mir Folien für das Measure-Gate.»
- «Frag mich ab, ich habe bald Green-Belt-Prüfung.»

## Skills und Agents

| Wofür | Skill |
|---|---|
| Einstieg, Stand, nächster Schritt | `lss-projekt` |
| Idee auswählen | `lss-auswahl` |
| DMAIC | `lss-define`, `lss-measure`, `lss-analyze`, `lss-improve`, `lss-control` |
| Wertstrom, SMED, 5S, Kanban | `lss-lean` |
| Rechnen und zeichnen | `lss-statistik`, `lss-diagramme` |
| Phase prüfen | `lss-gate-review` |
| PowerPoint und A3 aus dem Projektstand | `lss-praesentation` |
| Übungsfragen, Lernplan, Dossierprüfung | `lss-zertifizierung` |

| Unabhängiger Blick | Agent |
|---|---|
| Strenger Gate-Prüfer | `lss-gate-pruefer` |
| Datenauswertung im Hintergrund | `lss-statistiker` |
| Sponsor und Finanzen | `lss-sponsor` |
| Fragen zur Projektabnahme | `lss-pruefungsexperte` |

## Inhalt

- [Beispielprojekt](beispiele/ruestzeit/) mit künstlichen Daten, von der Charter bis zur Vorbereitung des Abschlusses: [Abschlusspräsentation](beispiele/ruestzeit/praesentationen/abschluss.pptx), [A3](beispiele/ruestzeit/praesentationen/a3.pptx)
- [Analyse](docs/ANALYSE.md): Methode, Statistik, Zertifizierungen, Erfolgsfaktoren, Präsentation
- [Plan](docs/PLAN.md): Aufbau des Repos, Skills, Etappen, Abnahmekriterien
- [Quellen](docs/QUELLEN.md): Belege mit Angabe, wie weit sie geprüft sind
- [Prüfszenarien](evals/README.md)

**Keine echten Projektdaten in dieses Repo legen, solange es öffentlich ist.** Siehe [Plan, Abschnitt 5](docs/PLAN.md#5-regeln-für-daten-urheberrecht-und-redlichkeit).
