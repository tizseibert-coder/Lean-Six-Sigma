# Analyse: Lean Six Sigma, Projekte und Zertifizierung

Stand: 28. Dezember 2026. Nummern in eckigen Klammern verweisen auf [QUELLEN.md](QUELLEN.md). Dort steht auch, welche Quelle im Original gelesen wurde und welche nur als Suchauszug vorlag. Aussagen mit **(F)** sind gängiges Fachwissen ohne eigens geprüften Beleg.

## 1. Das Wichtigste

1. **Eine Zertifizierung ohne Projekt ist möglich, aber sie belegt nur Wissen.** IASSC prüft nur per Examen [8]. ASQ verlangt ab Black Belt ein abgeschlossenes Projekt mit unterschriebener Bestätigung [1, 2]. ESSC-D verlangt schon beim Green Belt ein abgeschlossenes Projekt [9].
2. **Der Master Black Belt lässt sich nicht abkürzen.** ASQ verlangt 5 Jahre in der Rolle oder 10 Black-Belt-Projekte [7], ESSC-D unter anderem 5 bis zur Zertifizierung gecoachte Projekte [10]. Das Repo kann den Nachweis vorbereiten, aber nicht ersetzen.
3. **Projekte scheitern vor allem an Führung und Menschen.** An der Spitze stehen Widerstand gegen Veränderung und fehlende Unterstützung der Leitung [14], dazu Kommunikation, Ausbildung und knappe Ressourcen [13]. Ein Repo, das nur Statistik kann, löst das falsche Problem.
4. **Statistik muss gerechnet und getestet werden.** Ein Sprachmodell darf Kennzahlen nicht schätzen. Jede Zahl kommt aus einem Skript, das gegen Referenzwerte geprüft ist.
5. **Ein gutes Projektdossier reicht für mehrere Zwecke.** Wer DMAIC sauber dokumentiert, hat das Material für Lenkungsausschuss, Abschlusspräsentation und Zertifizierung bereits beisammen.

## 2. Methode

### 2.1 Was Lean Six Sigma ausmacht

Lean verkürzt Durchlaufzeiten und entfernt Verschwendung. Six Sigma senkt Streuung und Fehler mit Daten. Die Werkzeuge von Six Sigma sind grösstenteils älter als der Name. Neu ist laut Schroeder et al. die Organisation darum herum: Spezialisten, eine feste Methode und Kennzahlen, die an strategische Ziele gebunden sind [15].

Zur Wirkung: Swink und Jacobs verglichen 200 Unternehmen, die Six Sigma einführten, mit ähnlichen Firmen. Sie fanden eine deutlich positive Wirkung auf die Gesamtkapitalrendite (ROA) und eine kleine auf das Umsatzwachstum [16]. Das ist ein Durchschnitt über Unternehmen und sagt nichts über den Erfolg eines einzelnen Projekts.

### 2.2 Welcher Weg für welches Problem (F)

| Lage | Weg |
|---|---|
| Ursache und Lösung bekannt | Einfach umsetzen, kein Belt-Projekt |
| Ursache schnell vor Ort sichtbar | A3 / PDCA oder Kaizen-Workshop |
| Wartezeit, Bestände, Übergaben | Lean-Schwerpunkt: Wertstrom, Fluss, Pull, SMED, 5S |
| Streuung oder Fehler, Ursache unbekannt | DMAIC |
| Prozess oder Produkt gibt es noch nicht | DMADV / Design for Six Sigma |

Die erste Zeile ist die wichtigste. Projekte mit bereits feststehender Lösung taugen auch nicht für die Zertifizierung, weil die Analyse nachträglich konstruiert wäre.

### 2.3 DMAIC mit Ergebnis je Phase (F)

