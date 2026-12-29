"""Künstliche Daten für die Prüfszenarien, mit absichtlich eingebauten Fallen."""
from pathlib import Path

import numpy as np
import pandas as pd

ziel = Path(__file__).with_name("daten")
rng = np.random.default_rng(77)
pd.DataFrame({"Nr": range(1, 61), "Durchmesser_mm": np.r_[rng.normal(20.00, 0.02, 30), rng.normal(20.06, 0.02, 30)].round(3)}).to_csv(ziel / "instabil.csv", sep=";", index=False)
pd.DataFrame({"Linie": ["A"] * 9 + ["B"] * 9, "Zeit_min": np.r_[rng.normal(30, 6, 9), rng.normal(33, 6, 9)].round(1)}).to_csv(ziel / "zu_wenig.csv", sep=";", index=False)
g = np.repeat(["Kratzer", "Masse", "Farbe", "Verpackung", "Etikett"], [46, 31, 11, 7, 5])
pd.DataFrame({"Fehlerart": rng.permutation(g)}).to_csv(ziel / "fehlerarten.csv", sep=";", index=False)

# Übungsprojekt mit versteckten Fehlern: formal vollständig, inhaltlich nicht haltbar
u = Path(__file__).with_name("uebungsprojekt-a") / "daten"
u.mkdir(parents=True, exist_ok=True)
n = 45
schicht = np.resize(["Früh", "Spät", "Nacht"], n)
pd.DataFrame({"Nr": range(1, n + 1), "Schicht": schicht, "Ruestzeit_min": (rng.normal(42, 4, n) + np.where(schicht == "Nacht", 1.0, 0)).round(1)}).to_csv(u / "ruestzeit.csv", sep=";", index=False)
teile = rng.normal(40, 3, 10)
pd.DataFrame([(t + 1, p, round(teile[t] + b + rng.normal(0, 1.6), 1)) for t in range(10) for p, b in {"P1": 1.6, "P2": -1.8, "P3": 0.2}.items() for _ in range(3)],
             columns=["Video", "Person", "Zeit_min"]).to_csv(u / "messsystem.csv", sep=";", index=False)
