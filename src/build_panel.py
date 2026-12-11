"""Clean the raw Comtrade extract and build the country-month analysis panel.

Steps
1. Map partner codes to names; convert period to a monthly date.
2. Reshape to one row per partner-month with imports, exports and total trade.
3. Check completeness (balanced panel) and flag months missing in the source.
4. Create log outcomes, treatment indicators and event time.

Output: data/processed/panel_monthly.csv
"""
import numpy as np
import pandas as pd

from config import ANNOUNCEMENT, END, EVENT, EVENT_MAX, EVENT_MIN, PANEL_FILE, PARTNERS, RAW_FILE, START, TREATED


def load_raw() -> pd.DataFrame:
    raw = pd.read_csv(RAW_FILE, dtype={"period": str})
    raw["date"] = pd.PeriodIndex(raw["period"], freq="M")
    raw["country"] = raw["partner_code"].map(PARTNERS)
    if raw["country"].isna().any():
        raise ValueError("Unknown partner code in raw file")
    if raw.duplicated(["partner_code", "flow", "period"]).any():
        raise ValueError("Duplicate partner-flow-period rows in raw file")
    return raw


def build_panel(raw: pd.DataFrame) -> pd.DataFrame:
    wide = (raw.pivot_table(index=["country", "date"], columns="flow", values="value_usd", aggfunc="sum")
               .rename(columns={"M": "imports", "X": "exports"}))
    # balanced grid: every country x every month in the sample window
    grid = pd.MultiIndex.from_product(
        [sorted(PARTNERS.values()), pd.period_range(START, END, freq="M")], names=["country", "date"])
    panel = wide.reindex(grid).reset_index()

    # month present in the source at all? (China does not always publish
    # January and February separately; those months are missing for everyone)
    reported = raw.groupby("date")["value_usd"].size()
    panel["month_in_source"] = panel["date"].map(reported).notna()

    for v in ("imports", "exports"):
        panel[v] = panel[v] / 1e6                         # million USD
    panel["total"] = panel[["imports", "exports"]].sum(axis=1, min_count=2)
    for v in ("imports", "exports", "total"):
        panel[f"ln_{v}"] = np.log(panel[v].where(panel[v] > 0))

    ev = pd.Period(EVENT, freq="M")
    panel["treated"] = (panel["country"] == TREATED).astype(int)
    panel["post"] = (panel["date"] >= ev).astype(int)
    panel["treat_post"] = panel["treated"] * panel["post"]
    panel["post_announce"] = (panel["date"] >= pd.Period(ANNOUNCEMENT, freq="M")).astype(int)

    # event time in months and in quarters (3-month bins), binned at the ends
    rel_m = (panel["date"] - ev).apply(lambda x: x.n)
    panel["rel_month"] = rel_m
    panel["rel_q"] = np.floor(rel_m / 3).astype(int).clip(EVENT_MIN, EVENT_MAX)

    panel["month_of_year"] = panel["date"].dt.month
    panel["t"] = (panel["date"] - pd.Period(START, freq="M")).apply(lambda x: x.n)
    panel["date"] = panel["date"].dt.to_timestamp()
    return panel.sort_values(["country", "date"]).reset_index(drop=True)


def main() -> None:
    panel = build_panel(load_raw())
    panel.to_csv(PANEL_FILE, index=False)
    n_missing = panel[["imports", "exports"]].isna().any(axis=1).sum()
    print(f"Panel: {panel['country'].nunique()} countries x {panel['date'].nunique()} months "
          f"= {len(panel)} rows; {n_missing} country-months with a missing flow")
    gaps = panel.loc[~panel["month_in_source"], "date"].dt.strftime("%Y-%m").unique()
    if len(gaps):
        print("Months absent from the source for all partners:", ", ".join(gaps))


if __name__ == "__main__":
    main()