| Phase | Leitfrage | Muss vorliegen | Typischer Fehler |
|---|---|---|---|
| **Define** | Welches Problem, für wen, wie viel wert? | Charter, SIPOC, Kundenanforderung (VOC → CTQ), Stakeholder, Nutzenschätzung | Lösung steht im Problemtext; Umfang zu gross |
| **Measure** | Wie gut ist der Prozess heute wirklich? | Operationale Definition, Datenplan, Messsystemanalyse, Ausgangswert mit Regelkarte | Daten verwendet, ohne das Messsystem zu prüfen |
| **Analyze** | Was verursacht das Problem nachweislich? | Hypothesenliste, Prüfung je Hypothese, bestätigte und verworfene Ursachen | Ishikawa-Diagramm gilt als Beweis |
| **Improve** | Welche Lösung wirkt, und mit welchem Risiko? | Lösungsauswahl, FMEA, Pilot, Vergleich vorher/nachher | Umsetzung ohne Pilot |
| **Control** | Bleibt es so, auch ohne das Projektteam? | Kontrollplan, Regelkarte, Reaktionsplan, Übergabe an Prozesseigner, bestätigter Nutzen | Abschluss, bevor die Wirkung stabil ist |

DMAIC ist eine allgemeine Problemlösemethode. De Mast und Lokkerbol haben sie an der Problemlöseforschung gemessen und dabei auch gefragt, wie weit eine allgemeine Methode ohne Fachwissen trägt [17]. Für uns folgt daraus: Die Skills müssen das Prozesswissen beim Team abholen und dürfen es nicht erfinden.

## 3. Statistik

### 3.1 Feste Reihenfolge

Diese Reihenfolge wird im Statistik-Skill erzwungen:

1. **Messsystem prüfen.** Taugt die Messung nicht, ist alles Weitere wertlos.
2. **Verlauf zeichnen und Stabilität prüfen.** Eine Regelkarte kommt vor jeder Fähigkeitskennzahl [18, 19].
3. **Verteilung ansehen.** Die üblichen Fähigkeitsindizes setzen Normalverteilung voraus; für andere Verteilungen gibt es Alternativen [18].
4. **Fähigkeit berechnen**, immer mit Vertrauensbereich.
5. **Hypothesen prüfen**, mit vorher festgelegter Fallzahl.
6. **Wirkung nachweisen**: Effektgrösse, Vertrauensbereich und Regelkarte über die Änderung hinweg.

### 3.2 Wahl des Verfahrens (F)

| Frage | Daten | Verfahren | Alternative |
|---|---|---|---|
| Ist der Prozess stabil? | Einzelwerte | I-MR-Karte | |
| | Untergruppen | X̄-R / X̄-S | |
| | Anteil fehlerhafter Teile | p / np | Laney p′ bei Überdispersion |
| | Anzahl Fehler | c / u | Laney u′ |
| Unterscheiden sich 2 Gruppen? | messbar | t-Test nach Welch | Mann-Whitney |
| | vorher/nachher am selben Teil | gepaarter t-Test | Wilcoxon |
| | Anteile | 2-Anteile-Test | Fisher exakt |
| Unterscheiden sich 3 oder mehr? | messbar | ANOVA + Tukey | Welch-ANOVA, Kruskal-Wallis |
| | kategorial | Chi-Quadrat | Fisher exakt |
| Ist die Streuung verschieden? | messbar | Levene | |
| Wie hängt Y von X ab? | messbar | Regression mit Residuenprüfung | |
| | Ja/Nein | Logistische Regression | |
| Welche Einstellungen wirken zusammen? | steuerbar | Versuchsplan (DoE) | |
| Misst das Messsystem gut genug? | messbar | Gage R&R | |
| | Beurteilung | Attributive MSA, Kappa | |

### 3.3 Sechs Fallen, die der Skill abfangen muss

**Cpk aus kleinen Stichproben.** Ein gemessener Cpk von 1.33 bedeutet bei n = 30 ein 95-%-Intervall von etwa 0.97 bis 1.69. Der Prozess kann also gut oder ungenügend sein. Bei n = 100 sind es 1.13 bis 1.53, bei n = 300 noch 1.22 bis 1.44. *(Eigene Rechnung mit der üblichen Normalnäherung; NIST nennt als Faustregel rund 50 unabhängige Werte, damit die Indizes brauchbar sind [18].)*

