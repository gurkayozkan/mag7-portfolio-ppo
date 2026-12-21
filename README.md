# Explainable reinforcement learning for portfolio allocation

**Can weekly rebalancing improve risk-adjusted returns after trading costs?** This study compares four Proximal Policy Optimization (PPO) policies on the Magnificent Seven. It then uses SHAP to explain how the selected policy allocated capital and which signals contributed to realized returns.

[Open the executed notebook](Mag7_PPO.ipynb) · [Read the final report](docs/Mag7_PPO_Report.pdf) · [Explore the results](#compare-strategies) · [Run the study](docs/setup.md) · [Understand the design](docs/method.md)

**Teni Demirer & Gürkay Özkan**<br>
Boğaziçi University · MSc in Financial Engineering · Graduation project, December 2026<br>
Supervisor · Mehmet Yasin Ulukuş

## What the study found

Macro PPO earned **145.37%** after costs over 114 weeks, **9.73 percentage points** above weekly equal weighting. Momentum earned more but lost over a third of its value from peak to trough. Macro's drawdown was close to that of equal weighting.

![Growth of one dollar and drawdowns for Macro PPO, equal weight and momentum. All three fell sharply in early 2025.](docs/performance.png)

*Figure 3 from the report · 20 October 2023 through 26 December 2025 · Wealth after fees*

| Strategy | Validation Sharpe | Net return | Annualized Sharpe | Max drawdown |
|:--|--:|--:|--:|--:|
| Market PPO | 1.136 | 143.45% | 1.778 | −25.58% |
| **Macro PPO** | **1.158** | **145.37%** | **1.779** | **−25.59%** |
| Full PPO | 1.122 | 129.42% | 1.695 | −26.01% |
| Relative PPO | 1.122 | 128.19% | 1.681 | −26.18% |
| Original PPO, seed 0 | — | 127.17% | 1.696 | −25.31% |
| Equal weight | — | 135.64% | 1.719 | −26.22% |
| Buy and hold | — | 133.08% | 1.630 | −28.07% |
| Momentum | — | 155.87% | 1.633 | −34.29% |

*Source · Table 2 of the final report. Returns are cumulative and net of trading costs. A dash marks a strategy outside the selection pool.*

Only the first four rows entered model selection. Macro won on validation Sharpe. Its subsequent Sharpe advantage over equal weighting was **+0.0606** using unrounded returns. The 95% paired block bootstrap interval **[−0.0128, +0.1286]** includes zero. The study leaves open whether this advantage would persist.

## Compare strategies

The [performance table](results/performance.csv) and [SHAP attribution](results/attribution.csv) are transcribed from Tables 2 and 3. Download and extract the repository or clone it, then open a terminal in its root. These checks use only Python's standard library.

```bash
python tools/review.py
python tools/review.py --strategy "Macro PPO" --against Momentum
```

Use any two names from the table. The first command checks the validation winner and attribution total, then compares Macro with equal weighting. Subtracting rounded Sharpe ratios gives +0.060. Recomputing the bootstrap requires the underlying weekly returns.

## What drove the trades?

Twelve-week returns moved target weights the most, by 1.115 percentage points on average in absolute terms. Volatility contributed more to the gross return difference, at 1.528 basis points per week. The size of a trade and its payoff answer different questions. [Follow the first Apple trade](docs/method.md#the-first-order) to see how timing affects that distinction.

## Reproduce the experiment

All ten frozen inputs are in [data](data/). After installation, the study runs offline on CPU. No API key or external drive is required. Read the [setup guide](docs/setup.md) for Windows, macOS, Linux, GitHub Codespaces and GitHub Actions.

```bash
python tools/verify.py
python tools/run.py
```

The first command checks the archive against the recorded hashes. The second trains 110 policies and writes a new executed notebook under `runs/`. Use `python tools/run.py --lab` for an interactive copy.

| In the [notebook](Mag7_PPO.ipynb) | What to look for |
|---|---|
| §§1–4 | Data alignment, features, trading environment and PPO training |
| §§5–7 | Walk-forward selection, performance, 2026 replay and holdings |
| §8 | Fee sensitivity and paired bootstrap intervals |
| §§9–11 | SHAP reconstruction, return attribution and interpretation |

The [experiment protocol](PROTOCOL.md) records the comparison rules. The notebook code and saved outputs, protocol, data and preparation code are unchanged from [the original study at 91170ce](https://github.com/gurkayozkan/mag7-portfolio-ppo/tree/91170ce03e06d32594e31d5162ea0fcf449f46c9). The accompanying PDF is the December 2026 final report.

The seven stocks were selected retrospectively and the authors had previously examined these periods. Treat the results as historical evidence for this universe. The report documents additional limitations and the authors’ use of Codex.
