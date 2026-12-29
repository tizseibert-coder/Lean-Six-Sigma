---
name: lss-lean
description: Unterstützt Lean-Methoden mit Wertstrom, Taktzeit und Durchlaufzeit, 7 Verschwendungsarten, 5S, SMED, Poka Yoke, TPM, One-Piece-Flow, Kanban und Kaizen-Workshop. Wird verwendet, wenn Durchlaufzeiten, Bestände, Wartezeiten oder Rüstzeiten gesenkt, ein Wertstrom gezeichnet oder ein Kaizen vorbereitet werden soll.
---

# Lean: Fluss herstellen, Verschwendung entfernen

## Ablauf

1. **Hingehen und zusehen.** Zeiten und Bestände selbst messen und zählen. Systemwerte nur zum Vergleich.
2. **Wertstrom Ist** nach `vorlagen/wertstrom.yaml` erfassen, dann rechnen und zeichnen:
   `python -m lss wertstrom DATEI --bild BILD.png --titel "AUSSAGE" --untertitel "Ist-Zustand, Datum"`
3. **Engpass und grössten Bestand** ansehen. Dort beginnen, nicht beim lautesten Problem.
4. **Verschwendung** je Schritt benennen und messen.
5. **Soll-Zustand** mit höchstens drei Änderungen, je mit erwarteter Wirkung auf Durchlaufzeit oder Takt.
6. **Methode wählen**, ausprobieren, Wirkung mit `lss-statistik` belegen, Standard anpassen.

## Kennzahlen

| Grösse | Rechnung |
|---|---|
| Taktzeit | verfügbare Arbeitszeit ÷ Kundenbedarf |
| Wartezeit | Bestand ÷ Kundenbedarf (Gesetz von Little) |
| Wertschöpfungsanteil | wertschöpfende Zeit ÷ Durchlaufzeit |
| Auslastung | (Bearbeitung + Rüsten ÷ Losgrösse) ÷ Verfügbarkeit ÷ Plätze, gemessen an der Taktzeit |

Durchlaufzeit meist über Bestände senken, nicht über schnelleres Arbeiten. Little gilt für einen eingeschwungenen Zustand; bei stark schwankendem Bestand Mittelwerte verwenden.

## Methode wählen

| Beobachtung | Methode |
|---|---|
| Rüsten dauert lange, grosse Lose | SMED |
| Suchen, Unordnung | 5S |
| Derselbe Fehler kehrt wieder | Poka Yoke |
| Ungeplante Stillstände | TPM |
| Teile warten zwischen Schritten | One-Piece-Flow, sonst Kanban |
| Überproduktion | Kanban, kleinere Lose |
| Schritt über der Taktzeit | Arbeit neu verteilen, Rüsten senken, Verfügbarkeit erhöhen |

Vorgehen je Methode, die 7 Verschwendungsarten und der Ablauf eines Kaizen-Workshops: [referenz/methoden.md](referenz/methoden.md)

## Regeln

- **Fehlende Zeiten oder Bestände nicht schätzen**, sondern als Zählauftrag formulieren.
- **Reihenfolge:** Stabilität vor Fluss, Fluss vor Pull. Kanban auf einem instabilen Prozess verteilt nur den Mangel.
- **Beschleunigen neben dem Engpass** bringt nur Bestand, keine Leistung.
- **Freie Zeit ist Kapazität**, noch kein Geld. Vor dem Start klären, wofür sie genutzt wird.
- **Lean-Wirkung wird genauso belegt** wie jede andere: vorher, nachher, Bereich.