**Zu wenig Daten für den Nachweis.** Für 80 % Trennschärfe bei α = 5 % braucht es je Gruppe *(eigene Rechnung)*:

| Nachzuweisender Unterschied | Fälle je Gruppe |
|---|---|
| Mittelwert um 1 Standardabweichung | 17 |
| Mittelwert um 0.5 Standardabweichungen | 64 |
| Mittelwert um 0.25 Standardabweichungen | 253 |
| Fehleranteil 10 % → 5 % | 435 |
| Fehleranteil 5 % → 3 % | 1506 |

Wo immer möglich, wird deshalb eine Messgrösse statt gut/schlecht erfasst.

**p-Wert als Beweis.** Die American Statistical Association hält fest, dass ein p-Wert weder die Wahrscheinlichkeit der Hypothese noch die Grösse eines Effekts misst und Entscheide nicht allein darauf beruhen sollen [20]. Wir berichten darum immer Effektgrösse und Vertrauensbereich.

**Viele Tests, ein Zufallstreffer.** Bei 20 unabhängigen Tests ohne echten Effekt liegt die Chance auf mindestens einen Treffer bei α = 5 % bei 64 %. Der Skill zählt die Tests und korrigiert.

**Grenzwerte der Messsystemanalyse.** Üblich sind unter 10 % gut, 10–30 % bedingt, über 30 % ungenügend, dazu mindestens 5 unterscheidbare Klassen (ndc) [21]. Wheeler kritisiert, dass diese Prozente nicht wie Anteile addierbar sind [21]. Tatsächlich entsprechen 30 % der Streuung nur 9 % der Varianz, und die ndc-Regel verlangt rechnerisch höchstens etwa 27 %. Der Skill zeigt die Standardwerte, weil Prüfer sie erwarten, und nennt den Widerspruch.

**Sigma-Niveau und 1.5-Sigma-Verschiebung.** Die bekannten 3.4 Fehler pro Million gelten nur mit einer angenommenen Verschiebung um 1.5 Sigma. Ohne sie wären es etwa 0.002 pro Million. Die Annahme ist fachlich umstritten [22]. Der Skill gibt deshalb zuerst DPMO oder Fehleranteil aus und nennt beim Sigma-Niveau immer, ob mit oder ohne Verschiebung gerechnet wurde.

## 4. Zertifizierungen

Es gibt keine einheitliche, weltweit verbindliche Zertifizierung. ISO 18404:2015 beschreibt Kompetenzen für Green, Black und Master Black Belt, wurde 2025 bestätigt und wird überarbeitet. Yellow Belt ist bisher nicht enthalten, aber für die Überarbeitung vorgeschlagen [11, 12].

### 4.1 Anforderungen je Stufe

ASQ-, ESSC-D- und IASSC-Angaben sind an den Originalen geprüft (28. Dezember 2026).

| Stufe | ASQ (international) | ESSC-D (deutschsprachig) | IASSC |
|---|---|---|---|
| **Yellow** | Keine Voraussetzungen. 90 Fragen (80 gewertet), 2 h 18 min [5] | Keine Richtlinie | Nicht geprüft |
| **Green** | 3 Jahre bezahlte Vollzeitarbeit im Fachgebiet, **kein** Projekt. 110 Fragen (100 gewertet), 4 h 18 min. Gilt lebenslang [3] | Mind. 8 Trainingstage, mind. 1 abgeschlossenes Projekt, **6 von 8** Werkzeugkategorien [9] | Nicht geprüft |
| **Black** | 2 Projekte mit unterschriebener Bestätigung, **oder** 1 Projekt mit Bestätigung und 3 Jahre Erfahrung. 165 Fragen (150 gewertet), 4 h 18 min. Erneuerung alle 3 Jahre [1, 2] | Mind. 18 Trainingstage, mind. 1 abgeschlossenes Projekt, **8 von 10** Werkzeugkategorien, bewertet durch einen Master Black Belt [9] | Keine Voraussetzung, kein Projekt. 150 Fragen, 4 h, ohne Unterlagen, 70 % zum Bestehen [8] |
| **Master Black** | Gültiger ASQ Black Belt und Portfolio mit 5 Jahren in der Rolle **oder** 10 Black-Belt-Projekten. Danach 110 Fragen und ein praktischer Teil, zusammen 5 h 18 min [7] | Anerkannter Black Belt, mind. 1 Jahr Projekterfahrung als Black Belt, **5 Projekte bis zur Zertifizierung gecoacht**, mind. 1 ganzes Training verantwortlich gehalten, weitere eigene Projekte, etwa dreistündige Prüfung [10] | Keine Angabe gefunden |

