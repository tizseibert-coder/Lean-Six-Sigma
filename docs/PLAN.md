# Plan: Lean-Six-Sigma-Repo

Stand: 29. Dezember 2026. Gebaut sind Etappe 0, 1 und die Skills und Agents der Etappen 2a bis 2c, siehe Abschnitt 6. Grundlage: [ANALYSE.md](ANALYSE.md).

## 1. Ziel

Das Repo soll drei Dinge leisten:

1. **Projekte führen:** von der Auswahl bis zum bestätigten Nutzen, mit klaren Gates.
2. **Zertifizierungen vorbereiten:** Wissen, Projektnachweis und Portfolio, vom Yellow bis zum Master Black Belt.
3. **Überzeugend präsentieren:** Diagramme, Einseiter und PowerPoint direkt aus dem Projektstand.

**Nicht das Ziel:** Projekte erfinden, Prüfungen ablegen, Minitab vollständig nachbauen oder eine Web-App.

## 2. Grundentscheide

| Entscheid | Begründung |
|---|---|
| ASQ Body of Knowledge als inhaltliches Gerüst | öffentlich, detailliert, deckt alle vier Stufen ab |
| inspire als Zielzertifizierer | Prüfung und Projekt auf jeder Stufe: Green 1, Black 2, Master Black 10 betreute Projekte [32–34] |
| ESSC-D «Six Sigma plus Lean» als Qualitätsmassstab für Projektarbeiten | inspire veröffentlicht keine Bewertungskriterien; ESSC-D ist deutschsprachig, frei zugänglich und klar: 8 von 10 Werkzeugkategorien plus 2 von 3 Lean-Kategorien |
| Statistik in Python, getestet | nachprüfbar, kostenlos, kein Raten durch das Modell |
| Ein Projektstand als Datei, alles andere daraus erzeugt | Zahlen in Bericht und Folien können nicht auseinanderlaufen |
| Sprache Deutsch, Fachbegriffe auch englisch | Arbeit im Betrieb deutsch, ASQ- und IASSC-Unterlagen englisch |
| Eigene Skills, vorhandene nur als Vergleich | Es gibt öffentliche LSS-Skills [31], ihre Statistik ist aber ungeprüft |

## 3. Aufbau

```
.claude/skills/        die Skills (Abschnitt 4)
.claude/agents/        die Agents (Abschnitt 4)
lss/                   Python-Paket: Statistik, Diagramme, Projektstand
tests/                 Prüfung gegen Referenzwerte
vorlagen/              Charter, Datenplan, FMEA, Kontrollplan, A3, PowerPoint
beispiele/             durchgerechnetes Übungsprojekt mit künstlichen Daten
evals/                 Prüfszenarien je Skill
docs/                  Analyse, Plan, Quellen, Methodenblätter
projekte/              eigene Projekte, von Git ausgeschlossen
```

Jedes Projekt hat eine Datei `projekt.yaml` mit Charter, Zielgrösse, Hypothesen, Entscheiden, Gate-Stand und Nutzen. Alle Skills lesen und schreiben dort.

## 4. Die Skills

| # | Skill | Aufgabe | Ergebnis |
|---|---|---|---|
| 1 | `lss-projekt` | **Orchestrierung:** Stand lesen, nächsten Schritt nennen, richtigen Skill wählen | Status, Massnahmenliste |
| 2 | `lss-auswahl` | Ideen bewerten, Methode wählen, ungeeignete Projekte ablehnen | Rangliste mit Begründung |
| 3 | `lss-define` | Charter, SIPOC, VOC/CTQ, Stakeholder, Nutzenlogik | Charter |
| 4 | `lss-measure` | Datenplan, Messsystem, Ausgangswert | Baseline |
| 5 | `lss-analyze` | Hypothesen sammeln, prüfen, verwerfen | Ursachennachweis |
| 6 | `lss-improve` | Lösungen, FMEA, DoE, Pilot | Wirkungsnachweis |
| 7 | `lss-control` | Kontrollplan, SPC, Übergabe, Nutzenbestätigung | Abschlussbericht |
| 8 | `lss-lean` | Wertstrom, 5S, SMED, Kanban, Kaizen-Workshop | Soll-Zustand, Massnahmen |
| 9 | `lss-statistik` | Verfahren wählen, Voraussetzungen prüfen, rechnen, deuten | Ergebnis in Klartext und Rohwerten |
| 10 | `lss-gate-review` | Strenger Prüfer aus Sicht eines Master Black Belt | Bestanden / Auflagen / Stopp |
| 11 | `lss-diagramme` | Regelkarte, Pareto, Histogramm, Boxplot, Ishikawa, Wertstrom | SVG, PNG |
| 12 | `lss-praesentation` | A3, Gate, Abschluss, Zertifizierungsdossier | PPTX, PDF |
| 13 | `lss-zertifizierung` | Weg wählen, Lernplan, Übungsfragen, Dossierprüfung | Lücken- und Lernplan |
| 14 | `lss-programm` | Portfolio, Coaching, Schulung, Reifegrad (Stufe MBB) | Portfolio-Übersicht, Coachingprotokoll |
| 15 | `lss-dfss` | DMADV, QFD, Toleranzen | Designnachweis |
| 16 | `lss-story` | Roten Faden prüfen: Charter-Versionen, Messsystem, Ursache und Wirkung | Liste der Brüche, [Story-Ratgeber](STORY-RATGEBER.md) |

