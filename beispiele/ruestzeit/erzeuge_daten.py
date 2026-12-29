"""Künstliche Übungsdaten. Kein echter Betrieb, nicht als Projektnachweis verwendbar."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(2026)
n = 80
vorher = np.arange(n) < 45
zeit = np.where(vorher, rng.normal(42, 4.2, n), rng.normal(29, 2.8, n)).round(1)
d = pd.DataFrame({
    "Nr": np.arange(1, n + 1), "Phase": np.where(vorher, "vorher", "nachher"), "Ruestzeit_min": zeit,
    "Schicht": np.resize(["Früh", "Spät", "Nacht"], n),
    "Hauptgrund": rng.choice(["Werkzeug suchen", "Justieren", "Warten auf Kran", "Reinigen", "Papiere", "Material fehlt"], n, p=[.42, .24, .14, .09, .07, .04]),
})
d.to_csv(Path(__file__).with_name("ruestzeit.csv"), sep=";", index=False)

teile, prfr = rng.normal(40, 4, 10), {"Anna": 0.1, "Ben": -0.2, "Cem": 0.15}
pd.DataFrame([(t + 1, p, round(teile[t] + b + rng.normal(0, 0.45), 1)) for t in range(10) for p, b in prfr.items() for _ in range(3)],
             columns=["Video", "Person", "Zeit_min"]).to_csv(Path(__file__).with_name("messsystem.csv"), sep=";", index=False)

# Zeitstudie: Minuten je Schritt bei stehender Maschine, 20 Rüstvorgänge vor der Umstellung
r2 = np.random.default_rng(7)
schritte = {"Werkzeuge holen": (13.5, 2.0), "Justieren": (11.0, 2.0), "Warten auf Kran": (6.5, 2.5), "Spannen und Lösen": (5.5, 0.8), "Reinigen": (3.2, 0.6), "Papiere": (2.4, 0.5)}
pd.DataFrame([(v + 1, s, round(max(r2.normal(m, st), 0.3), 1)) for v in range(20) for s, (m, st) in schritte.items()],
             columns=["Vorgang", "Schritt", "Stillstand_min"]).to_csv(Path(__file__).with_name("zeitstudie.csv"), sep=";", index=False)

# Gegenkennzahl: Ausschussteile beim Anlauf je Rüstvorgang, gleiche Reihenfolge wie ruestzeit.csv
r3 = np.random.default_rng(11)
pd.DataFrame({"Nr": np.arange(1, n + 1), "Phase": np.where(vorher, "vorher", "nachher"), "Ausschuss_Stk": r3.poisson(np.where(vorher, 4.0, 3.9))}).to_csv(
    Path(__file__).with_name("anlaufausschuss.csv"), sep=";", index=False)
