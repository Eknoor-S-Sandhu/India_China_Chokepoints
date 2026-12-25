"""Build the HS6 x year import-dependence panel for the importer."""
from __future__ import annotations
import numpy as np
import pandas as pd


def build_panel(india: pd.DataFrame, totals: pd.DataFrame, codes: dict,
                importer="IND", hegemon="CHN", rerouters=()) -> pd.DataFrame:
    chn = codes[hegemon]
    df = india.copy()
    df["k"] = df["k"].astype(int).astype(str).str.zfill(6)
    totals = totals.copy()
    totals["k"] = totals["k"].astype(int).astype(str).str.zfill(6)

    g = df.groupby(["k", "t"])
    panel = g["v"].sum().rename("m_total").to_frame()
    panel["m_china"] = df[df["i"] == chn].groupby(["k", "t"])["v"].sum()
    for r in rerouters:
        panel[f"m_{r.lower()}"] = df[df["i"] == codes[r]].groupby(["k", "t"])["v"].sum()
    # supplier concentration (Herfindahl-Hirschman, 0-1)
    s = df["v"] / g["v"].transform("sum")
    panel["hhi"] = (s ** 2).groupby([df["k"], df["t"]]).sum()
    panel = panel.fillna(0.0)

    # full product x year grid so zeros are explicit
    idx = pd.MultiIndex.from_product([panel.index.get_level_values(0).unique(),
                                      panel.index.get_level_values(1).unique()],
                                     names=["k", "t"])
    panel = panel.reindex(idx).fillna(0.0).reset_index()

    panel["m_nonchina"] = panel["m_total"] - panel["m_china"]
    panel["china_share"] = np.where(panel["m_total"] > 0,
                                    panel["m_china"] / panel["m_total"], np.nan)
    for r in rerouters:
        panel[f"share_{r.lower()}"] = np.where(panel["m_total"] > 0,
                                               panel[f"m_{r.lower()}"] / panel["m_total"], np.nan)
    year_tot = df.groupby("t")["v"].sum().rename("india_total_imports")
    panel = panel.merge(year_tot, on="t")
    # crude Omega proxy: China-sourced product p as a share of ALL imports that year
    panel["omega_proxy"] = panel["m_china"] / panel["india_total_imports"]
    panel = panel.merge(totals, on=["k", "t"], how="left")
    panel["china_world_share"] = panel["hegemon_world_exports"] / panel["world_exports"]
    panel["ln_m_china"] = np.log1p(panel["m_china"])
    panel["ln_m_nonchina"] = np.log1p(panel["m_nonchina"])
    return panel
