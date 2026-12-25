# india-china-chokepoints

Pilot code for a study of how Indian industrial policy (PLI subsidies, QCOs, tariffs) relates to
India's exposure to Chinese chokepoints, at the HS6-product level.

## Status
Pilot only: descriptive event-time plots and sanity regressions. No causal claims. The final
empirical design is still undecided (see docs/).

## Quick start
1. `pip install -r requirements.txt`
2. Download CEPII BACI (one HS revision, e.g. HS12) and unzip into `data/raw/baci/` (or set `BACI_DIR`).
   Confirm the latest year in your release is complete before using it.
3. Hand-build `data/external/pli_hs6.csv` (`hs6,sector,source`) and `data/external/qco_hs6.csv`
   (`hs6,notif_year,source`). Codes must match the BACI HS revision.
4. Fix your thresholds in `docs/decision_rule.md` BEFORE looking at results.
5. Run `USE_SYNTHETIC=0 python notebooks/01_pilot.py` (or open it in VS Code as an interactive notebook).

## Test the pipeline without real data
`python tests/make_synthetic_baci.py` then `USE_SYNTHETIC=1 python notebooks/01_pilot.py`.
The synthetic data are fake and only check that the code runs.

## Notes
- Do not commit raw data or any RA-project material to this public repo.
- Verify the fallback country codes in `src/config.py` against the BACI `country_codes` file.
- Value units: BACI values are in thousand USD.
