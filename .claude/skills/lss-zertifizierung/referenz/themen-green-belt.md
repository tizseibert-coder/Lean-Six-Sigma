# Themen Green Belt

Lernziele in eigenen Worten, geordnet wie `python -m lss lernen themen`. Grundlage sind die veröffentlichten Kursinhalte von inspire (`docs/QUELLEN.md` [32]) und das Fachwissen aus `docs/ANALYSE.md`.

| Thema | Du kannst es, wenn du … | Häufiger Irrtum |
|---|---|---|
| grundlagen | erklärst, wann DMAIC passt, wann PDCA oder eine Sofortmassnahme, und was jede Phase liefert | Jedes Problem braucht ein DMAIC-Projekt |
| define | aus einer Kundenaussage eine messbare Anforderung machst und einen Auftrag ohne Lösung schreibst | Die Lösung steht schon im Problem |
| prozesskennzahlen | Takt, Zykluszeit, Durchlaufzeit und Bestand unterscheidest und Little anwendest | Taktzeit ist die Zeit des langsamsten Schritts |
| beschreibend | Mittelwert oder Median begründet wählst und zuerst die Zeitreihe ansiehst | Ein Histogramm zeigt Trends |
| messen | Definition, Stichprobe und Messsystem prüfst, bevor du rechnest | Kalibriert heisst messfähig |
| regelkarten | die Karte wählst, Signale deutest und weisst, wer reagiert | Eingriffsgrenzen sind Toleranzen |
| faehigkeit | Cp, Cpk, Ppk, DPMO und DPPM rechnest und Stabilität voraussetzt | Hoher Cp heisst gute Teile |
| ursachen | Vermutung und Beleg trennst, FMEA zur Rangfolge nutzt | Was im Ishikawa steht, ist bewiesen |
| schliessend | Test und Vertrauensbereich wählst und p richtig deutest | p ist die Wahrscheinlichkeit, dass man sich irrt |
| lean | Verschwendung erkennst, Rüsten verkürzt und Standards hältst | 5S ist Aufräumen |
| fluss | Fluss vor Pull schaffst und Bestand begrenzt | Kanban repariert instabile Prozesse |
| loesungen | Lösungen aus bestätigten Ursachen ableitest, pilotierst und Menschen mitnimmst | Schulung löst das Problem |
| control | Kontrollplan mit Reaktion, Übergabe und Nachweis über Zeit lieferst | Mit der Einführung ist das Projekt fertig |

## Formeln

| Grösse | Formel | Achtung |
|---|---|---|
| Taktzeit | verfügbare Zeit ÷ Kundenbedarf | Pausen abziehen |
| Durchlaufzeit (Little) | Bestand im Prozess ÷ Ausstoss | Mittelwerte, eingeschwungener Prozess |
| Wertschöpfungsanteil (PCE) | wertschöpfende Zeit ÷ Durchlaufzeit | gleiche Einheit, Arbeitszeit |
| Personen in der Zelle | Arbeitsinhalt ÷ Taktzeit, aufrunden | |
| Effektive Maschinenzeit | Maschinenzeit + Einlegen und Entnehmen + Rüstzeit ÷ Losgrösse | |
| DPMO | Fehler ÷ (Einheiten × Möglichkeiten) × 1'000'000 | zählt Fehler |
| DPPM | fehlerhafte Einheiten ÷ Einheiten × 1'000'000 | zählt Teile |
| Gesamtausbeute (RTY) | Produkt der Schrittausbeuten | nicht mitteln |
| Cp | Toleranzbreite ÷ 6σ | ohne Lage |
| Cpk | Abstand zur näheren Grenze ÷ 3σ | nur bei Stabilität |
| Grenzen Einzelwertkarte | Mittelwert ± 2.66 × mittlere gleitende Spannweite | |
| Vertrauensbereich Mittelwert | x̄ ± t × s ÷ √n | gilt für den Mittelwert |
| RPZ | Bedeutung × Auftreten × Entdeckung | Bedeutung geht vor |
| % Study Variation | √(Varianz Messsystem ÷ Gesamtvarianz) | nicht mit % Contribution verwechseln |

## Zwei Paare, die oft verwechselt werden

- **Messsystem:** 10 % Anteil an der **Varianz** (% Contribution) entsprechen rund 32 % der **Streuung** (% Study Variation). Zuerst fragen, welche Skala gemeint ist.
- **Sigma-Niveau:** 3.4 Fehler pro Million gelten nur mit der angenommenen Verschiebung um 1.5 Sigma. Ohne sie sind es rund 0.002.

## Minitab und dieses Repo

Lernt der Kurs mit Minitab, die Auswertung dort selbst durchführen und mit dem Repo gegenprüfen. Menüpfade der deutschen Version 17, soweit in der Anleitung des Herstellers belegt:

| Aufgabe | Minitab | Repo |
|---|---|---|
| Kennzahlen | Statistik > Statistische Standardverfahren > Deskriptive Statistik anzeigen | `python -m lss ansehen` |
| Karte für Gruppen | Statistik > Regelkarten > Regelkarten für Variablen (Teilgruppen) > X-quer/S | `python -m lss regelkarte` |
| Fähigkeit | Statistik > Qualitätswerkzeuge > Prozessfähigkeitsanalyse > Normal | `python -m lss faehigkeit` |
| Mehr als zwei Mittelwerte | Statistik > Varianzanalyse (ANOVA) > Einfache ANOVA | `python -m lss vergleich` |

Andere Pfade in Minitab nachsehen, nicht aus dem Gedächtnis angeben. Kleine Abweichungen zwischen den Programmen kommen oft von der Schätzmethode für σ.
