"""Attach policy groups to the panel from two hand-built CSVs in data/external/.

pli_hs6.csv : hs6,sector,source            (PLI-linked HS6 codes; build from scheme guidelines)
qco_hs6.csv : hs6,notif_year,source         (first QCO notification year per HS6)
IMPORTANT: HS codes must be in the SAME revision as the BACI files you load.
"""
from __future__ import annotations
import pandas as pd


def _read(path, col="hs6"):
    df = pd.read_csv(path, dtype={col: str})
    df[col] = df[col].str.strip().str.zfill(6)
    return df


def assign_groups(panel: pd.DataFrame, pli_csv, qco_csv) -> pd.DataFrame:
    pli, qco = _read(pli_csv), _read(qco_csv)
    out = panel.copy()
    out["pli"] = out["k"].isin(pli["hs6"])
    out["qco_year"] = out["k"].map(qco.groupby("hs6")["notif_year"].min())
    out["qco"] = out["qco_year"].notna()
    out["qco_active"] = out["qco"] & (out["t"] >= out["qco_year"])
    out["group"] = "neither"
    out.loc[out["pli"] & ~out["qco"], "group"] = "PLI only"
    out.loc[~out["pli"] & out["qco"], "group"] = "QCO only"
    out.loc[out["pli"] & out["qco"], "group"] = "both"
    return out