### Agents

Skills geben die Anleitung im laufenden Gespräch. Agents arbeiten in einem eigenen Kontext und sehen das Gespräch nicht. Sie lohnen sich dort, wo ein unabhängiger Blick zählt oder viel Rohausgabe anfällt. Für die einzelnen DMAIC-Phasen gibt es bewusst keine Agents, weil dort laufend nachgefragt werden muss.

| Agent | Aufgabe | Darf Dateien schreiben |
|---|---|---|
| `lss-gate-pruefer` | Belege öffnen, Zahlen nachrechnen, Empfehlung zum Gate | nein |
| `lss-statistiker` | Dateien auswerten, kurze Antwort mit Diagramm | ja, nur Auswertungen |
| `lss-sponsor` | Nutzen, Aufwand und Folien aus Sicht der Geschäftsleitung | nein |
| `lss-pruefungsexperte` | Fachfragen zur Projektabnahme stellen, Antworten bewerten | nein |

**Bauregeln** nach der Anleitung von Anthropic [30]: `SKILL.md` unter 500 Zeilen, Beschreibung in der dritten Person, Details in direkt verlinkten Dateien, Rechnen über Skripte und mindestens drei Prüfszenarien je Skill, die **vor** dem ausführlichen Text entstehen.

**Feste Schranken in allen Skills:**

- Fehlt eine Angabe, wird gefragt. Annahmen werden als solche markiert.
- Keine Fähigkeitskennzahl ohne Stabilitätsprüfung.
- Keine Ursache gilt ohne Daten oder Versuch als bestätigt.
- Kein Gate ohne Sponsor, keine Einsparung ohne Rechenweg.

## 5. Regeln für Daten, Urheberrecht und Redlichkeit

- **Vertraulichkeit:** Das Repo ist zurzeit öffentlich. Echte Firmendaten gehören nicht hinein. `projekte/` wird von Git ausgeschlossen; für versionierte echte Projekte braucht es ein privates Repo.
- **Urheberrecht:** Keine Texte oder Prüfungsfragen aus ASQ-Handbüchern, AIAG-Manualen oder ISO-Normen. Übungsfragen schreiben wir selbst.
- **Redlichkeit:** Künstliche Daten sind immer als Übung gekennzeichnet und nie als Projektnachweis verwendbar. Bestätigungen wie das ASQ-Affidavit unterschreiben nur Personen, die das Projekt kennen. Regeln des Zertifizierers zum Einsatz von KI werden vor der Abgabe geprüft.

## 6. Etappen

Zuerst entsteht ein schmaler, vollständiger Weg durch ein ganzes Projekt, danach die Breite. Den Takt gibt das Green-Belt-Projekt vor.

