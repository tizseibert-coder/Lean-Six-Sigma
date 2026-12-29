# Foliendatei

Die Datei liegt unter `projekte/NAME/praesentationen/`. Pfade gelten ab dem Projektordner.

```yaml
format: gate            # gate, abschluss, zertifizierung oder a3
phase: measure          # nur bei gate
dauer: 15               # Redezeit in Minuten, freiwillig: prüft Folienzahl und Sprechnotizen
titel: "Aussage des Vortrags"
untertitel: "Lenkungsausschuss, 14. März 2027"
design: {dunkel: "10263A", akzent: "257DE0", schrift: Arial}   # freiwillig, Farben der Firma
kennzeichnung: false    # freiwillig, nur Übungsprojekte: kein Hinweis «künstliche Daten» auf den Folien
quellen: [daten/notiz.md]   # weitere Textdateien für den Zahlenabgleich; auswertungen/*.md zählt immer
folien: [...]
```

Jede Folie: `art`, `titel`, dazu freiwillig `phase` (Leiste oben), `merksatz` (Leiste «Zum Mitnehmen» unten, ein kurzer Satz), `notiz` (Sprechnotiz) und `anhang: true`.

## Arten

| Art | Felder | Wofür |
|---|---|---|
| `phase` | nur `phase: define` | für lange Präsentationen: Deckblatt am Anfang einer Phase, Name und Frage setzt das Programm |
| `mitnehmen` | `gemacht` (2 bis 4 Punkte), `merksatz` | für lange Präsentationen: Schluss einer Phase: was gemacht wurde, was man sich merken soll; die nächste Frage setzt das Programm |
| `charter` | `version`, `problem`, `auftrag`, `kpi: [{titel, frage, beispiel, ziel}]` (1 oder 2), `neben`, `zusammenhang`, `team` und `zeitplan` als Liste von `[Begriff, Inhalt]` | Projektauftrag auf einen Blick, v1.0 vor und v2.0 nach der Kundenstimme |
| `kennzahlen` | `werte: [{zahl, text, stark}]` (1 bis 4), `text` | Ergebnis, Ausgangslage |
| `karten` | `karten: [{titel, text}]` (2 bis 6), `text` auch als Liste | Messsystem, Absicherung, Lehren |
| `tabelle` | `tabelle: {kopf, zeilen, anteile}` | Auftrag, SIPOC, Betroffene, Risiken, Lösungen |
| `ursachen` | `nur: [H1, H2]` freiwillig | Hypothesen mit Status und `befund` aus `projekt.yaml` |
| `diagramm` | `diagramm: {...}`, `punkte: [...]` | Beleg mit Deutung; ohne `punkte` volle Breite |
| `diagramm` | `diagramme: [{titel, ...}, {titel, ...}]` | zwei Diagramme nebeneinander, je mit eigener Aussage |
| `phasen` | `schritte: {define: ..., control: ...}` | Weg durch DMAIC, Gate-Daten kommen aus dem Projektstand |
| `nutzen` | `text` freiwillig | Erwarteter und bestätigter Nutzen aus `projekt.yaml` |
| `entscheid` | `antrag`, `punkte: [{was, wer, bis}]`, `folgen` | Schluss jedes Gates |

## Diagramme

```yaml
diagramm:
  art: regelkarte
  datei: daten/ruestzeit.csv
  wert: Ruestzeit_min
  phase: Phase                 # vorher/nachher, freiwillig
  einheit: min
  stuetzt: {vorher: basis, nachher: ergebnis}   # vergleicht das Mittel mit projekt.yaml; ohne Phase: stuetzt: basis
  quelle: "Rüstzeit Presse 1, März bis November 2026"
```

| Art | Felder | In PowerPoint |
|---|---|---|
| `regelkarte` | `wert`, `phase`, `zeit`, `karte` (imr, xbar, p, np, c, u), `gruppe`, `umfang` | bearbeitbar |
| `pareto` | `kategorie`, `anzahl`, `hervorheben` | bearbeitbar |
| `boxplot` | `wert`, `gruppe`; mit `gruppe: [Maschine, Schicht, Werkzeug]` stehen 2 bis 4 Merkmale nebeneinander, dazu `usg`, `osg`, `hervorheben` und `folge: {Schicht: [Früh, Spät, Nacht]}` | Bild |
| `histogramm` | `wert`, `usg`, `osg` | Bild |
| `streudiagramm` | `x`, `y` | Bild |
| `ishikawa`, `wertstrom` | nur `datei` (Vorlagen unter `vorlagen/`) | Bild |
| (keine) | `bild: auswertungen/foto.png` und `alt` | Bild |

`filter: {Phase: vorher}` beschränkt auf passende Zeilen. `quelle` ist Pflicht: Was, Zeitraum, Herkunft. Die Fallzahl ergänzt das Programm.

## Platzhalter

Jedes Feld aus `projekt.yaml`, zum Beispiel `{kennzahl.basis.wert}`, `{charter.ende}`, `{nutzen.bestaetigt_chf}`. Dazu gerechnet: `{abgeleitet.aenderung}`, `{abgeleitet.prozent}`, `{abgeleitet.zielerreichung}`. Texte mit Platzhalter oder Doppelpunkt in Anführungszeichen setzen.

## A3

Statt `folien` stehen `felder`: `{spalte: 1 oder 2, titel, text}` oder mit `diagramm`. Höchstens zwei Diagramme je Spalte. Die Höhe verteilt das Programm.
