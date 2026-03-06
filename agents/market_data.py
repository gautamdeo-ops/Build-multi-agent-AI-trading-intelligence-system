import yfinance as yf
import pandas as pd
from datetime import datetime


class MarketDataAgent:
    def __init__(self, tickers, period="6mo"):
        self.tickers = tickers
        self.period = period
        self.data = {}

    def fetch_all(self):
        for ticker in self.tickers:
            self.data[ticker] = self._fetch_ticker(ticker)
        return self.data

    def _fetch_ticker(self, ticker):
        stock = yf.Ticker(ticker)
        df = stock.history(period=self.period)
        df["Daily_Return"] = df["Close"].pct_change()
        df["Volatility_20d"] = df["Daily_Return"].rolling(window=20).std()
        return df

    def get_current_prices(self):
        prices = {}
        for ticker in self.tickers:
            if ticker in self.data and len(self.data[ticker]) > 0:
                prices[ticker] = round(self.data[ticker]["Close"].iloc[-1], 2)
        return prices

    def get_summary(self):
        summary = {}
        for ticker, df in self.data.items():
            if len(df) == 0:
                continue
            summary[ticker] = {
                "current_price": round(df["Close"].iloc[-1], 2),
                "change_1d": round(df["Daily_Return"].iloc[-1] * 100, 2),
                "high_52w": round(df["Close"].max(), 2),
                "low_52w": round(df["Close"].min(), 2),
                "avg_volume": int(df["Volume"].mean()),
                "volatility": round(df["Volatility_20d"].iloc[-1] * 100, 2)
                if pd.notna(df["Volatility_20d"].iloc[-1]) else None,
            }
        return summary
