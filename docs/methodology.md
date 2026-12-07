# Methodology & verification notes

## Research design

A long-horizon U.S. university endowment case study evaluating a rule-based 13-equity portfolio against the Russell 3000. Selection uses best-in-class ESG screening with controversial-sector exclusions. The evaluation spans 65 month-end prices (January 2021–May 2026), producing 64 monthly returns (February 2021–May 2026).

## Data provenance

- Daily price panel for 13 U.S. equities from 4 January 2021 to 12 June 2026. Corporate-action and dividend adjustments are not independently certified.
- LSEG Russell 3000 price history exported in a workbook with `Exchange Date` / `Close` headers (instrument .RUA). The incomplete June 2026 observation is excluded.
- LSEG ESG score and holdings selection metadata were used to derive portfolio-level average ESG score and sector counts. Per-security licensed extracts are not republished.

## Monthly mechanics

1. Read 13 daily stock price series and pick the last recorded trading observation of each calendar month.
2. Resample the LSEG benchmark to month-end and enforce last analyzed month **2026-05**.
3. Align months across securities and index; calculate simple monthly security returns `P_t/P_(t−1) − 1`.
4. Average the 13 returns each month, with equal weights `1/13` (rebalancing assumption).
5. Compute benchmark monthly returns from adjacent month-end index closes.
6. Compound the portfolio and benchmark returns to growth-of-$1 series, starting at 1.
7. Compute returns, volatility, drawdown, tracking error and portfolio mean ESG score.

## Reported definitions

- Compounded annualized return: `product(1+r)^(12/T) − 1`.
- Volatility: sample standard deviation of monthly returns × `sqrt(12)`.
- Original paper's reported “Sharpe” is **compounded annualized return / annualized volatility** with zero risk-free assumption. It should not be confused with the conventional annualized mean excess return divided by volatility.
- Maximum drawdown: minimum of `NAV / running_peak_NAV − 1` with the initial unit wealth included.
- Tracking error: sample standard deviation of portfolio minus benchmark monthly returns × `sqrt(12)`.
- Mean ESG score: arithmetic mean of 13 holdings' ESG score under equal weights.

## Validation & limitations

Independent re-computation with the supplied source files matched published metrics to rounding precision: 14.74% vs 13.03% annualized return, 16.72% vs 15.70% annualized volatility, 0.882 vs 0.830 reported ratio, −16.13% vs −25.48% max drawdown and 10.39% tracking error.

These are retrospective backtests of later-chosen holdings, vulnerable to **look-ahead bias** and **survivorship bias**. They are **not** an unbiased point-in-time investment simulation. The return basis may mix dividend-adjusted and price-only data; this requires verification before institutional use. Monthly turnover and transaction costs are omitted. An equal-weight 13-stock portfolio starts with ~7.69% per name, which would violate any binding 5% max position constraint if one applied. No binding numerical 5% cap is established for this final model.

No licensed raw LSEG prices or per-company ESG data are included in this repository. Local execution requires appropriately licensed inputs. The distributed code is tested on synthetic arrays; complete source-model execution requires the private inputs.
