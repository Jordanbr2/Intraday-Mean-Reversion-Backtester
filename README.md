# Mean Reversion Backtester

A Python backtester that turns intraday price data into simulated long and short trades. The default example uses **15-minute SPY bars** and reports trades, fees, returns and drawdown with VectorBT.

[Strategy code](MeanReversionStrategy.py) · [Regression tests](test_mean_reversion.py) · [TradingView variant](backTesting.pine) · [MetaTrader 5 prototype](liveTrade.mq5)

## A bug worth testing: moving exit targets

A long position opened at 100 with an average true range (ATR) of 1 should have a stop at 99 and a target at 102. The original code recalculated the target on every bar. With ATR still at 1, a close at 103 moved the target to 105 instead of triggering an exit.

The [Python backtest](MeanReversionStrategy.py#L91-L112) now gives VectorBT the stop and target distances at entry. The [regression tests](test_mean_reversion.py#L25-L39) check all four long/short exit cases and verify that changing ATR after entry does not move the target.

## Run locally

From the repository root, use Python 3.12. The tests use synthetic data and need no network access after installation. The backtest downloads recent prices from Yahoo Finance.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install yfinance==1.9.0 pandas==2.3.3 numpy==2.2.6 pandas-ta==0.4.71b0 vectorbt==1.0.0 plotly==6.3.1
python -m unittest -v
python MeanReversionStrategy.py
```

On Windows PowerShell, use `.venv\Scripts\Activate.ps1` instead of the `source` command.

## How the Python backtest works

1. **Prepare data.** Flatten the downloaded columns, validate open, high, low and close fields and calculate EMA(50), RSI(14) and ATR(14) before filtering to 08:00–11:30 Toronto time.
2. **Generate signals.** A low more than 1.5 ATR below the EMA with RSI below 50 signals a long entry. A high more than 1.5 ATR above the EMA with RSI above 50 signals a short entry.
3. **Simulate trades.** Size positions using a fixed fraction of starting capital divided by the stop distance. Check closing prices against a 1 ATR stop and a 2 ATR target. The simulation includes fees and slippage.

## Reading the results

The Python script uses a rolling 60-day download, so results change over time. The session filter removes bars outside the window; it does not force positions to close at 11:30. The sizing formula targets a risk amount, not a maximum loss or a limit on exposure. VectorBT omits frequency-dependent metrics such as Sharpe when no frequency is set.

The Pine Script and MQL5 files use different thresholds and execution rules. They are separate experiments, not equivalent implementations of the Python backtest. The [original screenshot](backtestingResults.png) predates the exit fix.

[Original project notes](https://docs.google.com/document/d/1NklvukPeGrMNjmrSPWzegBdigwNDbJ0vd90vO3n9wXQ/) · Developed with AI assistance.
