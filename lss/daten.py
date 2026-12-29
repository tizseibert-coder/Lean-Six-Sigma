"""Daten einlesen, inklusive deutscher und Schweizer Zahlenformate."""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd


class DatenFehler(ValueError):
    """Die Daten passen nicht zur verlangten Auswertung."""


def lade(pfad: str | Path, blatt: str | int = 0) -> pd.DataFrame:
    """CSV oder Excel laden. CSV: Trennzeichen ; , oder Tab werden erkannt."""
    pfad = Path(pfad)
    if not pfad.exists():
        raise DatenFehler(f"Datei nicht gefunden: {pfad}")
    if pfad.suffix.lower() in {".xlsx", ".xlsm"}:
        df = pd.read_excel(pfad, sheet_name=blatt)
    else:
        roh = pfad.read_bytes()
        try:
            text = roh.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = roh.decode("cp1252")
        kopf = text.splitlines()[0] if text.strip() else ""
        if not kopf:
            raise DatenFehler(f"Datei ist leer: {pfad}")
        trenner = max([";", "\t", ","], key=kopf.count)
        from io import StringIO

        df = pd.read_csv(StringIO(text), sep=trenner, dtype=str, skipinitialspace=True)
    df.columns = [str(c).strip() for c in df.columns]
    return df


_ZAHL = re.compile(r"[+-]?(\d+([.,]\d+)?|[.,]\d+)([eE][+-]?\d+)?")


def _zu_zahl(x):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return np.nan
    if isinstance(x, (int, float, np.integer, np.floating)) and not isinstance(x, bool):
        return float(x)
    s = str(x).strip()
    if s == "" or s.lower() in {"na", "nan", "n/a", "-"}:
        return np.nan
    s = re.sub(r"(?<=\d)['’\u202f\u00a0 ](?=\d{3})", "", s)  # 1'234.5
    # Punkt UND Komma: das hintere Zeichen ist das Dezimalzeichen
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    if not _ZAHL.fullmatch(s):
        raise ValueError(s)
    return float(s.replace(",", "."))


def zahlen(df: pd.DataFrame, spalte: str) -> pd.Series:
    """Spalte als Zahlen. Text führt zu einem Fehler statt zu stillem Weglassen."""
    if spalte not in df.columns:
        raise DatenFehler(f"Spalte '{spalte}' fehlt. Vorhanden: {', '.join(df.columns)}")
    werte, fehler = [], []
    for i, x in df[spalte].items():
        try:
            werte.append(_zu_zahl(x))
        except ValueError:
            fehler.append(f"Zeile {i + 2}: {x!r}")
            werte.append(np.nan)
    if fehler:
        raise DatenFehler(f"Spalte '{spalte}' enthält keine Zahl in {len(fehler)} Zeile(n): " + "; ".join(fehler[:5]))
    return pd.Series(werte, index=df.index, name=spalte, dtype=float)


def reihe(x, name: str = "Werte", minimum: int = 2) -> np.ndarray:
    """In ein sauberes 1-D-Array wandeln; fehlende oder unendliche Werte sind ein Fehler."""
    a = np.asarray(x, dtype=float).ravel()
    if not np.isfinite(a).all():
        raise DatenFehler(f"{name}: {int((~np.isfinite(a)).sum())} fehlende oder ungültige Werte. Erst klären, warum sie fehlen.")
    if a.size < minimum:
        raise DatenFehler(f"{name}: mindestens {minimum} Werte nötig, vorhanden {a.size}.")
    return a
