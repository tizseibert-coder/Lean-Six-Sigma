---
name: lss-analyze
description: Erarbeitet die Analyze-Phase eines Lean-Six-Sigma-Projekts, sammelt mögliche Ursachen, macht daraus prüfbare Hypothesen, plant den Nachweis und trennt bestätigte von vermuteten Ursachen. Wird verwendet, wenn Ursachen gesucht, ein Ishikawa oder 5-Why erstellt oder Vermutungen des Teams mit Daten geprüft werden sollen, und bei Fragen, ob eine Hypothese bestätigt oder verworfen ist, zum Beispiel nach einem p-Wert.
---

# Analyze: Was verursacht das Problem nachweislich?

Ergebnis: Liste `hypothesen` in `projekt.yaml` mit Status und Beleg.

## Ablauf

1. **Eingrenzen:** Wo und wann tritt das Problem auf, wo nicht? Pareto, Vergleich nach Schicht, Produkt, Maschine.
2. **Ursachen sammeln** mit dem Team, das im Prozess arbeitet. Ishikawa (Skill `lss-diagramme`) und 5-Why. Eigene Vorschläge als «Vorschlag, vom Team zu prüfen» kennzeichnen.
3. **Hypothesen formulieren:** *Wenn [X] die Ursache ist, dann sehen wir [erwartetes Muster] in [Daten].* Was sich nicht widerlegen lässt, ist keine Hypothese.
4. **Auswählen:** Höchstens etwa fünf, nach vermuteter Wirkung und Beeinflussbarkeit. Die Übrigen als offen führen.
5. **Prüfplan vor dem Rechnen:** Verfahren, Fallzahl, welcher Unterschied wichtig wäre.
6. **Prüfen** mit Skill `lss-statistik`. Alle Tests gemeinsam mit `holm` korrigieren.
7. **Status setzen:** `bestaetigt`, `verworfen` oder `offen`, immer mit Beleg.
8. Prüfen: `python -m lss projekt pruefen ORDNER --phase analyze`.

## Wann gilt eine Ursache als bestätigt?

Stufe 1 genügt **nicht**. Verlangt ist Stufe 2 oder 3, dazu eine plausible Erklärung.

| Stufe | Beleg |
|---|---|
| 1 Hinweis | Meinung, Erfahrung, Zusammenhang in vorhandenen Daten |
| 2 Prozessnachweis | Ursache vor Ort beobachtet **und** Zeit oder Menge ihres Beitrags gemessen, oder Zusammenhang nach Ausschluss anderer Einflüsse |
| 3 Versuch | Ursache gezielt verändert, Wirkung verschwindet oder tritt wieder auf |

**Störgrössen fragen:** Könnte etwas Drittes beides erklären? Nachtschicht langsamer kann heissen: andere Produkte, nicht andere Menschen.

## 5-Why

- Jede Antwort muss beobachtbar sein. Auf «Warum?» folgt «Woher wissen wir das?»
- Bei mehreren Antworten verzweigen.
- Aufhören, wo der Prozess geändert werden kann. «Mitarbeiter war unachtsam» ist nie das Ende: Warum lässt der Prozess den Fehler zu?

## Wie viel erklärt es?

Am Ende zeigen, welchen Anteil des Abstands zum Ziel die bestätigten Ursachen erklären. Reicht das nicht für das Ziel, weitersuchen oder das Ziel mit dem Sponsor besprechen.

## Typische Fehler

- Die Lieblingsursache testen und nach dem ersten Treffer aufhören.
- Nur erfolgreiche Tests berichten.
- «Nicht signifikant» als «keine Ursache» buchen, obwohl die Stichprobe zu klein war. Status bleibt `offen`.
- Offensichtliches testen. Was man vor Ort sehen und messen kann, braucht keinen p-Wert.
