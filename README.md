# 📈 Mean Reversion Algo Trading Strategy

## Brief Description / Motivation
This Mean-Reversion Strategy is designed using the assistance of AI tools to generate consistent returns by trading against short-term price overreactions caused by institutional activities.  
The strategy executes during the **London–New York overlap session (7:00 AM – 12:00 PM EST)**, anticipating price retracements back to their historical mean.  
It has been backtested on major forex pairs to assess performance.

## Technologies / Tools Used
- **Python / Pine Script / MQL5**  
- **Python Libraries:**  
  - `yfinance` → Market data  
  - `pandas` → Data manipulation  
  - `numpy` → Numerical calculations  
  - `pandas_ta` → Technical indicators (EMA, RSI, ADX, ATR)  
  - `vectorbt` → Backtesting and metric analysis  

## Getting Started / Usage
- **Python (tested on 3.12):** Run `python -m pip install yfinance pandas numpy pandas-ta vectorbt==1.0.0 plotly==6.3.1`, then `python MeanReversionStrategy.py`. Run `python -m unittest -v` for offline regression tests.
  - The Python example uses 15-minute SPY bars from 08:00 to 11:30 Toronto time. It checks closing prices against a stop of 1 ATR and a target of 2 ATR, both set at entry. Pine Script and MQL5 use different settings.
- **Pine Script:** Open `.pine` files in the TradingView Pine editor for backtesting  
- **MQL5:** Open `.mq5` files in MetaTrader 5 to backtest or run live trades  

## Results / Performance
The screenshot below predates the Python exit fix and does not show the corrected backtest.

![Historical backtest screenshot](https://github.com/Jordanbr2/Mean-Reversion-Algo-Trading/blob/289dd10f2f1b0384ae679228fd19a1b293224403/backtestingResults.png)
## Portfolio / Links 
- Full Portfolio (Ideation, Development, Code, Optimization, Reflection):  
[Portfolio Link](https://docs.google.com/document/d/1NklvukPeGrMNjmrSPWzegBdigwNDbJ0vd90vO3n9wXQ/)
