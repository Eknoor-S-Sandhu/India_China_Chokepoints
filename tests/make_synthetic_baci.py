"""Write a small FAKE BACI-format dataset to test the pipeline (not real data)."""
import numpy as np, pandas as pd
from pathlib import Path

out = Path(__file__).resolve().parents[1] / "data" / "raw" / "baci_synth"
out.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(0)
codes = {"IND": 699, "CHN": 156, "HKG": 344, "VNM": 704, "ARE": 784, "SGP": 702,
         "MYS": 458, "THA": 764, "USA": 842, "DEU": 276, "JPN": 392}
pd.DataFrame({"country_code": list(codes.values()), "iso_3digit_alpha": list(codes)}) \
  .to_csv(out / "country_codes_V999.csv", index=False)

products = [f"{p:06d}" for p in range(850100, 850400)]       # 300 fake HS6 codes
pli = set(products[:60]); qco = set(products[60:110])
exporters = [156, 344, 704, 784, 702, 842, 276, 392]
for t in range(2015, 2025):
    rows = []
    for k in products:
        for imp in (699, 842, 276):
            for e in exporters:
                if e == imp: continue
                base = rng.lognormal(3, 1)
                if imp == 699 and e == 156:
                    base *= 3
                    if k in pli and t >= 2020: base *= 1.0 + 0.08 * (t - 2019)   # fake PLI effect
                    if k in qco and t >= 2021: base *= 0.7                       # fake QCO effect
                rows.append((t, e, imp, int(k), base, base / 10))
    pd.DataFrame(rows, columns=["t", "i", "j", "k", "v", "q"]).to_csv(
        out / f"BACI_HS12_Y{t}_V999.csv", index=False)

ext = Path(__file__).resolve().parents[1] / "data" / "external" / "synthetic"
ext.mkdir(parents=True, exist_ok=True)
pd.DataFrame({"hs6": sorted(pli), "sector": "fake", "source": "synthetic"}).to_csv(ext / "pli_hs6.csv", index=False)
pd.DataFrame({"hs6": sorted(qco), "notif_year": 2021, "source": "synthetic"}).to_csv(ext / "qco_hs6.csv", index=False)
print("synthetic data written to", out)
