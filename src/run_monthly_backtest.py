#!/usr/bin/env python3
"""Backtest a 13-stock equal-weight ESG portfolio against a benchmark.

Input price files are local and are intentionally not distributed.
Example:
python src/run_monthly_backtest.py --portfolio "portfolio_prices(2).csv" --benchmark-xlsx "Price History.xlsx" --holdings "clean_holdings(1).csv" --end-month 2026-05
"""
from __future__ import annotations
import argparse
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def benchmark_from_xlsx(path):
    """Parse LSEG monthly workbook; skip any metadata before Exchange Date/Close."""
    from openpyxl import load_workbook
    wb = load_workbook(path, data_only=True, read_only=True)
    ws = wb.worksheets[0]
    found = False
    rows = []
    for row in ws.iter_rows(values_only=True):
        d = row[0] if len(row) else None
        val = row[1] if len(row) > 1 else None
        if str(d).strip() == "Exchange Date" and str(val).strip() == "Close":
            found = True
            continue
        if not found or d is None or val is None:
            continue
        try:
            if isinstance(d, (int, float)):
                d = datetime(1899, 12, 30) + timedelta(days=float(d))
            d = pd.to_datetime(d)
            val = float(val)
            if np.isfinite(val) and val > 0:
                rows.append((d, val))
        except (ValueError, TypeError, OverflowError):
            continue
    if not found or not rows:
        raise ValueError("Missing or empty LSEG Exchange Date/Close table")
    return pd.Series(dict(rows), name="Benchmark").sort_index()


def benchmark_from_csv(path):
    df = pd.read_csv(path)
    date_col = next((x for x in df.columns if x.lower().strip() in ("date","exchange date")), None)
    close_col = next((x for x in df.columns if x.lower().strip() in ("close","benchmark")), None)
    if not date_col or not close_col:
        raise ValueError("Benchmark CSV needs Date and Close (or Benchmark)")
    return pd.Series(pd.to_numeric(df[close_col], errors="coerce").values,
                     index=pd.to_datetime(df[date_col]), name="Benchmark").dropna().sort_index()


def metrics(monthly_returns):
    """Metrics preserving the course's disclosed compounded-return Sharpe proxy."""
    r = pd.Series(monthly_returns).dropna()
    if len(r) < 2:
        raise ValueError("At least two monthly returns required")
    wealth = (1 + r).cumprod()
    wealth_start = pd.concat([pd.Series([1.0]), wealth.reset_index(drop=True)], ignore_index=True)
    annualized = float(wealth.iloc[-1] ** (12 / len(r)) - 1)
    volatility = float(r.std(ddof=1) * np.sqrt(12))
    return {
        "annualized_compounded_return": annualized,
        "annualized_volatility": volatility,
        "coursework_sharpe_proxy": annualized / volatility if volatility else float("nan"),
        "maximum_drawdown": float((wealth_start / wealth_start.cummax() - 1).min()),
        "terminal_wealth": float(wealth.iloc[-1]),
        "monthly_return_count": len(r),
    }


def run(portfolio_path, benchmark_series, holdings_path, end_month, outdir):
    portfolio = pd.read_csv(portfolio_path, parse_dates=["Date"]).set_index("Date").sort_index()
    if portfolio.index.has_duplicates:
        raise ValueError("Duplicate portfolio price dates")
    portfolio = portfolio.apply(pd.to_numeric, errors="coerce")
    if len(portfolio.columns) != 13:
        raise ValueError(f"Expected 13 holdings; found {len(portfolio.columns)}")
    cutoff = pd.Period(end_month, freq="M")
    portfolio = portfolio.loc[portfolio.index.to_period("M") <= cutoff]
    benchmark = benchmark_series.loc[benchmark_series.index.to_period("M") <= cutoff]
    port_month = portfolio.resample("ME").last()
    benchmark_month = benchmark.resample("ME").last()
    common = port_month.join(benchmark_month, how="inner").dropna()
    if len(common) < 3:
        raise ValueError("Insufficient overlapping monthly observations")
    asset_columns = list(portfolio.columns)
    price_returns = common[asset_columns].pct_change().iloc[1:]
    benchmark_returns = common["Benchmark"].pct_change().iloc[1:]
    if price_returns.isna().any().any():
        raise ValueError("Incomplete monthly prices")
    portfolio_returns = price_returns.mean(axis=1)
    result = pd.DataFrame({"ESG Portfolio": portfolio_returns, "Russell 3000": benchmark_returns})
    portfolio_metrics = metrics(portfolio_returns)
    benchmark_metrics = metrics(benchmark_returns)
    tracking_error = float((portfolio_returns - benchmark_returns).std(ddof=1) * np.sqrt(12))
    summary = pd.DataFrame({
        "metric": list(portfolio_metrics) + ["tracking_error"],
        "ESG Portfolio": list(portfolio_metrics.values()) + [tracking_error],
        "Russell 3000": list(benchmark_metrics.values()) + [float("nan")],
    })
    if holdings_path:
        holdings = pd.read_csv(holdings_path)
        if "ESG Score" in holdings.columns and len(holdings) == 13:
            summary.loc[len(summary)] = [
                "average_esg_score", float(pd.to_numeric(holdings["ESG Score"]).mean()), float("nan")]
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    result.to_csv(outdir / "monthly_returns.csv")
    summary.to_csv(outdir / "metrics.csv", index=False)
    wealth = (1 + result).cumprod()
    ax = wealth.plot(figsize=(10, 5), title="Cumulative performance — equal weight, monthly")
    ax.set_ylabel("Growth of $1")
    ax.set_xlabel("Month")
    ax.figure.tight_layout()
    ax.figure.savefig(outdir / "cumulative_performance.png", dpi=180)
    plt.close(ax.figure)
    initial = pd.DataFrame({c:[1.0] for c in result.columns}, index=[result.index[0] - pd.offsets.MonthEnd(1)])
    with_start = pd.concat([initial, wealth])
    drawdown = with_start / with_start.cummax() - 1
    ax = drawdown.plot(figsize=(10, 5), title="Portfolio and benchmark drawdowns — monthly")
    ax.set_ylabel("Drawdown")
    ax.set_xlabel("Month")
    ax.figure.tight_layout()
    ax.figure.savefig(outdir / "drawdown_profile.png", dpi=180)
    plt.close(ax.figure)
    print(summary.to_string(index=False))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--portfolio", required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--benchmark-xlsx")
    group.add_argument("--benchmark-csv")
    parser.add_argument("--holdings")
    parser.add_argument("--end-month", default="2026-05")
    parser.add_argument("--out-dir", default="outputs")
    args = parser.parse_args()
    benchmark = benchmark_from_xlsx(args.benchmark_xlsx) if args.benchmark_xlsx else benchmark_from_csv(args.benchmark_csv)
    run(args.portfolio, benchmark, args.holdings, args.end_month, args.out_dir)


if __name__ == "__main__":
    main()
