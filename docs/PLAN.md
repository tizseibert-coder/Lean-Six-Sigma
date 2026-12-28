# Plan: Lean-Six-Sigma-Repo

Stand: 28. Dezember 2026. Grundlage: [ANALYSE.md](ANALYSE.md).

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
| ESSC-D «Six Sigma plus Lean» als Massstab für Projektarbeiten | deutschsprachig, frei zugänglich, klare Kriterien: 8 von 10 Werkzeugkategorien plus 2 von 3 Lean-Kategorien |
| Statistik in Python, getestet | nachprüfbar, kostenlos, kein Raten durch das Modell |
| Ein Projektstand als Datei, alles andere daraus erzeugt | Zahlen in Bericht und Folien können nicht auseinanderlaufen |
| Sprache Deutsch, Fachbegriffe auch englisch | Arbeit im Betrieb deutsch, ASQ- und IASSC-Unterlagen englisch |
| Eigene Skills, vorhandene nur als Vergleich | Es gibt öffentliche LSS-Skills [31], ihre Statistik ist aber ungeprüft |

## 3. Aufbau

```
.claude/skills/        die Skills (Abschnitt 4)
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

Zuerst entsteht ein schmaler, vollständiger Weg durch ein ganzes Projekt, danach die Breite.

| Etappe | Inhalt | Fertig, wenn |
|---|---|---|
| **0 Fundament** | Struktur, `projekt.yaml`, automatische Tests, offene Quellen im Original prüfen | Testlauf ist grün; die restlichen Angaben zu SAQ und TÜV sind geklärt |
| **1 Statistik** | Regelkarten, Fähigkeit, MSA, Tests, Fallzahl, Regression; Skills 9 und 11 | Ergebnisse stimmen mit NIST-Referenzdaten und veröffentlichten Beispielen überein |
| **2 Durchstich DMAIC** | Skills 1, 3–7 und 10 | Übungsprojekt läuft von Charter bis Abschluss; der Prüfer findet absichtlich eingebaute Fehler |
| **3 Präsentation** | Skill 12 mit vier Formaten | Folien haben Aussagetitel, bearbeitbare Diagramme, und alle Zahlen stimmen mit dem Projektstand überein |
| **4 Zertifizierung** | Skill 13: Yellow, Green, Black; Versuchsplanung (DoE) in Skill 6 und 9, weil sie zwei der zehn ESSC-D-Kategorien betrifft | Themen des Body of Knowledge vollständig zugeordnet; Dossierprüfung nach ESSC-D-Kategorien am Übungsprojekt erprobt |
| **5 Echtes Projekt** | Pilot mit einem realen Vorhaben, Skills 2 und 8 | Define-Gate mit echtem Sponsor durchgeführt; Rückmeldungen eingearbeitet |
| **6 Master Black Belt** | Skills 14 und 15 | Portfolio aus mehreren Projekten und Coachingnachweise auswertbar |

Etappe 5 kann mit der Projektauswahl schon nach Etappe 2 beginnen. Das ist sinnvoll, weil ein echtes Projekt Monate dauert und den Takt vorgibt.

## 7. Persönlicher Zertifizierungsweg

| Schritt | Nachweis | Hilfe aus dem Repo |
|---|---|---|
| 1 Yellow (optional) | Prüfung | Lernplan, Übungsfragen |
| 2 Green | ESSC-D: Training und ein Projekt. ASQ: 3 Berufsjahre und Prüfung | ganzer DMAIC-Weg, Dossier |
| 3 Black | ESSC-D: Training und mind. ein Projekt. ASQ: ein Projekt plus 3 Jahre, oder zwei Projekte, und Prüfung | vertiefte Statistik, DoE, Gate-Reviews |
| 4 Erfahrung | weitere Projekte, 5 gecoachte Projekte, ein selbst geleitetes Training | Portfolio und Coachingprotokolle **ab dem ersten Projekt** |
| 5 Master Black | Portfolio und Prüfung oder Prüfungsausschuss | Portfoliobericht, Prüfungsvorbereitung |

Wer schon Projekte abgeschlossen hat, sollte sie zuerst sichten. ASQ kann auch ältere Projekte anerkennen, wenn Six-Sigma-Methoden eingesetzt wurden [2].

## 8. Risiken

| Risiko | Umgang |
|---|---|
| Falsche Statistik wirkt glaubwürdig | Referenztests, Voraussetzungen werden mit ausgegeben |
| Skills liefern schöne Dokumente statt Verbesserung | Gate-Review prüft Wirkung, nicht Vollständigkeit |
| Zu viele Skills, falscher wird gewählt | Einstieg über `lss-projekt`, Auslösung wird getestet |
| Zertifizierungsregeln ändern sich | Quelle und Prüfdatum je Angabe, Kontrolle vor jeder Anmeldung |

## 9. Offene Entscheide

1. **Heutige Stufe und Zielzertifizierer?** Vorschlag: ESSC-D «Six Sigma plus Lean» für Green und Black, weil dort das Projekt zählt. ASQ zusätzlich, falls ein internationaler Nachweis wichtig ist.
2. **Gibt es ein reales Projekt für den Pilot?** Ideal sind ein messbares Problem, ein erreichbarer Sponsor und vorhandene Daten.
3. **Repo privat oder öffentlich?** Vorschlag: Werkzeuge können öffentlich bleiben, echte Projekte in ein privates Repo.
