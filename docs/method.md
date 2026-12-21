# From a weekly signal to a portfolio return

[Overview](../README.md) · [Report, sections 2–7](Mag7_Final_Report_LM_v7.pdf) · [Setup](setup.md)

## Data available at the decision

The universe is AAPL, MSFT, AMZN, GOOGL, META, NVDA and TSLA. Prices from 2014 supply the initial lookback. The aligned panel spans 619 weekly dates from 2 January 2015 through 6 November 2026.

| Policy | Active inputs | Information added at this step |
|---|---:|---|
| Market | 21 | Each stock’s 12-week return, annualized 12-week volatility and current weight |
| Macro | 24 | Annual industrial production growth, four-week change in the 10-year real yield and financial conditions |
| Full | 38 | Annual growth in trailing four-quarter sales and annual change in operating margin for each firm |
| Relative | 45 | Each stock’s four-week return minus the seven-stock average |

The first three networks use 38 slots with inactive inputs set to zero. Relative starts the seven extra connections per first-layer unit at zero. Training statistics standardize the signals at each fit. Current weights enter as fractions.

The study uses weekly adjusted prices in Alpha Vantage format, historical [INDPRO](https://alfred.stlouisfed.org/series?seid=INDPRO) and [NFCI](https://alfred.stlouisfed.org/series?seid=NFCI) releases, [DFII10](https://fred.stlouisfed.org/series/DFII10) and [SEC Company Facts](https://www.sec.gov/edgar/sec-api-documentation). Only earlier filings and releases qualify. The real yield enters on the next quotation day. Today's revised series can change the backtest.

## Selection and evaluation

| Period | Procedure |
|---|---|
| 2015–2019 | Fit the first policies for 2020 decisions. |
| 3 Jan 2020 – 13 Oct 2023 | Expand the training window annually, carry holdings forward and rank policies on 197 pooled weekly returns. |
| 20 Oct 2023 – 26 Dec 2025 | Freeze policies refitted on 459 dates through 13 October. Compare 114 returns from 115 closes. |
| 2 Jan – 6 Nov 2026 | Refit through 2025 with the selected inputs. Macro returned 8.34% versus 5.22% over these separate 44 weeks. |

The actor and critic each use two hidden layers of 32 units. PPO learns from undiscounted weekly changes in log net wealth. The final 2023 fit uses 3,712 steps per seed. Each of five policies (seeds 0–4) clips seven scores to [−1, 1] and converts them to weights with softmax(3 × scores). Averaging deterministic weights yields one fully invested, long-only order.

## The first order

1. **20 October 2023** — The portfolio starts at $1 million in equal positions. Macro targets 12.53% for Apple. Its SHAP reference is 15.54%. Return signals reduce that weight by 2.18 percentage points and volatility adds 0.50 points. The remaining groups reduce it by about 1.32 points. Published components are rounded.
2. **27 October** — The original holdings absorb the first week's loss. The order fills at the close. A fee of 10 basis points per dollar bought or sold reduces wealth from $974,567.31 to $974,476.96.
3. **3 November** — The new positions earn their first gross weekly return of 7.25%. This is the first return attributable to the new weights.

The simulation cancels the final order and leaves holdings invested. Weekly equal weight resets to 1/7, buy and hold allows drift and momentum splits capital equally across the top three stocks by 12-week return.

## Reading the evidence

Annualized Sharpe equals √52 times mean weekly net return divided by its sample standard deviation, assuming a zero risk-free rate. The bootstrap resamples overlapping four-week blocks in pairs, truncates to 114 weeks and takes the 2.5th and 97.5th percentiles of 5,000 differences (seed 0). The individual Macro runs ranged from 118.54% to 154.60% on the same history.

Exact SHAP examines 64 combinations of six groups against 12 training observations for 113 orders. The absolute column in [Table 3](../results/attribution.csv) measures weight changes in percentage points. The signed column multiplies changes by subsequent stock returns. Including the reference allocation adds 0.518 bp/week and brings the total to 3.927 bp/week before fees and compounding. The blank cell has no corresponding feature importance. These explanations depend on the reference observations and do not establish causality.
