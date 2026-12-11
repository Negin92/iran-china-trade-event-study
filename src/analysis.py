"""Difference-in-differences and event-study estimates of the effect of the 2018
re-imposition of US sanctions on China–Iran trade.

Model (two-way fixed effects, country i, month t):
    ln(trade_it) = a_i + l_t + b * Iran_i x Post_t + e_it
Event study:
    ln(trade_it) = a_i + l_t + sum_{k != -1} b_k * Iran_i x 1[quarter_t - event = k] + e_it

Inference. With a single treated country, cluster-robust standard errors are
unreliable (Conley & Taber, 2011; MacKinnon & Webb, 2017). We therefore report
(i) Driscoll–Kraay standard errors, robust to cross-sectional and serial
correlation, and (ii) a placebo-in-space permutation p-value that re-estimates
the model treating each comparison country as if it were sanctioned.
"""
import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS
from scipy import stats

from config import EVENT_MAX, EVENT_MIN, PANEL_FILE, REF_PERIOD, TABLES

OUTCOMES = ["ln_imports", "ln_exports", "ln_total"]
DK_BANDWIDTH = 12   # months of serial correlation allowed in Driscoll–Kraay SEs


def load_panel() -> pd.DataFrame:
    p = pd.read_csv(PANEL_FILE, parse_dates=["date"])
    return p


def _fit(df: pd.DataFrame, y: str, x: list[str], extra_fe: str | None = None):
    d = df.dropna(subset=[y]).set_index(["country", "date"])
    other = None
    if extra_fe == "country_month":                     # country-specific seasonality
        other = pd.DataFrame({"cm": d.index.get_level_values(0) + "_" + d["month_of_year"].astype(str)},
                             index=d.index)
    exog = d[x].copy()
    if extra_fe == "country_trend":                     # country-specific linear trends
        for c in d.index.get_level_values(0).unique():
            if c == d.index.get_level_values(0)[0]:
                continue
            exog[f"trend_{c}"] = (d.index.get_level_values(0) == c) * d["t"]
    # country x calendar-month effects nest the country effects, so they replace them
    mod = PanelOLS(d[y], exog, entity_effects=other is None, time_effects=True,
                   other_effects=other, drop_absorbed=True, check_rank=False)
    return mod.fit(cov_type="kernel", kernel="bartlett", bandwidth=DK_BANDWIDTH)


def did_table(panel: pd.DataFrame) -> pd.DataFrame:
    specs = {
        "(1) Baseline TWFE": dict(x=["treat_post"]),
        "(2) + country x calendar-month FE": dict(x=["treat_post"], extra_fe="country_month"),
        "(3) + country linear trends": dict(x=["treat_post"], extra_fe="country_trend"),
    }
    rows = []
    for y in OUTCOMES:
        for name, s in specs.items():
            r = _fit(panel, y, s["x"], s.get("extra_fe"))
            b, se = r.params["treat_post"], r.std_errors["treat_post"]
            rows.append({"outcome": y, "specification": name, "coef": b, "se_dk": se,
                         "p_dk": r.pvalues["treat_post"], "pct_effect": 100 * (np.exp(b) - 1),
                         "n_obs": int(r.nobs)})
        # announcement date as alternative treatment start
        d = panel.assign(treat_post=panel["treated"] * panel["post_announce"])
        r = _fit(d, y, ["treat_post"])
        b = r.params["treat_post"]
        rows.append({"outcome": y, "specification": "(4) Treatment from May 2018 announcement",
                     "coef": b, "se_dk": r.std_errors["treat_post"], "p_dk": r.pvalues["treat_post"],
                     "pct_effect": 100 * (np.exp(b) - 1), "n_obs": int(r.nobs)})
    return pd.DataFrame(rows)


