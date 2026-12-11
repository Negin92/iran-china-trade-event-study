"""Project-wide configuration: paths, sample definition and event dates."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "output" / "figures"
TABLES = ROOT / "output" / "tables"

RAW_FILE = DATA_RAW / "comtrade_china_monthly_2016_2024.csv"
PANEL_FILE = DATA_PROCESSED / "panel_monthly.csv"

# Reporter: China (UN M49 code 156). Mirror statistics are used because Iran
# does not report monthly trade to UN Comtrade.
REPORTER = 156

# Partner countries: Iran (treated) and regional comparison countries that are
# China's trading partners of similar profile (energy exporters / neighbouring
# markets in the Middle East, Central and South Asia).
PARTNERS = {
    364: "Iran",
    368: "Iraq",
    682: "Saudi Arabia",
    784: "United Arab Emirates",
    512: "Oman",
    414: "Kuwait",
    792: "Turkey",
    586: "Pakistan",
    398: "Kazakhstan",
    818: "Egypt",
}
TREATED = "Iran"

# UN Comtrade holds China's monthly HS-based data from January 2016.
START, END = "2016-01", "2024-12"

# Event definition.
# 2018-05-08: US withdrawal from the JCPOA (announcement).
# 2018-11-05: re-imposition of US secondary sanctions on oil, shipping and banking.
ANNOUNCEMENT = "2018-05"
EVENT = "2018-11"           # treatment start used in the DiD

# Event-study window, in quarters relative to the event (binned at the ends).
EVENT_MIN, EVENT_MAX = -10, 16
# Omitted reference bin: quarter -3 (Feb–Apr 2018), the last full quarter before
# the May 2018 announcement. Quarters -2 and -1 are an anticipation window.
REF_PERIOD = -3

FLOWS = {"M": "China imports from partner", "X": "China exports to partner"}

for p in (DATA_PROCESSED, FIGURES, TABLES):
    p.mkdir(parents=True, exist_ok=True)
