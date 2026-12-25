"""Descriptive event-time plots and a sanity-check regression (not inference)."""
from __future__ import annotations
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def group_series(panel, group_col="group", base_year=2019):
    """Value-weighted and unweighted China share by group-year, plus indexed values."""
    g = panel.groupby([group_col, "t"])
    out = pd.DataFrame({
        "share_vw": g["m_china"].sum() / g["m_total"].sum(),
        "share_uw": g["china_share"].mean(),
        "m_china": g["m_china"].sum(),
        "m_nonchina": g["m_nonchina"].sum(),
        "hhi": g["hhi"].mean(),
        "n_products": g["k"].nunique(),
    }).reset_index()
    for c in ["share_vw", "share_uw", "m_china", "m_nonchina", "hhi"]:
        base = out[out["t"] == base_year].set_index(group_col)[c]
        out[c + "_idx"] = out.apply(lambda r: 100 * r[c] / base.get(r[group_col], np.nan), axis=1)
    return out


def event_plot(series, col, title, path, policy_year=2020, ylabel=None):
    fig, ax = plt.subplots(figsize=(7, 4))
    for grp, d in series.groupby("group"):
        ax.plot(d["t"], d[col], marker="o", label=f"{grp} (n={int(d['n_products'].max())})")
    ax.axvline(policy_year - 0.5, ls="--", color="grey")
    ax.set_title(title); ax.set_xlabel("Year"); ax.set_ylabel(ylabel or col)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def sanity_regression(panel, outcome="china_share", treat="pli", policy_year=2020, time_varying=False):
    """TWFE sanity check, clustered at HS4. Read the PATTERN, not the p-values."""
    import pyfixest as pf
    d = panel.dropna(subset=[outcome]).copy()
    if time_varying:      # e.g. qco_active: already 1 only from the product's own notification year
        d["treat_post"] = d[treat].astype(int)
    else:
        d["post"] = (d["t"] >= policy_year).astype(int)
        d["treat_post"] = d[treat].astype(int) * d["post"]
    d["hs4"] = d["k"].str[:4]
    return pf.feols(f"{outcome} ~ treat_post | k + t", data=d, vcov={"CRV1": "hs4"})


def event_study(panel, outcome="china_share", treat="pli", base_year=2019):
    """Year-by-year coefficients for treat x year, product and year FE."""
    import pyfixest as pf
    d = panel.dropna(subset=[outcome]).copy()
    d["treat"] = d[treat].astype(int)
    d["hs4"] = d["k"].str[:4]
    return pf.feols(f"{outcome} ~ i(t, treat, ref={base_year}) | k + t",
                    data=d, vcov={"CRV1": "hs4"})