Für den White Belt wurde bei keiner der drei Stellen eine Zertifizierung gefunden. Alle ASQ-Prüfungen erlauben gebundene Unterlagen [4].

**Six Sigma plus Lean.** ESSC-D führt dafür eigene Richtlinien. Der Black Belt braucht mindestens 20 Trainingstage und zusätzlich zu den 8 von 10 Kategorien **2 von 3 Lean-Kategorien**: Wertstrom, Verschwendung, Ordnung und Sauberkeit [9]. Weil inspire keine Bewertungskriterien veröffentlicht, dient diese Richtlinie als Qualitätsmassstab für unsere Projektarbeiten.

**Die zehn ESSC-D-Kategorien für Black Belts [9]:** DMAIC vollständig durchlaufen, Prozessdarstellung (SIPOC, Flussdiagramm), Ursache-Wirkung, Kennzahlen, Messsystemanalyse, Risikobetrachtung (FMEA), statistische Tests, Versuchsplanung oder Multi-Vari-Studie, Auswertung mehrfaktorieller Versuche, Regel- und Kontrollstrategie. Beim Green Belt entfallen die beiden Versuchskategorien.

**inspire Academy (Zürich).** Hier zählen auf jeder Stufe Prüfung **und** Projekte, abgenommen durch inspire. Angaben im Original geprüft am 29. Dezember 2026:

| Stufe | Kurs | Nachweis | Voraussetzung |
|---|---|---|---|
| **Green** [32] | 5 Tage und Prüfungstag | Prüfung (Multiple Choice) und **1 Projekt** | keine |
| **Black** [33] | 10 Tage und Prüfungstag | Prüfung und **2 Projekte** | Green-Belt-Training |
| **Master Black** [34] | 6 Tage | Prüfung und **10 betreute Green- oder Black-Belt-Projekte**, dem Prüfungskomitee dargelegt und in der Diskussion erklärt | Black-Belt-Training |

- Projektbetreuung und Zertifizierung werden bei Green und Black Belt zusätzlich verrechnet [32, 33].
- Nicht veröffentlicht sind: Fristen, Bewertungskriterien, Umfang der Projektarbeit, Bestehensgrenze und erlaubte Unterlagen.
- Die Kursdauer liegt unter den Mindesttagen von ESSC-D (Green 5 statt 8, Black 10 statt 18). Ein Abschluss bei inspire erfüllt die ESSC-D-Bedingungen deshalb nicht automatisch.

**Übrige Schweiz:** SAQ führt Green und Black Belt im Zertifizierungsbereich; die Zulassungsbedingungen liessen sich nicht klären [23]. TÜV SÜD Schweiz verlangt laut Suchauszug für den Master Black Belt 2 Jahre Black-Belt-Erfahrung und 3 abgeschlossene Black-Belt-Projekte [24].

### 4.2 Was ASQ prüft

Gewertete Fragen je Themenblock [1, 3, 7]:

| Green Belt (100) | Black Belt (150) | Master Black Belt (100) |
|---|---|---|
| Überblick und Organisation 11 | Unternehmensweite Planung 12 | Unternehmensweite Planung 20 |
| Define 20 | Prozessmanagement und Kennzahlen 12 | Organisatorische Fähigkeiten 20 |
| Measure 20 | Teamführung 15 | Projektportfolio 15 |
| Analyze 18 | Define 20 | Schulung 10 |
| Improve 16 | Measure 25 | Coaching und Mentoring 10 |
| Control 15 | Analyze 22 | Fortgeschrittene Datenanalyse 25 |
| | Improve 21, Control 17, DFSS 6 | |

