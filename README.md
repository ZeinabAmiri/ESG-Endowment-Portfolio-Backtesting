# ESG Equity Portfolio & Backtesting | US University Endowment

**Academic group case · Sustainable Finance · Asset Management · Python · Portfolio Risk**

**Course:** ESG Investing and Asset Management, FH Wiener Neustadt (June 2026)  
**Group authors:** Deniz Bilgin · Dudzai Marufu · Zeinab Askari Nejad Amiri  
**Case:** Rule-based sustainable US equity portfolio for a long-horizon university endowment.

> **Portfolio disclosure:** This is a joint university assignment, not a live investment product. The figures are historical, simulated backtest outcomes, not forecast returns or proof that ESG screening caused outperformance. Group/publication rights should be confirmed before changing this repository from private to public.

## Executive summary

We constructed a **13-stock equal-weight U.S. equity portfolio**, using best-in-class ESG screening with exclusions of controversial activities, and evaluated it against the **Russell 3000**. Stock screening drew on LSEG ESG information; the benchmark history came from LSEG and the portfolio backtest used the supplied stock-price series.

- **Mandate:** long-horizon university endowment focused on financially material sustainability risks and risk-adjusted returns.
- **Portfolio:** 13 holdings in six sectors, each with a target weight of **1/13 (≈7.69%)** at monthly rebalancing.
- **Screening:** best-in-class ESG selection complemented by negative exclusions, acknowledging limitations in provider ratings.
- **Sample:** 65 monthly price observations, **January 2021–May 2026**; **64 monthly returns, February 2021–May 2026**.
- **Evaluation:** performance, drawdown and active risk relative to a broad U.S. equity benchmark.

## Reported and independently cross-checked results

| Measure | ESG Portfolio | Russell 3000 |
|---|---:|---:|
| Annualized compounded return | **14.74%** | 13.03% |
| Annualized monthly volatility | 16.72% | **15.70%** |
| Return/volatility ratio labeled “Sharpe” in coursework¹ | **0.882** | 0.830 |
| Maximum drawdown | **−16.13%** | −25.48% |
| Ending value of $1 | **$2.082** | $1.921 |
| Tracking error versus Russell 3000 | **10.39%** | — |
| Equally weighted average ESG score | **73.87** | not available |

¹ The original code divides **annualized compounded return** by annualized volatility with risk-free rate set to zero. This is *not* the conventional arithmetic excess-return Sharpe definition; reproduced as a disclosed coursework proxy.

These reported metrics were independently recalculated from the **supplied** daily holdings prices and LSEG monthly Russell 3000 workbook during portfolio preparation. The original paper's figures were reproduced to rounding precision. Input market data are not republished here.

## Performance visualizations

![Cumulative performance chart](figures/cumulative_performance.svg)

![Monthly drawdown profile](figures/drawdown_profile.svg)

The display charts are SVG reproductions of the validated 64-month performance and drawdown paths. The original local PNG exports remain in the private source backup. The ESG portfolio ended at a higher compounded value in the sample and experienced a shallower maximum drawdown. It also had slightly higher volatility and **substantial active risk** (10.39% tracking error). Historical outcomes do not establish causal attribution to ESG screening.

## Portfolio construction

| Sector | Holdings | Equal-weight allocation |
|---|---:|---:|
| Utilities | 4 | 30.77% |
| Capital Goods | 3 | 23.08% |
| Transportation | 2 | 15.38% |
| Energy | 2 | 15.38% |
| Software & Services | 1 | 7.69% |
| Technology Hardware & Equipment | 1 | 7.69% |

Utilities and Capital Goods together represent **53.85%** of the portfolio. A 13-name structure is concentrated relative to a broad benchmark and should not be portrayed as broad-market diversification.

## Run the backtest with your own local input files

The private repository deliberately **excludes** proprietary/possibly licensed LSEG market-data exports, per-security ESG scores and original group report/presentation pending sharing clearance.

Install the dependencies:

```bash
pip install -r requirements.txt
```

With the input files stored locally, execute:

```bash
python src/run_monthly_backtest.py --portfolio "portfolio_prices(2).csv" --benchmark-xlsx "Price History.xlsx" --holdings "clean_holdings(1).csv" --end-month 2026-05 --out-dir outputs
```

Alternatively, provide a two-column private benchmark CSV with `Date,Close` and use `--benchmark-csv`. The output directory contains monthly returns, computed metrics, cumulative performance and drawdown charts. No API credentials are required.

The built-in tests use **synthetic data only**:

```bash
python -m unittest discover -s tests -v
```

## Repository guide

```text
.
├── README.md
├── src/run_monthly_backtest.py
├── requirements.txt
├── data/summary_metrics.csv
├── data/sector_allocation.csv
├── docs/methodology.md
├── docs/attribution_and_data_rights.md
├── figures/cumulative_performance.svg
├── figures/drawdown_profile.svg
├── tests/test_backtest_math.py
└── .github/workflows/python-tests.yml
```

## Critical evaluation

1. **Look-ahead and survivorship bias:** Holdings chosen with later information are retrospectively tested over 2021–2026. A point-in-time selection universe and vintage ESG scores are needed to support an investable historical ESG strategy.
2. **Benchmark/price basis:** Verify dividend and corporate-action adjustments of equity prices versus the Russell 3000 **price** history for total-return consistency.
3. **Sector concentration:** Utilities and Capital Goods dominate; observed performance may reflect sector and factor allocation, not an ESG premium.
4. **Trading assumptions:** Monthly equal-weight rebalancing ignores commissions, taxes, price impact and implementation constraints.
5. **Risk calibration:** 10.39% tracking error is significant benchmark deviation.
6. **ESG score interpretation:** ESG ratings are relative management and disclosure indicators, not absolute measures of real-world environmental/social impact.

## Contribution and acknowledgements

Completed jointly by **Deniz Bilgin, Dudzai Marufu and Zeinab Askari Nejad Amiri**. The project involved investment-mandate design, ESG screening, portfolio construction, backtesting and evaluation. Individual workstream ownership should be described only where supported by individual records; the project is not represented as one person's sole work.

The submitted paper was dated **17 June 2026** and presentation **22 June 2026**. Group numbering differs across supplied documents, so attribution uses the named contributors.

**Academic analysis only. Not investment advice or a performance promise.**
