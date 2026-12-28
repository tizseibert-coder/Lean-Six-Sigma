# Lean Six Sigma

Skills, Vorlagen und geprüfte Statistik-Skripte für Claude Code, um Lean-Six-Sigma-Projekte auszuwählen, zu führen, zu präsentieren und für die Zertifizierung vom Yellow Belt bis zum Master Black Belt zu dokumentieren.

**Stand:** Fundament, geprüfte Statistik und die ersten zwei von 15 Skills (`lss-statistik`, `lss-diagramme`) sind gebaut. Prüfläufe der Skills in frischen Sitzungen stehen noch aus.

## Loslegen

```bash
pip install -e ".[test]"
pytest -q
python -m lss --help
python -m lss projekt neu projekte/mein-projekt --name "Mein Projekt"
```

Danach Claude Code in diesem Ordner öffnen und in eigenen Worten fragen, zum Beispiel: «Ist dieser Prozess stabil?»

## Inhalt


- [Analyse](docs/ANALYSE.md): Methode, Statistik, Zertifizierungen, Erfolgsfaktoren, Präsentation
- [Plan](docs/PLAN.md): Aufbau des Repos, Skills, Etappen, Abnahmekriterien
- [Quellen](docs/QUELLEN.md): Belege mit Angabe, wie weit sie geprüft sind
- [Übungsdaten](beispiele/ruestzeit/), [Prüfszenarien](evals/README.md)

**Keine echten Projektdaten in dieses Repo legen, solange es öffentlich ist.** Siehe [Plan, Abschnitt 5](docs/PLAN.md#5-regeln-für-daten-urheberrecht-und-redlichkeit).
