# Data

## `raw/comtrade_china_monthly_2016_2024.csv`

Downloaded from the UN Comtrade public API (`/public/v1/preview/C/M/HS`) by `src/fetch_comtrade.py`. The query was:

- Reporter: China (156)
- Partners: the 10 countries below
- Flows: M, X
- Commodity: `TOTAL`
- Period: 2016-01 to 2024-12, one month per request

Only the aggregate rows are kept: all customs procedures (`C00`), all modes of transport (`0`) and no second partner (`0`).

| Column | Description |
|---|---|
| `period` | Month, `YYYYMM` |
| `partner_code` | UN M49 code of the partner country |
| `flow` | `M` = China's imports from the partner (CIF), `X` = China's exports to the partner (FOB) |
| `value_usd` | Trade value, current US dollars (Comtrade `primaryValue`) |

| Code | Country | Role |
|---|---|---|
| 364 | Iran | treated |
| 368 | Iraq | comparison |
| 682 | Saudi Arabia | comparison |
| 784 | United Arab Emirates | comparison |
| 512 | Oman | comparison |
| 414 | Kuwait | comparison |
| 792 | Turkey | comparison |
| 586 | Pakistan | comparison |
| 398 | Kazakhstan | comparison |
| 818 | Egypt | comparison |

## `processed/panel_monthly.csv`

Built by `src/build_panel.py`. It has one row per country and month.

| Column | Description |
|---|---|
| `country`, `date` | Panel identifiers (`date` = first day of the month) |
| `imports`, `exports`, `total` | Trade values in million USD |
| `ln_imports`, `ln_exports`, `ln_total` | Natural logs of the above |
| `treated` | 1 for Iran |
| `post` | 1 from 2018-11 (re-imposition of US sanctions) |
| `treat_post` | `treated × post` |
| `post_announce` | 1 from 2018-05 (US exit from the JCPOA) |
| `rel_month`, `rel_q` | Months / quarters relative to 2018-11 (`rel_q` binned to [−10, 16]) |
| `month_of_year`, `t` | Calendar month; linear time index |
| `month_in_source` | Whether the month exists in the Comtrade extract |
