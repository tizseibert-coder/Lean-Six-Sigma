---
name: lss-diagramme
description: Erstellt klare Diagramme für Lean-Six-Sigma-Projekte, darunter Regelkarte, Pareto, Histogramm mit Spezifikationsgrenzen, Boxplot, Streudiagramm, Wertstrom und Ishikawa, als PNG, SVG oder PDF. Wird verwendet, wenn Projektdaten gezeigt, ein Ursache-Wirkungs-Diagramm gezeichnet oder Abbildungen für Gate-Review, A3, Bericht oder Zertifizierung gebraucht werden.
---

# Diagramme für Lean Six Sigma

Diagramme entstehen mit dem Paket `lss`, damit Zahlen und Bild zusammenpassen. Im Hauptordner des Repos ausführen. Fehlt das Paket: `pip install -e .`

## Ablauf

1. **Aussage zuerst:** Was soll man nach fünf Sekunden wissen? Dieser Satz wird der Titel.
2. **Auswertung rechnen** (Skill `lss-statistik`). Der Titel darf nur behaupten, was die Auswertung trägt.
3. **Form wählen** (Tabelle).
4. **Erzeugen** mit `--bild`, `--titel` und `--untertitel`.
5. **Bild öffnen und ansehen.** Prüfliste unten durchgehen, bei Mängeln neu erzeugen.
6. In einer Projektmappe unter `projekte/NAME/auswertungen/` ablegen und als Beleg in `projekt.yaml` eintragen.

## Form wählen

| Aussage | Form | Befehl |
|---|---|---|
| Verlauf, Stabilität, Wirkung einer Änderung | Regelkarte | `regelkarte … --phase P` |
| Wenige Gründe machen den grössten Teil aus | Pareto | `pareto D --kategorie K [--anzahl N]` |
| Verteilung gegen Spezifikation | Histogramm | `faehigkeit … --usg --osg` |
| Gruppen unterscheiden sich | Boxplot mit Einzelwerten | `vergleich D --wert W --gruppe G` |
| Zwei Messgrössen hängen zusammen | Streudiagramm | `streudiagramm D --x X --y Y` |
| Fluss, Bestände, Durchlaufzeit | Wertstrom | `wertstrom DATEI.yaml` (Skill `lss-lean`) |
| Mögliche Ursachen ordnen | Ishikawa | Python, siehe unten |

Für zwei oder drei Zahlen genügt ein Satz oder eine kleine Tabelle. Für Prozesse und Zeitachsen im Text eignet sich Mermaid.

```bash
python -m lss pareto daten.csv --kategorie Grund --bild auswertungen/pareto.png \
  --titel "Werkzeugsuche verursacht 40 Prozent der Verzögerungen" \
  --untertitel "Hauptgrund je Rüstvorgang, März bis Mai 2026, n = 80"
```

```python
from lss import diagramme as d
fig = d.ishikawa("Rüstzeit zu lang", {
    "Mensch": ["Reihenfolge verschieden", ("Einarbeitung fehlt", "verworfen")],
    "Methode": [("Werkzeug wird im Stillstand geholt", "bestaetigt")],
}, titel="Das Holen der Werkzeuge ist als Ursache bestätigt")
d.speichere(fig, "auswertungen/ishikawa.png")
```

Status `bestaetigt` nur setzen, wenn in `projekt.yaml` ein Beleg steht. Ohne Daten bleibt eine Ursache offen.

## Regeln

- **Lässt sich ein Befehl nicht ausführen,** das sagen und um Freigabe bitten. Nicht von Hand rechnen oder zeichnen: Dann fehlt die Prüfung, für die das Paket da ist.
- **Befehle einzeln aufrufen,** nicht verketten. Das erleichtert die Freigabe und die Wiederholung.
- **Titel = Aussage** als ganzer Satz, höchstens zwei Zeilen. Nicht «Pareto Rüstzeit».
- **Untertitel = Was, Zeitraum, Fallzahl, Quelle.** Fehlt eine Angabe, nachfragen. Künstliche Daten immer als solche bezeichnen.
- **Eine Aussage je Diagramm.** Zwei Aussagen ergeben zwei Diagramme.
- **Pareto:** Balken und Summenlinie stehen bereits auf derselben Prozentachse. Wird eine rechte Achse für die Summe verlangt, kurz erklären, dass sie nichts hinzufügt, und das Bild des Programms liefern. Besteht die Person darauf, umsetzen.
- **Keine zweite y-Achse, kein 3D, keine Torte, keine abgeschnittene Achse bei Balken.**
- **Farbe hat eine Bedeutung:** Blau ist das Wesentliche, Grau der Rest, Rot nur für Signale.
- **Unsicherheit zeigen:** Bei kleinen Mengen Einzelwerte, im Text den 95-%-Bereich.
- **Format:** SVG oder PDF für Druck, PNG für Folien.

## Prüfliste

- [ ] Stimmt der Titel mit dem berechneten Ergebnis überein, auch in der Richtung?
- [ ] Sind Einheit, n, Zeitraum und Quelle vorhanden?
- [ ] Überdeckt sich Text oder ist etwas abgeschnitten?
- [ ] Ist es auf einer Folie aus 3 Metern und in Schwarzweiss lesbar?
- [ ] Sind Namen von Personen und vertrauliche Angaben entfernt?
