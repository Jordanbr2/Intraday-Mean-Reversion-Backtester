"""Offline regression tests for the Python backtest."""
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from MeanReversionStrategy import MeanReversionStrategy


class BacktestTests(unittest.TestCase):
    def simulate(self, side, prices, atr=None, capital=1000, risk=0.002):
        strategy = MeanReversionStrategy.__new__(MeanReversionStrategy)
        strategy.symbol = "SPY"
        strategy.initial_capital = capital
        strategy.risk_per_trade = risk
        strategy.data = pd.DataFrame({
            "Close_SPY": prices, "High_SPY": prices, "Low_SPY": prices,
            "EMA": 100, "RSI": [side] + [50] * (len(prices) - 1),
            "ATR": atr if atr is not None else 1.0,
        })
        strategy.data.loc[0, ["Low_SPY", "High_SPY"]] = [98, 102]
        return strategy.run()

    def test_long_and_short_exits(self):
        for rsi, exit_price, order in [(30, 103, "Buy"), (30, 99, "Buy"),
                                        (70, 98, "Sell"), (70, 101, "Sell")]:
            with self.subTest(rsi=rsi, exit_price=exit_price):
                pf = self.simulate(rsi, [100, exit_price])
                orders = pf.orders.records_readable
                self.assertEqual(len(orders), 2)
                self.assertEqual(orders.Side.iloc[0], order)
                self.assertNotEqual(orders.Side.iloc[1], order)
                self.assertEqual(pf.assets().iloc[-1], 0)
                self.assertAlmostEqual(orders.Price.iloc[1], exit_price, delta=0.01)

    def test_entry_atr_is_frozen(self):
        pf = self.simulate(30, [100, 101, 102], [1, 0.2, 5])
        self.assertEqual(pf.orders.records_readable.Timestamp.tolist(), [0, 2])

    def test_risk_and_capital(self):
        pf = self.simulate(30, [100, 103], capital=2000, risk=0.003)
        self.assertEqual(pf.init_cash, 2000)
        self.assertEqual(pf.orders.records_readable.Size.tolist(), [6, 6])

    def test_no_entry_for_zero_atr_or_neutral_rsi(self):
        self.assertEqual(len(self.simulate(30, [100, 103], [0, 1]).orders), 0)
        self.assertEqual(len(self.simulate(50, [100, 103]).orders), 0)

    def test_pipeline_with_synthetic_ohlc(self):
        index = pd.date_range("2025-01-02", periods=240, freq="15min", tz="America/Toronto")
        close = 100 + 3 * np.sin(np.arange(len(index)) / 4)
        data = pd.DataFrame({"Open": close, "High": close + 0.2,
                             "Low": close - 0.2, "Close": close}, index=index)
        data.columns = pd.MultiIndex.from_product([data.columns, ["SPY"]])
        with patch("MeanReversionStrategy.yf.download", return_value=data):
            strategy = MeanReversionStrategy("SPY", "60d", "15m", 50, 14, 14)
            pf = strategy.run()
        self.assertGreater(len(pf.orders), 0)
        self.assertEqual(pf.stats()["Start Value"], 100)
        times = strategy.data.index.tz_convert("America/Toronto")
        self.assertTrue(all(480 <= t.hour * 60 + t.minute <= 690 for t in times))


if __name__ == "__main__":
    unittest.main()
