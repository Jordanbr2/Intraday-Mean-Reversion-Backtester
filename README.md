# Intraday Mean Reversion Backtester

This **Python backtester** uses VectorBT to simulate long and short trades on 15-minute SPY bars. It sizes each position from a risk budget, sets exit levels at entry and accounts for fees and slippage.

[Strategy code](MeanReversionStrategy.py) · [Regression tests](test_mean_reversion.py) · [Run locally](#run-locally)

## Engineering highlights

- **Market data pipeline.** [pandas and pandas-ta](MeanReversionStrategy.py#L26-L73) handle Yahoo Finance’s multi-level columns, validate price fields and calculate indicators before filtering to the 08:00–11:30 Toronto session.
- **Vectorized signals.** [Long and short entries](MeanReversionStrategy.py#L80-L89) use a band around the 50-period exponential moving average (EMA). The band extends 1.5 times the 14-period average true range (ATR) on either side. A 14-period relative strength index (RSI) filters the signals: below 50 for longs, above 50 for shorts.
- **Risk-based sizing.** The [position size](MeanReversionStrategy.py#L75-L78) equals the risk budget divided by the distance to the stop. The [VectorBT simulation](MeanReversionStrategy.py#L91-L112) fixes the stop at 1 ATR and the profit target at 2 ATR using the ATR at entry.
- **Offline verification.** [Five tests](test_mean_reversion.py) cover both exit types in both directions, position sizing, invalid signals and the full pipeline with a mocked market data download.

## What happens when volatility changes mid-trade?

The [exit regression test](test_mean_reversion.py#L37-L39) opens a long position at 100 with an ATR of 1. That sets the stop at 99 and the target at 102. The expected order sequence is:

| Bar | Close | ATR | Expected action |
| --- | ---: | ---: | --- |
| Entry | 100 | 1.0 | Buy |
| Next | 101 | 0.2 | Hold |
| Final | 102 | 5.0 | Sell at the original target |

The assertion checks the exact order timestamps: bars `0` and `2`. This verifies that the target stays fixed even as volatility changes.

## Run locally

Use Python 3.12. The tests run offline after installation. The default backtest downloads the latest 60 days of SPY data and prints trade counts, fees, returns and drawdown.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install yfinance==1.9.0 pandas==2.3.3 numpy==2.2.6 pandas-ta==0.4.71b0 vectorbt==1.0.0 plotly==6.3.1
python -m unittest -v
python MeanReversionStrategy.py
```

On Windows PowerShell, replace the `source` line with `.venv\Scripts\Activate.ps1`.

## Related work

[TradingView strategy in Pine Script](backTesting.pine) · [MetaTrader 5 prototype in MQL5](liveTrade.mq5) · [Project notes](https://docs.google.com/document/d/1NklvukPeGrMNjmrSPWzegBdigwNDbJ0vd90vO3n9wXQ/)

*Developed with AI assistance.*
