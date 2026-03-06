import pandas as pd
import numpy as np
import ta


class TechnicalAnalysisAgent:
    def analyze(self, ticker, df):
        if len(df) < 50:
            return {"ticker": ticker, "error": "Insufficient data"}

        signals = {
            "ticker": ticker,
            "rsi": self._calc_rsi(df),
            "macd": self._calc_macd(df),
            "moving_averages": self._calc_ma(df),
            "bollinger": self._calc_bollinger(df),
            "signal": "HOLD",
        }
        signals["signal"] = self._generate_signal(signals)
        return signals

    def _calc_rsi(self, df, period=14):
        rsi = ta.momentum.RSIIndicator(df["Close"], window=period).rsi()
        current = round(rsi.iloc[-1], 2)
        if current < 30:
            condition = "OVERSOLD"
        elif current > 70:
            condition = "OVERBOUGHT"
        else:
            condition = "NEUTRAL"
        return {"value": current, "condition": condition}

    def _calc_macd(self, df):
        macd_ind = ta.trend.MACD(df["Close"])
        macd_line = macd_ind.macd().iloc[-1]
        signal_line = macd_ind.macd_signal().iloc[-1]
        histogram = macd_ind.macd_diff().iloc[-1]
        crossover = "BULLISH" if macd_line > signal_line else "BEARISH"
        return {
            "macd": round(macd_line, 4),
            "signal": round(signal_line, 4),
            "histogram": round(histogram, 4),
            "crossover": crossover,
        }

    def _calc_ma(self, df):
        sma_20 = df["Close"].rolling(window=20).mean().iloc[-1]
        sma_50 = df["Close"].rolling(window=50).mean().iloc[-1]
        current = df["Close"].iloc[-1]
        trend = "BULLISH" if sma_20 > sma_50 else "BEARISH"
        position = "ABOVE" if current > sma_20 else "BELOW"
        return {
            "sma_20": round(sma_20, 2),
            "sma_50": round(sma_50, 2),
            "trend": trend,
            "price_position": position,
        }

    def _calc_bollinger(self, df):
        bb = ta.volatility.BollingerBands(df["Close"], window=20, window_dev=2)
        current = df["Close"].iloc[-1]
        upper = bb.bollinger_hband().iloc[-1]
        lower = bb.bollinger_lband().iloc[-1]
        mid = bb.bollinger_mavg().iloc[-1]
        width = round((upper - lower) / mid * 100, 2)
        if current >= upper:
            position = "ABOVE_UPPER"
        elif current <= lower:
            position = "BELOW_LOWER"
        else:
            position = "WITHIN"
        return {"upper": round(upper, 2), "lower": round(lower, 2), "width": width, "position": position}

    def _generate_signal(self, signals):
        score = 0
        rsi = signals["rsi"]
        if rsi["condition"] == "OVERSOLD":
            score += 2
        elif rsi["condition"] == "OVERBOUGHT":
            score -= 2
        if signals["macd"]["crossover"] == "BULLISH":
            score += 1
        else:
            score -= 1
        if signals["moving_averages"]["trend"] == "BULLISH":
            score += 1
        else:
            score -= 1
        if signals["bollinger"]["position"] == "BELOW_LOWER":
            score += 1
        elif signals["bollinger"]["position"] == "ABOVE_UPPER":
            score -= 1
        if score >= 2:
            return "BUY"
        elif score <= -2:
            return "SELL"
        return "HOLD"
