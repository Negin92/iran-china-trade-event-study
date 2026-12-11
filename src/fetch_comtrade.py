"""Download China's monthly merchandise trade with Iran and comparison countries
from the UN Comtrade public API.

The public preview endpoint needs no API key but accepts one period per call
and is rate-limited, so the script requests month by month and backs off on
HTTP 429. Output: data/raw/comtrade_china_monthly_2016_2024.csv

Usage:
    python src/fetch_comtrade.py
"""
import time

import pandas as pd
import requests

from config import END, PARTNERS, RAW_FILE, REPORTER, START

URL = "https://comtradeapi.un.org/public/v1/preview/C/M/HS"


def fetch_period(period: str, session: requests.Session, max_tries: int = 10) -> list[dict]:
    params = {
        "reporterCode": REPORTER,
        "period": period,
        "partnerCode": ",".join(map(str, PARTNERS)),
        "flowCode": "M,X",
        "cmdCode": "TOTAL",
        "includeDesc": "false",
    }
    for attempt in range(max_tries):
        r = session.get(URL, params=params, timeout=60)
        if r.status_code == 429:                      # rate limit: back off
            time.sleep(3 + attempt)
            continue
        r.raise_for_status()
        return r.json().get("data", [])
    raise RuntimeError(f"Could not download period {period}")


def main() -> None:
    periods = pd.period_range(START, END, freq="M").strftime("%Y%m")
    rows = []
    with requests.Session() as s:
        for p in periods:
            for d in fetch_period(p, s):
                # keep the all-customs, all-modes, no-second-partner aggregate
                if d["partner2Code"] != 0 or d["customsCode"] != "C00" or d["motCode"] != 0:
                    continue
                rows.append({
                    "period": d["period"],
                    "partner_code": d["partnerCode"],
                    "flow": d["flowCode"],
                    "value_usd": d["primaryValue"],
                })
            print(f"{p}: {len(rows)} rows so far")
            time.sleep(4)
    df = pd.DataFrame(rows).sort_values(["partner_code", "flow", "period"])
    df.to_csv(RAW_FILE, index=False)
    print(f"Saved {len(df)} rows to {RAW_FILE}")


if __name__ == "__main__":
    main()
