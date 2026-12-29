"""Künstliche Übungsdaten. Kein echter Betrieb, nicht als Projektnachweis verwendbar.

Eingebaute Ursache: Nach einem Werkzeugumbau wiegt das Teil mehr, das Sollgewicht im System bleibt aber alt.
Das System bucht dann zu wenig ab, und sein Bestand liegt über der Zählung.
"""
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

HIER = Path(__file__).parent
SAAT, SAAT_BESTAND = 414, 76
rng = np.random.default_rng(SAAT)


def schreibe(df, name):
    df.to_csv(HIER / name, sep=";", index=False)


# Sollgewichte: je Artikel eine Messung vor und eine nach der Korrektur
n = 150
umgebaut = rng.permutation(np.arange(n) < 63)
soll = np.exp(rng.uniform(np.log(4), np.log(90), n)).round(2)
# Gebuchte kg je Zählung; die 150 gemessenen Artikel machen 92 % davon aus
r_bestand = np.random.default_rng(SAAT_BESTAND)
gebucht = {"vorher": r_bestand.normal(4200, 350, 30).astype(int), "nachher": r_bestand.normal(4200, 350, 24).astype(int)}
verbrauch = rng.lognormal(0, 0.55, n) * np.where(umgebaut, 1.35, 1)
verbrauch = (verbrauch / verbrauch.sum() * 0.92 * gebucht["vorher"].sum()).round(0)
artikel = pd.DataFrame({
    "Artikel": [f"A{i:03d}" for i in range(1, n + 1)], "Maschine": rng.choice(["M1", "M2", "M3", "M4", "M5", "M6"], n),
    "Schicht": rng.choice(["Früh", "Spät", "Nacht"], n), "Werkzeug": np.where(umgebaut, "umgebaut", "unverändert"),
})
teile = []
for phase, streuung in (("vorher", np.where(umgebaut, rng.normal(10.5, 3.6, n), rng.normal(0.6, 1.9, n))), ("nachher", rng.normal(0.1, 1.03, n))):
    d = artikel.copy()
    d.insert(0, "Phase", phase)
    ist = (soll * (1 + streuung / 100)).round(2)
    # nachher steht das neu gemessene Gewicht als Soll im System
    d["Soll_g"], d["Ist_g"] = soll, ist
    d["Abweichung_pct"] = ((ist / soll - 1) * 100).round(2)
    d["Ausserhalb"] = np.where(d.Abweichung_pct.abs() > 5, "ja", "nein")
    d["Verbrauch_kg"] = verbrauch.astype(int) if phase == "vorher" else ""
    teile.append(d.sample(frac=1, random_state=3))
g = pd.concat(teile)
g.insert(0, "Nr", range(1, len(g) + 1))
schreibe(g, "sollgewichte.csv")

# Bestand: zweimal je Woche zählen, danach korrigieren.
# Die Differenz entsteht beim Abbuchen: falsche Sollgewichte plus ein kleiner Rest (nicht gebuchtes Anfahrmaterial).
REST = 0.95  # % des gebuchten Verbrauchs, bleibt auch nach der Korrektur der Gewichte
v = g[g.Phase == "vorher"]
gewichte = {"vorher": (v.Verbrauch_kg.astype(float) * v.Abweichung_pct).sum() / gebucht["vorher"].sum(), "nachher": 0.1}
zeilen = []
for phase, start, s in (("vorher", date(2026, 1, 5), 0.95), ("nachher", date(2026, 7, 13), 0.85)):
    for i, kg in enumerate(gebucht[phase]):
        tag = start + timedelta(days=7 * (i // 2) + 3 * (i % 2))
        diff = int(round(kg * r_bestand.normal(gewichte[phase] + REST, s) / 100))
        gezaehlt = int(r_bestand.normal(4100, 230))
        zeilen.append((tag.strftime("%d.%m.%Y"), phase, kg, gezaehlt + diff, gezaehlt, diff, round(100 * diff / gezaehlt, 2)))
schreibe(pd.DataFrame(zeilen, columns=["Datum", "Phase", "Gebucht_kg", "System_kg", "Zaehlung_kg", "Differenz_kg", "Abweichung_pct"]), "bestand.csv")

# Messsystem: 10 Teile eines Artikels, 3 Personen, je 3 Wägungen, vor und nach der Nachschulung
gewicht = rng.normal(40, 0.8, 10)
for name, person, wiederholung in (("messsystem_vorher.csv", (0.13, -0.10, -0.02), 0.105), ("messsystem_nachher.csv", (0.03, -0.03, 0.01), 0.05)):
    schreibe(pd.DataFrame([(t + 1, p, round(gewicht[t] + b + rng.normal(0, wiederholung), 2)) for t in range(10) for p, b in zip(("P1", "P2", "P3"), person) for _ in range(3)],
                          columns=["Teil", "Person", "Gewicht_g"]), name)
