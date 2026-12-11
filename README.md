# Sanctions and China–Iran Trade: A Difference-in-Differences and Event-Study Analysis

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License: MIT](https://img.shields.io/badge/license-MIT-green) ![Data: UN Comtrade](https://img.shields.io/badge/data-UN%20Comtrade-lightgrey)

How did the 2018 re-imposition of US secondary sanctions affect China's trade with Iran, and how did the effect evolve over the short and the long run?

This repository estimates the causal effect of the sanctions on China's monthly imports from and exports to Iran. It uses a two-way fixed-effects difference-in-differences (DiD) design and an event study, with nine regional trading partners of China as the comparison group. It is a methods pilot for Study 3 of my doctoral research proposal on how disruptive institutional events reshape cross-border trade.

## Key findings

![Event study](output/figures/fig2_event_study.png)

*Figure 2. Quarterly event-study estimates relative to Feb–Apr 2018. The shaded grey band shows the range of estimates obtained when each of the nine comparison countries is treated as a placebo. The light vertical band marks the anticipation window between the US exit from the JCPOA (May 2018) and the re-imposition of sanctions (Nov 2018).*

1. **Large and persistent decline.** Relative to the comparison countries, China's imports from Iran fell by about 78% and its exports to Iran by about 65% (baseline DiD; log-point estimates −1.50 and −1.05). Iran's estimate is the most negative of all ten countries for every outcome.
2. **Different dynamics for imports and exports.**
   - **Exports** dropped at once: −51% on average in the first year.
   - **Imports** declined gradually: −39% in the first year and −77% in years 2–4. This pattern is consistent with the temporary oil-import waivers granted to China until May 2019.
3. **Anticipation.** Trade was already about 16–17% lower in the two quarters between the May 2018 announcement and the November 2018 re-imposition.
4. **Pre-trends.** Before the announcement, Iran's estimates for imports lie inside the placebo range in every quarter. For exports they lie inside it in 5 of 7 quarters; in the other two they sit just above it, slightly *above* the reference level. Taken jointly, the pre-period estimates are typical of the placebo countries (permutation p = 0.4 for imports and 0.8 for exports).

## Data

| | |
|---|---|
| Source | [UN Comtrade](https://comtradeplus.un.org/) public API, commodity code `TOTAL` (all HS goods) |
| Reporter | China (mirror statistics; Iran does not report monthly data to Comtrade) |
| Partners | **Iran** (treated); Iraq, Saudi Arabia, UAE, Oman, Kuwait, Turkey, Pakistan, Kazakhstan, Egypt (comparison) |
| Frequency and period | Monthly, Jan 2016 – Dec 2024 (Comtrade holds China's monthly HS data from 2016) |
| Unit | Customs value in US dollars (imports CIF, exports FOB) |
| Panel | 10 countries × 108 months = 1,080 observations, balanced, no missing values |

`data/raw/` holds the extract exactly as downloaded by `src/fetch_comtrade.py`. See [`data/README.md`](data/README.md) for the variable dictionary.

![Trends](output/figures/fig1_trade_trends.png)

*Figure 1. China's trade with Iran and with the comparison countries, each indexed to its 2017 average (3-month moving average, log scale).*

## Empirical strategy

**Difference-in-differences** for country *i* and month *t*:

$$\ln(\text{Trade}_{it}) = \alpha_i + \lambda_t + \beta\,(\text{Iran}_i \times \text{Post}_t) + \varepsilon_{it}$$

- $\alpha_i$ are country fixed effects and $\lambda_t$ are month fixed effects. The month effects absorb shocks common to all partners, such as COVID-19, the Chinese New Year and global commodity prices.
- $\text{Post}_t = 1$ from November 2018.
- $100(e^{\beta}-1)$ is the percentage effect.

**Event study**, with quarters relative to November 2018 (binned at −10 and +16):

$$\ln(\text{Trade}_{it}) = \alpha_i + \lambda_t + \sum_{k \neq -3} \beta_k\,\text{Iran}_i \times \mathbb{1}[q_t - q^* = k] + \varepsilon_{it}$$

The reference quarter is −3 (Feb–Apr 2018), the last full quarter before the May 2018 announcement. Quarters −2 and −1 form an anticipation window.

- **Short-run effect:** the average of $\beta_0 \dots \beta_3$ (the first year).
- **Long-run effect:** the average of $\beta_4 \dots \beta_{15}$ (years 2–4).
- **Parallel trends:** a joint test that the leads $\beta_{-9} \dots \beta_{-4}$ are zero.

**Inference with one treated unit.** With a single treated country, cluster-robust standard errors are not reliable (Conley & Taber, 2011; MacKinnon & Webb, 2017). I therefore report two kinds of inference:

- **Driscoll–Kraay standard errors**, which are robust to cross-sectional dependence and to serial correlation up to 12 months.
- **Placebo-in-space permutation inference.** Every regression is re-estimated nine times, each time assigning the treatment to one comparison country instead of Iran. The p-value is Iran's rank among all ten estimates. With ten units the smallest possible p-value is 0.10.

## Results

**Table 1. Difference-in-differences estimates** (log points; Driscoll–Kraay SE in parentheses; percentage effect in brackets)

| Specification | Imports from Iran | Exports to Iran | Total trade |
|---|---|---|---|
| (1) Baseline TWFE | -1.504*** (0.232)<br>[-78%] | -1.045*** (0.103)<br>[-65%] | -1.271*** (0.162)<br>[-72%] |
| (2) + country × calendar-month FE | -1.506*** (0.241)<br>[-78%] | -1.046*** (0.109)<br>[-65%] | -1.273*** (0.168)<br>[-72%] |
| (3) + country linear trends | -0.351 (0.244)<br>[-30%] | -0.609*** (0.111)<br>[-46%] | -0.483*** (0.168)<br>[-38%] |
| (4) Treatment from May 2018 announcement | -1.446*** (0.247)<br>[-76%] | -1.028*** (0.108)<br>[-64%] | -1.230*** (0.174)<br>[-71%] |
| Permutation p (placebo-in-space) | 0.10 | 0.10 | 0.10 |

N = 1,080 country-months. \*\*\* p < 0.01 (Driscoll–Kraay). The permutation p-value refers to specification (1).

**Table 2. Dynamic effects and pre-trend tests** (from the event study)

| Outcome | Anticipation (q −2, −1) | Short run (year 1) | Long run (years 2–4) | Pre-trend p (DK) | Pre-trend p (permutation) |
|---|---|---|---|---|---|
| Imports from Iran | -0.17 (0.04) | -0.50 (0.03) [-39%] | -1.45 (0.02) [-77%] | 0.000 | 0.4 |
| Exports to Iran | -0.16 (0.02) | -0.72 (0.02) [-51%] | -0.97 (0.02) [-62%] | 0.000 | 0.8 |
| Total trade | -0.17 (0.02) | -0.60 (0.02) [-45%] | -1.26 (0.01) [-72%] | 0.000 | 0.1 |

**How to read the pre-trend tests.** The Driscoll–Kraay Wald test rejects flat pre-trends for Iran. With only ten countries, however, it over-rejects: for imports, 3 of the 9 placebo countries have a *larger* pre-trend statistic than Iran, and for exports 7 of 9 do. The permutation test ranks Iran's statistic among all ten, and it finds nothing unusual for imports or exports. For total trade, Iran's pre-period deviation is the largest of the ten (p = 0.1). This is one reason the analysis focuses on imports and exports separately.

![Placebo](output/figures/fig3_placebo_in_space.png)

*Figure 3. Baseline DiD estimates with each country in turn as the treated unit.*

### Robustness and caveats

- **Country-specific linear trends (spec. 3)** shrink the estimates, and the imports estimate becomes insignificant. Unit-specific trends fitted over the whole sample absorb part of an effect that grows over time (Wolfers, 2006), so this specification is a conservative lower bound rather than the preferred estimate.
- **Mirror data.** Official Chinese customs data may understate actual imports from Iran, because a share of Iranian crude oil is widely reported to enter China declared under other origins. The estimates therefore measure the decline in *recorded* trade.
- **Comparison group.** The comparison countries are regional partners rather than a synthetic control. A natural extension is synthetic control or synthetic DiD (Arkhangelsky et al., 2021).

## Repository structure

```
iran-china-trade-event-study/
├── data/
│   ├── raw/          comtrade_china_monthly_2016_2024.csv   (as downloaded)
│   ├── processed/    panel_monthly.csv                      (analysis panel)
│   └── README.md     variable dictionary
├── src/
│   ├── config.py           sample, event dates, paths
│   ├── fetch_comtrade.py   download from the UN Comtrade API
│   ├── build_panel.py      cleaning, balanced panel, outcomes, event time
│   ├── analysis.py         DiD, event study, placebo/permutation inference
│   ├── plotting.py         figure functions
│   └── make_figures.py     draws output/figures
├── output/
│   ├── figures/
│   └── tables/
├── run_all.py
└── requirements.txt
```

## Reproduce

```bash
git clone https://github.com/Negin92/iran-china-trade-event-study.git
cd iran-china-trade-event-study
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py            # panel -> tables -> figures, from the shipped raw data
python run_all.py --fetch    # optional: re-download the raw data first (~10 min, rate-limited)
```

## References

- Arkhangelsky, D., Athey, S., Hirshberg, D. A., Imbens, G. W., & Wager, S. (2021). Synthetic difference-in-differences. *American Economic Review, 111*(12), 4088–4118.
- Conley, T. G., & Taber, C. R. (2011). Inference with "difference in differences" with a small number of policy changes. *Review of Economics and Statistics, 93*(1), 113–125.
- Driscoll, J. C., & Kraay, A. C. (1998). Consistent covariance matrix estimation with spatially dependent panel data. *Review of Economics and Statistics, 80*(4), 549–560.
- MacKinnon, J. G., & Webb, M. D. (2017). Wild bootstrap inference for wildly different cluster sizes. *Journal of Applied Econometrics, 32*(2), 233–254.
- Wolfers, J. (2006). Did unilateral divorce laws raise divorce rates? A reconciliation and new results. *American Economic Review, 96*(5), 1802–1820.

## Author

**Negin Salari**, MSc Marketing, University of Tehran · [ORCID 0009-0003-7295-6394](https://orcid.org/0009-0003-7295-6394)

Released under the MIT License. Trade data © United Nations, UN Comtrade Database.
