# Historical experiment protocol | 20 December 2026

This plan fixes the comparison before calculating the new runs. Both the team and the analyst have seen historical results, including 2026. No period here qualifies as a fresh confirmatory sample.

## Reference and decision rule

- Reproduce the supplied Mag7_PPO_Final_Single_Seed0.ipynb, SHA-256 80616470bd41d1232f492ea9f04d098fef0082881534a923db42258b017d963f. Keep its 459 training rows (2015-01-02 to 2023-10-13), 115 subsequent prices (2023-10-20 to 2025-12-26), 114 weekly returns, seed 0 and 38 observations. Record any discrepancies with the submitted output.
- Compare four nested PPO candidates. Market uses 12-week returns and volatility. Macro adds industrial production growth, the four-week change in real yields and NFCI. Full adds revenue growth and operating margin change. Relative adds each stock's four-week simple return minus the seven-stock mean. This last group tests whether short-term leadership adds information to the twelve-week signal.
- Use the same 38-slot network and zero out standardized omitted columns. Initialize the seven additional Relative inputs at zero and copy common parameters, with the same starting sampling state as Full. No seed selection. Average five deterministic target vectors (seeds 0 through 4) on the same current holdings, then execute one order. Measure individual policies separately.
- Select once by highest annualized zero-rate Sharpe on a continuous expanding-window validation path from 2020-01-03 through 2023-10-13. Refit at each calendar year's first decision using only dates strictly before it. Keep holdings and wealth across folds. Exact ties favor the simpler model in the order above. Show fold results and all variants. Fixed settings and no additional searches.
- Refit through 2023-10-13. Compare the selected policy, all variants, the original specification and benchmarks on the reference dates. The primary comparison is selected minus equal weight in net Sharpe. Also compare to seed 0. Report cumulative net returns, risk, concentration, trading and costs. Freeze the selection for a separate, previously inspected January 2 to November 6, 2026 replay after refitting through 2025. Each separate evaluation starts equally invested with USD 1 million.

## Mechanics and interpretation

- Keep the supplied PPO budget (eight passes rounded up to 64-step rollouts), hyperparameters, net log reward, deterministic evaluation, long-only softmax, delayed execution and self-financing 10 bp charge per side. No initial or terminal fee. Equal weight, buy and hold and top-three momentum share the calendar and cost rules.
- Fit scaling on training dates only. Require earlier release dates and matched filing periods. Treat real yield availability as a proxy. Replay costs at 0 and 25 bp without retraining.
- Estimate descriptive 95% percentile intervals with 5,000 paired moving-block samples of net weekly returns, block size four with two and eight as sensitivity checks. Use annualized arithmetic mean difference and Sharpe difference. Keep all weeks paired across strategies. Intervals condition on the fitted policies and historical sample.
- Use grouped Exact SHAP for executable targets in the main comparison, with 12 evenly spaced training observations from the corresponding policy. Check additivity, conservation across stocks and next-close execution. Separate reliance from performance using nested comparisons and an accounting decomposition of subsequent gross returns. No causal claims.
