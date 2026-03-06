import numpy as np
import pandas as pd
from config import RISK_FREE_RATE, MAX_POSITION_SIZE


class RiskManagementAgent:
    def analyze(self, ticker, df):
        if len(df) < 30:
            return {"ticker": ticker, "error": "Insufficient data"}

        returns = df["Daily_Return"].dropna()
        annual_return = returns.mean() * 252
        annual_vol = returns.std() * np.sqrt(252)
        sharpe = (annual_return - RISK_FREE_RATE) / annual_vol if annual_vol > 0 else 0

        var_95 = np.percentile(returns, 5)
        cvar_95 = returns[returns <= var_95].mean()
        max_dd = self._max_drawdown(df["Close"])

        risk_level = self._assess_risk(annual_vol, max_dd, sharpe)

        return {
            "ticker": ticker,
            "annual_return": round(annual_return * 100, 2),
            "annual_volatility": round(annual_vol * 100, 2),
            "sharpe_ratio": round(sharpe, 3),
            "var_95": round(var_95 * 100, 3),
            "cvar_95": round(cvar_95 * 100, 3) if not np.isnan(cvar_95) else None,
            "max_drawdown": round(max_dd * 100, 2),
            "risk_level": risk_level,
            "suggested_position_size": round(min(MAX_POSITION_SIZE, 1 / (annual_vol * 10)) * 100, 1),
        }

    def _max_drawdown(self, prices):
        peak = prices.expanding(min_periods=1).max()
        drawdown = (prices - peak) / peak
        return abs(drawdown.min())

    def _assess_risk(self, vol, max_dd, sharpe):
        score = 0
        if vol > 0.4:
            score += 2
        elif vol > 0.25:
            score += 1
        if max_dd > 0.3:
            score += 2
        elif max_dd > 0.15:
            score += 1
        if sharpe < 0:
            score += 1
        if score >= 3:
            return "HIGH"
        elif score >= 1:
            return "MEDIUM"
        return "LOW"