def placebo_in_space(panel: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Re-estimate the baseline DiD treating each country in turn as treated
    (Iran excluded from the sample when a control is the placebo)."""
    rows = []
    countries = panel["country"].unique()
    for y in OUTCOMES:
        for c in countries:
            d = panel if c == "Iran" else panel[panel["country"] != "Iran"]
            d = d.assign(treat_post=(d["country"] == c).astype(int) * d["post"])
            r = _fit(d, y, ["treat_post"])
            rows.append({"outcome": y, "country": c, "coef": r.params["treat_post"]})
    pl = pd.DataFrame(rows)
    summ = []
    for y, g in pl.groupby("outcome", sort=False):
        b_iran = g.loc[g["country"] == "Iran", "coef"].item()
        # two-sided permutation p-value: share of |b| at least as large as Iran's
        p = (g["coef"].abs() >= abs(b_iran) - 1e-12).mean()
        rank = int((g["coef"] <= b_iran).sum())
        summ.append({"outcome": y, "coef_iran": b_iran, "permutation_p": p,
                     "rank_from_most_negative": rank, "n_units": len(g)})
    return pl, pd.DataFrame(summ)


def _event_study_one(panel: pd.DataFrame, y: str, unit: str):
    """Event study with `unit` as the treated country. Returns coefficients,
    the pre-trend Wald statistic and the fitted result."""
    bins = [k for k in range(EVENT_MIN, EVENT_MAX + 1) if k != REF_PERIOD]
    d = panel.copy()
    names = {}
    for k in bins:
        n = f"ev_m{abs(k)}" if k < 0 else f"ev_p{k}"
        d[n] = ((d["rel_q"] == k) & (d["country"] == unit)).astype(int)
        names[n] = k
    r = _fit(d, y, list(names))
    # Parallel-trends test: leads before the reference quarter (the binned
    # endpoint excluded) jointly zero.
    leads = [n for n, k in names.items() if EVENT_MIN < k < REF_PERIOD]
    w = r.wald_test(formula=", ".join(f"{n} = 0" for n in leads))
    return names, r, w


def event_study(panel: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    z = stats.norm.ppf(0.975)
    coefs, tests = [], []
    controls = [c for c in panel["country"].unique() if c != "Iran"]
    for y in OUTCOMES:
        names, r, w = _event_study_one(panel, y, "Iran")

        # Placebo event studies: each comparison country as if treated (Iran dropped)
        no_iran = panel[panel["country"] != "Iran"]
        placebo_b, placebo_w = {}, []
        for c in controls:
            pn, pr, pw = _event_study_one(no_iran, y, c)
            placebo_b[c] = {k: pr.params[n] for n, k in pn.items()}
            placebo_w.append(float(pw.stat))
        pb = pd.DataFrame(placebo_b)                     # rows: rel_q, cols: country

        for n, k in names.items():
            b, se = r.params[n], r.std_errors[n]
            coefs.append({"outcome": y, "rel_q": k, "coef": b, "se": se,
                          "ci_low": b - z * se, "ci_high": b + z * se,
                          "placebo_min": pb.loc[k].min(), "placebo_max": pb.loc[k].max()})
        coefs.append({"outcome": y, "rel_q": REF_PERIOD, "coef": 0.0, "se": 0.0,
                      "ci_low": 0.0, "ci_high": 0.0, "placebo_min": 0.0, "placebo_max": 0.0})

        # Short-run (first year after Nov 2018) and longer-run (years 2-4) averages
        V = r.cov
        def lincomb(ns):
            a = pd.Series(0.0, index=r.params.index); a[ns] = 1 / len(ns)
            return float(a @ r.params), float(np.sqrt(a @ V @ a))
        sr = [n for n, k in names.items() if 0 <= k <= 3]
        lr = [n for n, k in names.items() if 4 <= k < EVENT_MAX]
        ant = [n for n, k in names.items() if REF_PERIOD < k < 0]
        (b_sr, se_sr), (b_lr, se_lr), (b_an, se_an) = lincomb(sr), lincomb(lr), lincomb(ant)
        w_all = np.array(placebo_w + [float(w.stat)])
        tests.append({"outcome": y,
                      "pretrend_wald_stat": float(w.stat), "pretrend_df": int(w.df),
                      "pretrend_p_dk": float(w.pval),
                      "pretrend_permutation_p": float((w_all >= float(w.stat) - 1e-9).mean()),
                      "anticipation_coef": b_an, "anticipation_se": se_an,
                      "short_run_coef": b_sr, "short_run_se": se_sr,
                      "short_run_pct": 100 * (np.exp(b_sr) - 1),
                      "long_run_coef": b_lr, "long_run_se": se_lr,
                      "long_run_pct": 100 * (np.exp(b_lr) - 1)})
    return (pd.DataFrame(coefs).sort_values(["outcome", "rel_q"]).reset_index(drop=True),
            pd.DataFrame(tests))


def descriptives(panel: pd.DataFrame) -> pd.DataFrame:
    p = panel.assign(period=np.where(panel["date"] < "2018-11-01", "Pre (2016-01 to 2018-10)",
                                     "Post (2018-11 to 2024-12)"))
    out = (p.groupby(["country", "period"])[["imports", "exports"]].mean().round(1)
             .unstack("period"))
    out.columns = [f"{v} mean, {per} (USD m)" for v, per in out.columns]
    return out.reset_index()


def main() -> None:
    panel = load_panel()
    descriptives(panel).to_csv(TABLES / "table1_descriptives.csv", index=False)
    did = did_table(panel)
    did.to_csv(TABLES / "table2_did.csv", index=False)
    pl, perm = placebo_in_space(panel)
    pl.to_csv(TABLES / "placebo_estimates.csv", index=False)
    perm.to_csv(TABLES / "table3_permutation_inference.csv", index=False)
    es, tests = event_study(panel)
    es.to_csv(TABLES / "event_study_coefficients.csv", index=False)
    tests.to_csv(TABLES / "table4_pretrends_short_long_run.csv", index=False)
    print(did.round(3).to_string(index=False))
    print(perm.round(3).to_string(index=False))
    print(tests.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
