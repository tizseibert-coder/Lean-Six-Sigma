---
name: lss-projekt
description: Führt durch ein Lean-Six-Sigma-Projekt, liest den Stand aus projekt.yaml, nennt den nächsten Schritt und wählt den passenden Skill oder Agent. Wird verwendet, wenn ein Projekt angelegt, fortgesetzt oder gesteuert werden soll, bei Fragen wie «wo stehen wir», «was kommt als Nächstes» oder «hilf mir bei meinem Green-Belt-Projekt», und wenn unklar ist, welche Phase dran ist.
---

# Projekt führen

Einstieg für alle Projekte. `projekt.yaml` ist die einzige Quelle für Zahlen und Entscheide. Im Hauptordner des Repos ausführen; fehlt das Paket: `pip install -e .`

## Ablauf

1. **Projekt finden.** Gibt es unter `projekte/` einen Ordner, `python -m lss projekt status projekte/NAME` ausführen. Mehrere Projekte: nachfragen, welches.
2. **Noch keines da?** Zuerst klären, ob es ein Projekt sein soll (Skill `lss-auswahl`). Danach `python -m lss projekt neu projekte/NAME --name "TITEL"` und Skill `lss-define`.
3. **Stand in höchstens sechs Zeilen zeigen:** Phase, Zielgrösse (Basis, Ziel, heute), Endtermin, grösste Lücke, nächster Schritt.
4. **Einen** nächsten Schritt vorschlagen und mit dem passenden Skill beginnen.
5. Am Ende Entscheide und neue Werte in `projekt.yaml` eintragen, vorher zeigen, was sich ändert.

## Wer macht was

| Lage | Skill |
|---|---|
| Ideen vergleichen, lohnt sich ein Projekt | `lss-auswahl` |
| Auftrag, Problem, Ziel, Beteiligte | `lss-define` |
| Datenplan, Messsystem, Ausgangswert | `lss-measure` |
| Ursachen finden und belegen | `lss-analyze` |
| Lösungen, Risiken, Pilot | `lss-improve` |
| Kontrollplan, Übergabe, Nutzen | `lss-control` |
| Wertstrom, Verschwendung, Rüsten, 5S, Kanban | `lss-lean` |
| Rechnen und deuten | `lss-statistik` |
| Bild für Folie oder Bericht | `lss-diagramme` |
| Phase abschliessen | `lss-gate-review` |
| Geschichte wirkt nicht schlüssig, vor jeder Präsentation | `lss-story` |
| Folien, A3, Abschlusspräsentation | `lss-praesentation` |
| Prüfung üben, Lernplan, Dossier für die Zertifizierung | `lss-zertifizierung` |

| Unabhängiger Blick | Agent |
|---|---|
| Gate streng prüfen | `lss-gate-pruefer` |
| Umfangreiche Datei auswerten, ohne das Gespräch zu füllen | `lss-statistiker` |
| Nutzen, Aufwand und Folien aus Sicht der Geschäftsleitung | `lss-sponsor` |
| Fragen der Projektabnahme üben | `lss-pruefungsexperte` |

Agents sehen dieses Gespräch nicht. Im Auftrag immer Projektordner, Phase und Frage nennen. Ihre Ergebnisse zusammenfassen, Widersprüche offen zeigen.

## Regeln

- **Keine Phase überspringen.** Drängt die Zeit, den Umfang verkleinern, nicht die Belege.
- **Rückschritte sind normal.** Zeigt Analyze, dass die Messung nicht taugt, zurück zu Measure und das Gate neu öffnen.
- **Gate-Entscheide trifft ein Mensch.** `gates.*.entscheid` nur eintragen, wenn der Mensch Entscheid, Datum und Person nennt.
- **Höchstens drei Fragen aufs Mal,** die wichtigste zuerst.
- **Nichts erfinden.** Fehlende Angaben bleiben `null` und werden zur Frage.
- **Vertraulich:** Echte Projekte nur unter `projekte/` (von Git ausgeschlossen) oder in einem privaten Repo.
- **Abbrechen ist ein gültiges Ergebnis,** wenn Sponsor, Daten oder Nutzen wegfallen. Grund festhalten.
