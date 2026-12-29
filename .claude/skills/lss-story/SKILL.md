---
name: lss-story
description: Prüft und baut den roten Faden eines Lean-Six-Sigma-Projekts von Charter v1.0 über VOC, Messsystem und Ursache bis zur Wirkung, sodass auch Aussenstehende ihn verstehen. Wird verwendet, wenn eine Projektgeschichte, ein Storyboard oder eine Präsentation nicht schlüssig, verwirrend oder unklar wirkt, wenn die Reihenfolge von Charter und VOC, die Erklärung einer Gage R&R oder der Aufbau vor dem Erstellen von Folien geklärt werden soll.
---

# Story: Versteht es jemand, der nicht dabei war?

Zuerst [docs/STORY-RATGEBER.md](../../../docs/STORY-RATGEBER.md) lesen. Er enthält roten Faden, Umfang nach Redezeit, Messsystem in fünf Fragen, Story-Test und Vorlage.

## Ablauf

1. **Lesen:** `projekt.yaml`, Auswertungen und vorhandene Foliendatei. Daten der Gates und Studien notieren.
2. **Acht Sätze** nach der Vorlage im Ratgeber schreiben, nur mit belegten Angaben. Was fehlt, bleibt als `OFFEN` stehen.
3. **Story-Test** in fünf Durchgängen: Titel, Wissensstand, Weshalb, Zahlen, fremde Person.
4. **Brüche melden,** den schwersten zuerst: Folie, was nicht passt, warum es stört, konkreter Vorschlag. Höchstens fünf.
5. **Beheben,** wenn gewünscht: zuerst die Arbeit dahinter (Beleg, Messung, Entscheid), dann die Folie mit Skill `lss-praesentation`.

## Häufige Brüche

| Bruch | Lösung |
|---|---|
| Charter v1.0 nennt schon Ursache, Vermutung oder die Kennzahl aus der Befragung | Aus v1.0 streichen, in v2.0 als «neu» zeigen |
| VOC steht vor Charter v1.0, oder es gibt nur eine Version | v1.0 → VOC → CCR → KPI → SIPOC → v2.0 |
| Gage R&R als Zahl ohne Grund | Beobachtung und Daten je Anteil, Massnahme, Wiederholung mit denselben Teilen |
| «Personal geschult» | Welche Handgriffe sind neu, und welcher Anteil sank dadurch? |
| Projektdaten vor der Verbesserung des Messsystems erhoben | Offen sagen, wenn möglich neu messen |
| Publikum weiss nicht, in welcher Phase es ist, oder behält nichts | Phasenleiste oben, ein Merksatz auf der letzten Folie jeder Phase. Ab 20 Minuten eigene Deckblätter und Zusammenfassungen |
| Mehr Folien als Minuten | Redezeit klären, dann nach der Tabelle im Ratgeber zusammenlegen, Einzelheiten in die Anhangdatei. Keine Methode streichen |
| Ergebnis steht vor der Ursache | In Control verschieben. Ausnahme: Kurzfassung für die Leitung, dort gehört das Ergebnis nach vorn |
| Wirkung ist deutlich grösser als der erklärte Anteil | Zweite Ursache suchen oder den Unterschied als offen ausweisen |
| Lösung ohne bestätigte Ursache | Ursache belegen oder Lösung streichen |

## Regeln

- **Lücken nicht zudichten.** Fehlt der Grund für eine schlechte Gage R&R, ist das eine Frage an die Person: Wer hat beim Messen zugeschaut? Gründe aus der Tabelle im Ratgeber sind Vermutungen, bis sie beobachtet sind.
- **Termine sind Teil der Geschichte.** Eine Zahl darf nicht vor ihrer Messung auftauchen.
- **Rechenbeispiele mit runden Zahlen** als Beispiel bezeichnen und von Messwerten trennen.
- Statistische Fragen klärt `lss-statistik`, die Abnahme `lss-gate-review`.
