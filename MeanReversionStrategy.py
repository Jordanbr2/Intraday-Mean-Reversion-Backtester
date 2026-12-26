#Import modules
import yfinance as yf
import pandas_ta as ta
import pandas as pd
import vectorbt as vbt

#create class
class MeanReversionStrategy:
    def __init__(self, symbol, period, interval, ema_length, atr_length, rsi_length, risk_per_trade=0.01, initial_capital=100):
        self.symbol = symbol
        self.period = period
        self.interval = interval
        self.ema_length = ema_length
        self.atr_length = atr_length
        self.rsi_length = rsi_length
        self.risk_per_trade = risk_per_trade
        self.initial_capital = initial_capital

        # Load, validate, calculate indicators, then filter data
        self.data = self.load_data()
        self.validate_data()
        self.calculate_indicators()
        self.filter_data()

    def load_data(self):
        #Downloading the data
        data = yf.download(self.symbol, period=self.period, interval=self.interval, progress=False)
        if data.empty:
            raise ValueError("Failed to download data. Check symbol/parameters.")
        
        # Convert index to UTC time
        if data.index.tz is None:
            data.index = pd.to_datetime(data.index).tz_localize('UTC')
        else:
            data.index = data.index.tz_convert('UTC')
        
        # Flatten multi-index columns
        #Flatten to fix Error:Strategy execution failed: Data must be 1-dimensional
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = [f"{col[0]}_{col[1]}" for col in data.columns]
        
        return data

    def validate_data(self):
        # Expected column names (after flattening) 
        required_cols = [f"Open_{self.symbol}", f"High_{self.symbol}", f"Low_{self.symbol}", f"Close_{self.symbol}"]
        missing = [col for col in required_cols if col not in self.data.columns]
        if missing:
            raise ValueError(f"Missing columns: {missing}")

    def calculate_indicators(self):
        #get data
        close_col = f"Close_{self.symbol}"
        high_col = f"High_{self.symbol}"
        low_col = f"Low_{self.symbol}"
        
        # Calculate indicators using the full dataset
        self.data["EMA"] = ta.ema(self.data[close_col], length=self.ema_length)
        self.data["RSI"] = ta.rsi(self.data[close_col], length=self.rsi_length)
        self.data["ATR"] = ta.atr(high=self.data[high_col], low=self.data[low_col], close=self.data[close_col], length=self.atr_length)
        
        # Drop rows with missing indicator values to get proper alignment
        self.data.dropna(subset=["EMA", "RSI", "ATR"], inplace=True)

    def filter_data(self):
        #filtering data to trading hours 08:00-11:30 
        # Convert data to the Toronto timezone for filtering
        toronto_data = self.data.tz_convert("America/Toronto")
        toronto_data = toronto_data.between_time("08:00", "11:30")
        if toronto_data.empty:
            raise ValueError("No data after time filtering")
        # Convert filtered data back to UTC 
        self.data = toronto_data.tz_convert("UTC")

    def calculate_position_size(self, entry_price, sl_price):
        sl_distance = (entry_price - sl_price).abs()
        risk_amount = self.initial_capital * self.risk_per_trade
        return risk_amount / sl_distance.where(sl_distance > 0)

    def generate_signals(self):
        high = self.data[f"High_{self.symbol}"]
        low = self.data[f"Low_{self.symbol}"]
        ema = self.data["EMA"]
        rsi = self.data["RSI"]
        atr = self.data["ATR"]
        valid = (atr > 0) & (self.data[f"Close_{self.symbol}"] > 0)

        self.data["Long_Entry"] = valid & (low < ema - 1.5 * atr) & (rsi < 50)
        self.data["Short_Entry"] = valid & (high > ema + 1.5 * atr) & (rsi > 50)

    def backtest(self):
        self.generate_signals()
        close = self.data[f"Close_{self.symbol}"]
        atr = self.data["ATR"]
        size = self.calculate_position_size(close, close - atr)

        # VectorBT saves these percentages at entry, so later bars cannot move
        # the stop or target. Check closing prices only, as in the original.
        stop = atr.where((atr > 0) & (close > 0)) / close
        return vbt.Portfolio.from_signals(
            close=close,
            entries=self.data["Long_Entry"],
            short_entries=self.data["Short_Entry"],
            size=size,
            init_cash=self.initial_capital,
            sl_stop=stop,
            tp_stop=2 * stop,
            stop_entry_price="close",
            stop_exit_price="close",
            fees=0.0001,
            slippage=0.00005
        )

    def run(self):
        return self.backtest()

if __name__ == "__main__":
    try:
        #run strategy
        strategy = MeanReversionStrategy(
            symbol="SPY",  
            period="60d",
            interval="15m",
            ema_length=50,
            atr_length=14,
            rsi_length=14,
            risk_per_trade=0.01,
            initial_capital=100
        )
        portfolio = strategy.run()
        print("Backtest Results:")
        print(portfolio.stats())

    except Exception as e:
        print(f"Error: {str(e)}")
