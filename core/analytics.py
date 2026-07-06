"""Anomaly detection (rolling z-score) and forecasting (Holt's linear trend)."""

import numpy as np
import pandas as pd


def detect_anomalies(df: pd.DataFrame, date_col: str, value_col: str,
                     window: int = 14, z_thresh: float = 2.5) -> pd.DataFrame:
    out = df[[date_col, value_col]].copy().sort_values(date_col).reset_index(drop=True)
    roll = out[value_col].rolling(window, min_periods=5)
    mu, sigma = roll.mean(), roll.std()
    out["zscore"] = (out[value_col] - mu) / sigma.replace(0, np.nan)
    out["is_anomaly"] = out["zscore"].abs() > z_thresh
    return out


def holt_forecast(df: pd.DataFrame, date_col: str, value_col: str,
                  horizon: int = 14, alpha: float = 0.4, beta: float = 0.15) -> pd.DataFrame:
    s = df.sort_values(date_col)[value_col].astype(float).to_numpy()
    if len(s) < 5:
        raise ValueError("Need at least 5 points to forecast")
    level, trend = s[0], s[1] - s[0]
    for x in s[1:]:
        prev = level
        level = alpha * x + (1 - alpha) * (level + trend)
        trend = beta * (level - prev) + (1 - beta) * trend
    last_date = pd.to_datetime(df[date_col]).max()
    future = pd.date_range(last_date + pd.Timedelta(days=1), periods=horizon, freq="D")
    preds = [level + (i + 1) * trend for i in range(horizon)]
    resid_std = float(np.std(np.diff(s))) if len(s) > 2 else 0.0
    return pd.DataFrame({
        "day": future,
        "forecast": np.round(preds, 1),
        "lo": np.round(np.array(preds) - 1.96 * resid_std, 1),
        "hi": np.round(np.array(preds) + 1.96 * resid_std, 1),
    })
