# %% [markdown]
# # Pilot 01: did China's share of India's imports diverge by policy group?
# Descriptive only. Fix the go/no-go rule in docs/decision_rule.md BEFORE running this.
# Set USE_SYNTHETIC = False and point BACI_DIR at your real BACI download to run for real.

# %%
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()))
import pandas as pd
from src import config as C
from src.baci import find_files, load_codes, single_pass
from src.panel import build_panel
from src.groups import assign_groups
from src.plots import group_series, event_plot, sanity_regression, event_study

USE_SYNTHETIC = os.environ.get("USE_SYNTHETIC", "1") == "1"
BACI_DIR = C.ROOT / "data/raw/baci_synth" if USE_SYNTHETIC else C.BACI_DIR
EXT = C.EXTERNAL / "synthetic" if USE_SYNTHETIC else C.EXTERNAL
C.PROCESSED.mkdir(parents=True, exist_ok=True); C.FIGS.mkdir(parents=True, exist_ok=True)

# %% 1. Load BACI in one pass (cache the result)
cache = C.PROCESSED / ("panel_synth.parquet" if USE_SYNTHETIC else "panel.parquet")
codes = load_codes(BACI_DIR)
if cache.exists():
    panel = pd.read_parquet(cache)
else:
    files = find_files(BACI_DIR, "HS12")
    india, totals = single_pass(files, codes[C.IMPORTER], codes[C.HEGEMON], years=C.YEARS)
    panel = build_panel(india, totals, codes, C.IMPORTER, C.HEGEMON, C.REROUTERS)
    panel.to_parquet(cache)
print(panel.shape, panel["t"].min(), panel["t"].max())

# %% 2. Data-quality checks (do these first)
print("Products per year:\n", panel[panel.m_total > 0].groupby("t")["k"].nunique())
print("Total imports by year (kUSD):\n", panel.groupby("t")["m_total"].sum())
# If the last year's total drops sharply vs. the prior year, that year may be incomplete.

# %% 3. Attach policy groups
df = assign_groups(panel, EXT / "pli_hs6.csv", EXT / "qco_hs6.csv")
print(df.drop_duplicates("k")["group"].value_counts())

# %% 4. Event-time plots, indexed to the base year
ser = group_series(df, base_year=C.BASE_YEAR)
tag = "synthetic" if USE_SYNTHETIC else "real"
event_plot(ser, "share_vw", "China share of imports (value-weighted)", C.FIGS / f"china_share_vw_{tag}.png", C.POLICY_YEAR)
event_plot(ser, "share_vw_idx", f"China share, index ({C.BASE_YEAR}=100)", C.FIGS / f"china_share_idx_{tag}.png", C.POLICY_YEAR)
event_plot(ser, "m_china_idx", "Imports from China, index", C.FIGS / f"m_china_idx_{tag}.png", C.POLICY_YEAR)
event_plot(ser, "m_nonchina_idx", "Imports from non-China sources, index", C.FIGS / f"m_nonchina_idx_{tag}.png", C.POLICY_YEAR)
event_plot(ser, "hhi", "Supplier concentration (HHI, mean)", C.FIGS / f"hhi_{tag}.png", C.POLICY_YEAR)

# %% 5. Rerouting check: do third-country shares rise where China's falls?
rer = [c for c in df.columns if c.startswith("share_") and c != "share_vw"]
rr = df.groupby(["group", "t"])[rer].mean().reset_index()
print(rr[rr["t"].isin([C.BASE_YEAR, C.YEARS[-1]])])

# %% 6. Crude exposure proxies by group (final year)
last = df[df["t"] == C.YEARS[-1]]
print(last.groupby("group")[["omega_proxy", "china_world_share", "china_share"]].describe().T)

# %% 7. Sanity regressions: read the pattern, not the p-values
print("PLI x post"); print(sanity_regression(df, "china_share", "pli", C.POLICY_YEAR).summary())
print("QCO (staggered, active from own notification year)")
print(sanity_regression(df, "china_share", "qco_active", C.POLICY_YEAR, time_varying=True).summary())
es = event_study(df, "china_share", "pli", C.BASE_YEAR)
print(es.tidy())      # pre-period coefficients near zero => roughly parallel pre-trends

# %% 8. Go / no-go inputs for the memo
print(df.drop_duplicates("k")["group"].value_counts())
