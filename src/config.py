"""Paths and constants. Edit BACI_DIR (or set the BACI_DIR environment variable)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACI_DIR = Path(os.environ.get("BACI_DIR", ROOT / "data" / "raw" / "baci"))
EXTERNAL = ROOT / "data" / "external"
PROCESSED = ROOT / "data" / "processed"
FIGS = ROOT / "outputs" / "figures"

IMPORTER = "IND"                 # the country whose imports we study
HEGEMON = "CHN"
# Third countries used for the rerouting/leakage check (ISO3). Edit freely.
REROUTERS = ["HKG", "VNM", "ARE", "SGP", "MYS", "THA"]

YEARS = list(range(2015, 2025))  # check the last year is complete in your BACI release
BASE_YEAR = 2019
POLICY_YEAR = 2020               # PLI announcement; adjust once the concordance is final

# Fallback ISO3 -> BACI numeric codes, used only if country_codes_V*.csv is missing.
# VERIFY against the country_codes file shipped with your BACI release.
FALLBACK_CODES = {"IND": 699, "CHN": 156, "HKG": 344, "VNM": 704,
                  "ARE": 784, "SGP": 702, "MYS": 458, "THA": 764}
