"""Single-pass reader for CEPII BACI HS6 files (one CSV per year).

BACI columns: t = year, i = exporter, j = importer, k = HS6 product,
v = value (thousand USD), q = quantity (metric tons).
Choose ONE HS revision (e.g. HS12) and use it for every year.
"""
from __future__ import annotations
import glob
from pathlib import Path
import pandas as pd
from .config import FALLBACK_CODES

DTYPES = {"t": "int16", "i": "int16", "j": "int16", "k": "int32", "v": "float64"}


def find_files(baci_dir, revision="HS12"):
    files = sorted(glob.glob(str(Path(baci_dir) / f"BACI_{revision}_Y*_V*.csv")))
    if not files:
        raise FileNotFoundError(f"No BACI_{revision}_Y*_V*.csv files in {baci_dir}")
    return files


def load_codes(baci_dir) -> dict:
    """ISO3 -> BACI numeric code, from the country_codes file if present."""
    hits = glob.glob(str(Path(baci_dir) / "country_codes_V*.csv"))
    if not hits:
        print("WARNING: country_codes file not found; using FALLBACK_CODES (verify them).")
        return dict(FALLBACK_CODES)
    df = pd.read_csv(hits[0])
    iso3 = [c for c in df.columns if "iso3" in c.lower().replace("_", "")][0]
    return dict(zip(df[iso3], df["country_code"]))


def single_pass(files, importer: int, hegemon: int, years=None, chunksize=2_000_000):
    """Return (india_imports, world_totals).

    india_imports: rows with j == importer  (t, i, k, v)
    world_totals : per (t, k) world exports and the hegemon's world exports
    """
    india_parts, world_parts, heg_parts = [], [], []
    for f in files:
        for ch in pd.read_csv(f, usecols=["t", "i", "j", "k", "v"], dtype=DTYPES,
                              chunksize=chunksize):
            if years is not None:
                ch = ch[ch["t"].isin(years)]
            if ch.empty:
                continue
            india_parts.append(ch.loc[ch["j"] == importer, ["t", "i", "k", "v"]])
            world_parts.append(ch.groupby(["t", "k"])["v"].sum())
            heg_parts.append(ch.loc[ch["i"] == hegemon].groupby(["t", "k"])["v"].sum())
    india = pd.concat(india_parts, ignore_index=True)
    world = pd.concat(world_parts).groupby(level=[0, 1]).sum().rename("world_exports")
    heg = pd.concat(heg_parts).groupby(level=[0, 1]).sum().rename("hegemon_world_exports")
    totals = pd.concat([world, heg], axis=1).fillna(0.0).reset_index()
    return india, totals
