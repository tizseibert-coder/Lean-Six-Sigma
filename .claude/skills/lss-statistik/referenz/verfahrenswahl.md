# Verfahrenswahl

Inhalt: [Datentyp](#datentyp) · [Regelkarte](#regelkarte) · [Gruppen vergleichen](#gruppen-vergleichen) · [Fähigkeit](#fähigkeit) · [Messsystem](#messsystem) · [Fallzahl](#fallzahl)

## Datentyp

- **Messwert** (Zeit, Mass, Temperatur): meist mehr Aussage je Datenpunkt. Wenn möglich messen statt nur gut/schlecht erfassen.
- **Fehlerhafte Einheit** (Teil ist gut oder schlecht): p oder np.
- **Fehler** (ein Teil kann mehrere haben): c oder u.

## Regelkarte

| Daten | Karte |
|---|---|
| ein Wert je Zeitpunkt | I-MR |
| Untergruppen mit 2 bis 8 Werten | X̄-R |
| Untergruppen ab 9 Werten | X̄-S |
| fehlerhafte Einheiten, Menge schwankt | p |
| fehlerhafte Einheiten, Menge konstant | np |
| Fehler, Fläche oder Menge konstant | c |
| Fehler, Menge schwankt | u |

- **Untergruppen** müssen Teile enthalten, die unter gleichen Bedingungen entstanden sind. Teile verschiedener Maschinen gehören nicht in dieselbe Untergruppe.
- **Sehr grosse Mengen je Punkt:** Bei p und u werden die Grenzen unrealistisch eng. Das Programm wechselt bei Überdispersion zur Laney-Karte (p′, u′) und meldet es.
- **Seltene Ereignisse** (im Mittel unter 5 je Punkt): Zeitraum je Punkt verlängern oder die Zeit zwischen Ereignissen aufzeichnen.
- **Standardregeln** sind 1 (Punkt ausserhalb) und 2 (9 auf einer Seite). In unserer Simulation mit 50 stabilen Einzelwerten geben sie in rund 16 % der Fälle Fehlalarm, mit Regel 3 in rund 24 %. Weitere Regeln nur mit Grund zuschalten, und zwar vor dem Blick auf die Daten.
- **Phasen** nur dort trennen, wo eine bekannte Änderung stattfand. Phasen nicht nachträglich nach dem Aussehen der Kurve wählen.

## Gruppen vergleichen

| Lage | Verfahren im Programm |
|---|---|
| 2 unabhängige Gruppen | Welch-t-Test, dazu Rangtest als Gegenprobe |
| 1 Gruppe gegen einen Sollwert | t-Test für eine Stichprobe |
| 2 Messungen am selben Teil | gepaarter t-Test |
| 3 und mehr Gruppen | ANOVA mit Tukey; bei ungleicher Streuung Welch-ANOVA mit Holm |
| 2 Anteile | 2-Anteile-Test, bei wenigen Ereignissen Fisher |
| Kategorie gegen Kategorie | Chi-Quadrat mit Cramérs V |

- Der Welch-Test verlangt keine gleiche Streuung. Ein vorgeschalteter Varianztest ist unnötig.
- Bei kleinen, schiefen Stichproben zählt der Rangtest mehr. Widersprechen sich beide, Daten zeigen statt das passendere Ergebnis wählen.
- Zeitlich geordnete Daten zuerst auf die Regelkarte. Ein t-Test über einen Trend hinweg ist irreführend.
- Mehrere Einflüsse gleichzeitig: Regression statt vieler Einzeltests.

## Fähigkeit

1. Regelkarte ohne Signal, oder Signal untersucht und begründet.
2. Verteilung prüfen. Nicht normal heisst oft: mehrere Maschinen, Schichten oder Produkte gemischt. Zuerst trennen.
3. Cp/Cpk beschreiben die kurzfristige Streuung, Pp/Ppk die gesamte. Eine grosse Lücke zeigt Potenzial durch bessere Beherrschung.
4. Urteil am Vertrauensbereich fällen, nicht am Punktwert. Faustregel des NIST: rund 50 unabhängige Werte.

## Messsystem

- **Typ 1** zuerst: ein Referenzteil, 25 bis 50 Wiederholungen.
- **Gage R&R:** üblich 10 Teile, 3 Prüfer, 2 bis 3 Wiederholungen, zufällige Reihenfolge, Prüfer kennen die früheren Werte nicht. Teile müssen die echte Prozessstreuung abdecken.
- **Attributiv:** mindestens 30 Teile, gut und schlecht gemischt, mit Grenzfällen.
- **Zeitmessung von Abläufen:** Mehrere Personen werten dieselben Videos aus. Das ergibt eine gekreuzte Studie, in der das Video das Teil ist.
- **Systemdaten:** Statt Gage R&R eine Stichprobe von Einträgen gegen die Wirklichkeit prüfen und die Trefferquote mit Bereich angeben.

## Fallzahl

- `--unterschied` ist der kleinste Unterschied, der eine Entscheidung ändern würde, nicht der erhoffte.
- `--s` aus dem Ausgangswert nehmen, nicht raten.
- Orientierung bei 80 % Trennschärfe: Unterschied so gross wie eine Standardabweichung 17 je Gruppe, halb so gross 64, ein Viertel 253.
- Ist die Zahl nicht erreichbar: grösseren Unterschied wählen, Streuung senken oder offen sagen, dass der Nachweis nicht möglich ist.