Beim Master Black Belt betreffen also **75 von 100 Fragen Führung, Portfolio, Schulung und Coaching** und nur 25 die Datenanalyse.

### 4.3 Was eine Zertifizierungsarbeit überzeugend macht

**ESSC-D** bewertet zweifach. Der Auftraggeber beurteilt unter anderem, ob messbare Ergebnisse erreicht wurden und ob Wissen geteilt wird. Ein Master Black Belt beurteilt, ob die Werkzeuge fachlich richtig angewendet sind [9].

**ASQ** will beim Black Belt den passenden Werkzeugeinsatz, einen Leistungssprung und einen echten finanziellen Nutzen sehen [2]. Die **Haufe Akademie** verlangt beim Green Belt nach ESSC-D-Kriterien messbare Verbesserung, finanziellen Nutzen, dokumentierte DMAIC-Phasen und eine Präsentation von 20 bis 30 Seiten [25].

Daraus leiten wir die Selbstprüfung ab **(F)**:

- **Roter Faden:** Jede Lösung geht auf eine bestätigte Ursache zurück, jede Ursache auf Daten, und die Zielgrösse bleibt von Charter bis Abschluss dieselbe.
- **Werkzeuge mit Grund:** Lieber acht nötige als dreissig pflichtschuldige Werkzeuge.
- **Verworfene Hypothesen zeigen:** Das belegt eine echte Analyse.
- **Nutzen bestätigt:** Finanzabteilung oder Sponsor hat unterschrieben; harte und weiche Einsparungen sind getrennt.
- **Eigenanteil klar:** Was hat die Kandidatin oder der Kandidat selbst getan, was das Team?
- **Nachhaltigkeit belegt:** Daten nach der Übergabe, nicht nur aus dem Pilot.

### 4.4 Was je Stufe dazukommt (F)

| Stufe | Rolle | Zusätzliches Können |
|---|---|---|
| Yellow | arbeitet im Projekt mit | Begriffe, SIPOC, Datenerfassung, 7 Qualitätswerkzeuge |
| Green | leitet kleinere Projekte im eigenen Bereich | DMAIC komplett, MSA, SPC, Fähigkeit, einfache Tests |
| Black | leitet bereichsübergreifende Projekte | Mehrfachregression, DoE, nichtnormale Daten, Change Management, Coaching |
| Master Black | führt das Programm | Portfolio, Strategieanbindung, Ausbildung, Coaching von Black Belts, Methodenprüfung |

Der Schritt zum Master Black Belt ist ein Rollenwechsel vom Projektleiter zum Programmleiter. Dafür braucht es eigene Skills.

## 5. Warum Projekte scheitern und was das Repo dagegen tut

Albliwi et al. fanden in 56 Fachartikeln 34 Misserfolgsfaktoren; an der Spitze stehen Führung, Kommunikation, Ausbildung und Ressourcen [13]. Eine Pilotumfrage unter 42 Fachleuten der brasilianischen Industrie [14] ergab diese Rangfolge der Gründe (Mittelwerte):

| Grund | Wert |
|---|---|
| Widerstand gegen Veränderung | 3.27 |
| Fehlende Unterstützung der Leitung | 3.23 |
| Ungenügendes Team | 2.92 |
| Anerkennung, mangelnde Projektüberwachung | je 2.89 |
| Ungenügende Ausbildung | 2.83 |
| Teamzusammensetzung | 2.80 |
| Kommunikation | 2.79 |
| Falsche Methode oder Werkzeuge | 2.68 |
| Ausufernder Umfang | 2.56 |