| Etappe | Inhalt | Fertig, wenn |
|---|---|---|
| **0 Fundament** – gebaut | Struktur, `projekt.yaml`, automatische Tests | Testlauf ist grün. Offen: Angaben zu SAQ und TÜV; für den Weg über inspire nicht nötig |
| **1 Statistik** – gebaut | Regelkarten, Fähigkeit, MSA, Tests, Fallzahl, Regression; Skills 9 und 11 | Ergebnisse stimmen mit NIST-Referenzdaten, Handrechnungen und Simulationen überein. [Prüfläufe](../evals/README.md) durchgeführt |
| **2a Projektstart** – gebaut | Skills 1, 2, 3 und 10, vier Agents | Offen: Define-Gate des echten Projekts mit dem Sponsor durchgeführt; der Prüfer findet absichtlich eingebaute Fehler im Übungsprojekt |
| **2b Messen und Analysieren** – gebaut | Skills 4, 5 und 8 (Lean) | Offen: Übungsprojekt bis zur bestätigten Ursache. Wertstrom wird gerechnet und gezeichnet |
| **2c Verbessern und Steuern** – gebaut | Skills 6 und 7 | Offen: ein Übungsprojekt, das von Charter bis Abschluss durchläuft |
| **3 Präsentation** – gebaut | Skill 12 mit vier Formaten | Folien haben Aussagetitel, bearbeitbare Diagramme, und alle Zahlen stimmen mit dem Projektstand überein |
| **4a Zertifizierung Green Belt** – gebaut | Skill 13: 73 eigene Wissensfragen, 21 Rechenaufgaben mit wechselnden Zahlen, Lernstand, Dossierprüfung | Alle Kursthemen zugeordnet; Dossierprüfung nach ESSC-D-Kategorien findet die Fehler im Übungsprojekt |
| **4b Zertifizierung Black Belt** | Versuchsplanung (DoE) und Fragen auf Stufe Black Belt | Referenzwerte für DoE stimmen; Themen zugeordnet |
| **5 Master Black Belt** | Skills 14 und 15 | Portfolio aus mehreren Projekten und Coachingnachweise auswertbar |

Das echte Projekt läuft ab Etappe 2a mit. Liegt der Prüfungstag früh, wird der Lernteil aus Etappe 4 vorgezogen. Skill 8 (Lean) kommt früher als zuerst geplant, weil Wertstrom, 7 Verschwendungsarten, 5S, Poka Yoke, TPM, SMED, One-Piece-Flow und Kanban zum Green-Belt-Kurs gehören [32].

### Kursthemen Green Belt bei inspire und Skills

| Kursthema [32] | Skill |
|---|---|
| Lean Management, Six Sigma, DMAIC, Aufgabenverteilung | 1, 13 |
| Kundenanforderungen | 3 |
| Prozesse erheben und visualisieren (Wertstrom) | 3, 8 |
| Kennzahlen, Datensammlung und -darstellung | 4, 11 |
| 7 Verschwendungsarten, Ursache-Wirkungs-Analyse | 5, 8 |
| Prozessfähigkeit, statistische Prozesskontrolle | 9, 7 |
| 5S, Poka Yoke, TPM, SMED, One-Piece-Flow, Kanban | 8, 6 |
| Projekt- und Change Management | 1, 3 |

## 7. Zertifizierungsweg

| Schritt | Nachweis bei inspire | Hilfe aus dem Repo |
|---|---|---|
| 1 Green | Prüfung und 1 Projekt [32] | DMAIC-Weg, Projektdossier, Übungsfragen |
| 2 Black | Prüfung und 2 Projekte [33] | vertiefte Statistik, MSA, DoE, FMEA, QFD, Gate-Reviews |
| 3 Master Black | Prüfung und 10 betreute Green- oder Black-Belt-Projekte [34] | Portfolio und Coachingprotokolle **ab dem ersten betreuten Projekt** |

ASQ ist eine Ergänzung, falls ein international bekannter Nachweis wichtig wird. Für den ASQ Black Belt können dieselben Projekte zählen, wenn sie die ASQ-Bedingungen erfüllen [2].

**Vor dem Projektstart bei inspire klären**, weil es nicht veröffentlicht ist: Frist für das Projekt, Umfang und Form der Arbeit, Bewertungskriterien, Abnahme mit oder ohne Präsentation, erlaubte Unterlagen in der Prüfung, Umgang mit vertraulichen Daten und Regeln zum Einsatz von KI.

## 8. Risiken

| Risiko | Umgang |
|---|---|
| Falsche Statistik wirkt glaubwürdig | Referenztests, Voraussetzungen werden mit ausgegeben |
| Skills liefern schöne Dokumente statt Verbesserung | Gate-Review prüft Wirkung, nicht Vollständigkeit |
| Zu viele Skills, falscher wird gewählt | Einstieg über `lss-projekt`, Auslösung wird getestet |
| Zertifizierungsregeln ändern sich | Quelle und Prüfdatum je Angabe, Kontrolle vor jeder Anmeldung |

## 9. Entscheide

| Frage | Stand |
|---|---|
| Zielzertifizierer | entschieden: inspire, beginnend mit Green Belt |
| Echtes Projekt für den Pilot | vorhanden; Eckdaten folgen im Define |
| Ablage des echten Projekts | **offen.** Vorschlag: privates Repo für `projekte/`, dieses Repo nur für die Werkzeuge |
