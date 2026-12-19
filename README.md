# What did PPO learn about the Magnificent Seven?

Financial Engineering graduation project. Our question is whether a long-only weekly allocation policy can beat equal weights after fees, and which information changes its decisions.

**Start with [the executed notebook](Mag7_PPO.ipynb).** Section 6 compares the policies, section 8 covers uncertainty and sections 9–10 explain the actual trades. [The protocol](PROTOCOL.md) records the design before these revised runs. The full evidence is retrospective, including the 2026 replay.

**Read [the six-page English report](output/pdf/Mag7_PPO_Report.pdf)** or [edit the LaTeX source](output/pdf/Mag7_PPO_Report.tex). The source builds with XeLaTeX or Tectonic using TeX Gyre Heros. All charts in the report are embedded in the source.

## Main finding

The validation-selected Macro ensemble earned 145.37% net from 20 October 2023 to 26 December 2025. The original seed-0 policy earned 127.17%, equal weight 135.64% and momentum 155.87%. The Sharpe gap against equal weight was +0.061 with a paired four-week block bootstrap interval of [?0.013, +0.129]. This leaves the long-run advantage uncertain. The 2026 replay covers 2 January to 6 November only.

## Run the experiment

1. Clone the repository, open its root in VS Code and select the Python environment you will use as your Jupyter kernel. The recorded run used Python 3.13.9 on CPU.
2. Run `python -m pip install -r requirements.txt` in that environment. The supplied ten CSVs are enough to run the notebook offline after setup.
3. Open `Mag7_PPO.ipynb`, restart the kernel and choose **Run All**. The default study trains 110 policies, including validation folds and the 2026 replay. Expect several minutes. Each seed is fixed. Floating-point results can vary slightly by platform. Trained policies stay in memory. Saved tables and charts can be read without running anything.

## What changes between experiments?

| Candidate | Additional inputs | Active count with holdings |
|---|---|---:|
| Market | Trailing 12-week return and volatility | 21 |
| Macro | Industrial production growth, change in real yields and NFCI | 24 |
| Full | Annual changes in sales and operating margin | 38 |
| Relative | Four-week return minus the seven-stock average | 45 |

All models use a next-close fill, fees of 10 basis points on every dollar bought or sold, and weekly net log wealth growth. Each candidate averages target weights across five seeds before trading a single portfolio. The reference uses the Full policy with seed 0. The score for choosing a model is Sharpe over the combined walk-forward validation path. The three benchmarks share the same dates and fee rules.

## Data and provenance

- [Weekly adjusted prices](data/) are the seven frozen team CSVs in [Alpha Vantage weekly adjusted format](https://www.alphavantage.co/documentation/#weeklyadj). The study starts with a 2014 lookback and ends on 6 November 2026.
- [Macro and sales](data/model2_weekly_inputs.csv), [operating income](data/model3_weekly_margin.csv) and [2026 inputs](data/model3_forward_inputs.csv) include the source dates used to check availability. INDPRO and NFCI use [ALFRED](https://alfred.stlouisfed.org/) snapshots. [DFII10](https://fred.stlouisfed.org/series/DFII10) availability is approximated by the next quotation day. [SEC company facts](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) use the first reports for each quarter.
- [Preparation script](data/prepare_model2_data.py) documents how those tables were constructed. To rebuild them, run the following in a separate checkout. These commands replace CSVs, and upstream data or download forms may change. The optional EPS mode is outside this experiment.

```sh
python data/prepare_model2_data.py data/.history --download
python data/prepare_model2_data.py data/.history --margin
python data/prepare_model2_data.py data/.replay --forward --download
```

## Earlier work

The [submitted seed-0 notebook](https://github.com/gurkayozkan/mag7-portfolio-ppo/blob/38a3f4c/Mag7_PPO.ipynb) and [earlier A/B/C pilot](https://github.com/gurkayozkan/mag7-portfolio-ppo/blob/106587b/BASLANGIC.ipynb) remain in Git history. The old pilot used different training dates and budgets. Compare matched rows in section 6 before attributing a difference to the policy design.