Zwei Einzelbefunde sind für uns wichtig: Zu wenig Zeit für die Datenerfassung (3.21) wiegt schwerer als die falsche Werkzeugwahl. Und 17 % der Befragten meinen, dass mehr als die Hälfte der Projekte in der Control-Phase scheitert, weil Ergebnisse nicht halten. Die Umfrage ist klein, regional und beruht auf Einschätzungen.

| Risiko | Beleg | Gegenmassnahme im Repo |
|---|---|---|
| Leitung steht nicht dahinter | [13, 14] | Ohne namentlichen Sponsor und Termin für Gate-Entscheide kein Start |
| Widerstand | [14] | Stakeholder-Analyse ab Define, in jedem Gate erneuert |
| Schlechte Kommunikation | [13] | Einseitiger Statusbericht aus dem Projektstand |
| Zu wenig Ausbildung oder Ressourcen | [13, 14] | Rollen und verfügbare Stunden im Charter; Erklärungen auf der Stufe des Nutzers |
| Projekt dauert zu lange | [26, 27] | Umfangsprüfung im Charter, Ampel für Termine |
| Ergebnis hält nicht | [14] | Abschluss erst mit Regelkarte nach der Übergabe und Nachkontrolle |
| Zu wenig Zeit für Daten | [14] | Erfassungsaufwand im Datenplan beziffern und vom Sponsor freigeben lassen |
| Falsches Projekt gewählt | (F) | Auswahlraster mit Ausschlusskriterien |
| Nutzen bleibt behauptet | (F) | Berechnungsweg im Define festlegen, Bestätigung im Control |

Zur Dauer: In einem niederländischen Bauunternehmen dauerten 62 Projekte im Schnitt rund ein Jahr [26]. Green-Belt-Projekte eines grossen Herstellers dauerten deutlich länger als geplant [27]. Pläne mit vier bis sechs Monaten sollten daher mit einem engen Umfang begründet sein.

## 6. Präsentation und Visualisierung

**Aussage als Titel, Beleg als Bild.** In Studien der Penn State verstanden und behielten Studierende Inhalte besser, wenn der Folientitel eine ganze Aussage war und darunter ein sichtbarer Beleg stand [28]. Statt «Analyse Rüstzeit» also «Werkzeugsuche verursacht 41 % der Rüstzeit» *(erfundenes Beispiel)*.

**Einheitliche Notation.** ISO 24896:2026 regelt neu die Notation für Geschäftsberichte und beruht auf den IBCS-Regeln [29]. Im deutschsprachigen Controlling ist das ein guter Standard für Kennzahlenfolien.

**Regeln für Diagramme (F):** Zeitverlauf vor Mittelwertbalken. Eine Regelkarte über den Eingriff hinweg ist der stärkste Vorher-nachher-Beleg. Balkenachsen beginnen bei null. Spezifikationsgrenzen und Regelgrenzen werden klar unterschieden. Fallzahl, Zeitraum und Quelle stehen immer dabei.

**Vier Formate decken den Bedarf ab (F):**

| Format | Publikum | Umfang |
|---|---|---|
| A3 / Einseiter | Sponsor, Team, Werkstatt | 1 Seite |
| Gate-Review | Lenkungsausschuss | 5–8 Folien, endet mit einem Entscheidantrag |
| Abschlusspräsentation | Geschäftsleitung | 8–12 Folien, Ergebnis zuerst |
| Zertifizierungsdossier | Prüfer | 20–30 Seiten, vollständiger DMAIC-Weg |

## 7. Grenzen dieser Analyse

- Im Original geprüft sind ASQ, ESSC-D, IASSC, inspire, NIST und die Pilotumfrage [14]. ISO, TÜV SÜD und die ASQ-FAQ zu Projekten lehnten automatische Abrufe ab. Diese und die übrigen mit **S** oder **D** markierten Quellen lagen nur als Auszug vor.
- Vor einer Anmeldung sind die Bedingungen beim Anbieter nochmals zu prüfen.
- Gebühren sind bewusst nicht als Planungsgrösse aufgeführt.
- Zum konkreten Nutzen einzelner Zertifikate auf dem Schweizer Arbeitsmarkt wurde nicht recherchiert.
