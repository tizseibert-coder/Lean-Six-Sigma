"""Lineare und logistische Regression mit Prüfung der Voraussetzungen."""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan, normal_ad
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.tools.sm_exceptions import PerfectSeparationError

from .daten import DatenFehler


def _matrix(y, X):
    X = pd.DataFrame(X).reset_index(drop=True).astype(float)
    y = pd.Series(np.asarray(y, dtype=float), name="y")
    if len(X) != len(y):
        raise DatenFehler("X und Y sind verschieden lang.")
    if X.isna().any().any() or y.isna().any():
        raise DatenFehler("Fehlende Werte. Erst klären, warum sie fehlen.")
    if any(X[c].nunique() < 2 for c in X):
        raise DatenFehler("Eine Einflussgrösse ist konstant.")
    if len(y) <= X.shape[1] + 2:
        raise DatenFehler("Zu wenige Beobachtungen für so viele Einflussgrössen.")
    Xk = sm.add_constant(X, has_constant="add")
    skal = Xk / np.sqrt((Xk**2).sum())
    if np.linalg.matrix_rank(skal.values) < Xk.shape[1]:
        raise DatenFehler("Einflussgrössen sind exakt voneinander abhängig. Eine davon weglassen.")
    return y, X, Xk


def _vif(X, Xk):
    return {str(c): float(variance_inflation_factor(Xk.values, i + 1)) for i, c in enumerate(X)} if X.shape[1] > 1 else {}


def linear(y, X) -> dict:
    y, X, Xk = _matrix(y, X)
    m = sm.OLS(y, Xk).fit()
    ci = m.conf_int()
    warn = []
    r = m.resid
    if len(r) >= 8 and normal_ad(np.asarray(r))[1] < 0.05:
        warn.append("Residuen sind nicht normalverteilt. Residuen ansehen; fehlt eine Einflussgrösse oder eine Krümmung?")
    if het_breuschpagan(r, Xk)[1] < 0.05:
        warn.append("Streuung der Residuen ist nicht konstant. Vertrauensbereiche sind ungenau.")
    vif = _vif(X, Xk)
    hoch = [k for k, v in vif.items() if v > 5]
    if hoch:
        warn.append(f"Einflussgrössen überlappen sich stark (VIF > 5): {', '.join(hoch)}. Einzelne Wirkungen sind nicht trennbar.")
    cook = m.get_influence().cooks_distance[0]
    ein = [int(i) + 1 for i in np.flatnonzero(cook > 1)]
    if ein:
        warn.append(f"Einzelne Punkte bestimmen das Ergebnis stark: Beobachtung {ein}.")
    if len(y) < 10 * X.shape[1]:
        warn.append("Weniger als 10 Beobachtungen je Einflussgrösse: Gefahr der Überanpassung.")
    warn.append("Ein Zusammenhang ist noch keine Ursache. Mit einem Versuch bestätigen.")
    ko = {str(k): {"wert": float(m.params[k]), "se": float(m.bse[k]), "bereich": (float(ci.loc[k, 0]), float(ci.loc[k, 1])), "p": float(m.pvalues[k])} for k in m.params.index}
    sig = [k for k, v in ko.items() if k != "const" and v["p"] < 0.05]
    return {"verfahren": "Lineare Regression", "n": len(y), "koeffizienten": ko, "r2": float(m.rsquared), "r2_korrigiert": float(m.rsquared_adj), "s": float(np.sqrt(m.mse_resid)),
            "f": float(m.fvalue), "p": float(m.f_pvalue), "vif": vif, "warnungen": warn,
            "aussage": f"Modell erklärt {100 * m.rsquared_adj:.0f} % der Streuung (korrigiert). " + (f"Zusammenhang nachgewiesen für: {', '.join(sig)}." if sig else "Kein Zusammenhang nachgewiesen.")}


def logistisch(y, X) -> dict:
    y, X, Xk = _matrix(y, X)
    if set(np.unique(y)) != {0.0, 1.0}:
        raise DatenFehler("Zielgrösse muss 0 und 1 enthalten.")
    try:
        m = sm.Logit(y, Xk).fit(disp=0, maxiter=200)
    except (PerfectSeparationError, np.linalg.LinAlgError) as e:
        raise DatenFehler("Eine Einflussgrösse trennt gut und schlecht vollständig; das Modell ist nicht schätzbar.") from e
    if not m.mle_retvals["converged"] or np.abs(m.params.drop("const") * X.std()).max() > 15:
        raise DatenFehler("Das Modell ist nicht zuverlässig schätzbar, vermutlich trennt eine Einflussgrösse gut und schlecht (fast) vollständig.")
    ci = m.conf_int()
    ko = {str(k): {"wert": float(m.params[k]), "chancenverhaeltnis": float(np.exp(m.params[k])), "bereich": (float(np.exp(ci.loc[k, 0])), float(np.exp(ci.loc[k, 1]))), "p": float(m.pvalues[k])} for k in m.params.index}
    sel = int(min(y.sum(), len(y) - y.sum()))
    warn = ["Ein Zusammenhang ist noch keine Ursache. Mit einem Versuch bestätigen."]
    if sel < 10 * X.shape[1]:
        warn.insert(0, f"Nur {sel} Fälle der selteneren Klasse: unter 10 je Einflussgrösse ist das Modell unsicher.")
    sig = [k for k, v in ko.items() if k != "const" and v["p"] < 0.05]
    return {"verfahren": "Logistische Regression", "n": len(y), "koeffizienten": ko, "pseudo_r2": float(m.prsquared), "p": float(m.llr_pvalue), "vif": _vif(X, Xk), "warnungen": warn,
            "aussage": f"Zusammenhang nachgewiesen für: {', '.join(sig)}." if sig else "Kein Zusammenhang nachgewiesen."}
