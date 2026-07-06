"""Synthetic fallback data so the app demos cleanly without GCP credentials."""

import numpy as np
import pandas as pd


def _rng():
    return np.random.default_rng(42)


def demo_timeseries(days: int = 120, base: float = 200.0, anomalies: bool = True) -> pd.DataFrame:
    rng = _rng()
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=days, freq="D")
    trend = np.linspace(0, 25, days)
    weekly = 30 * np.sin(np.arange(days) * 2 * np.pi / 7)
    noise = rng.normal(0, 12, days)
    values = base + trend + weekly + noise
    if anomalies:
        idx = rng.choice(range(10, days - 5), size=3, replace=False)
        values[idx] *= rng.uniform(1.6, 2.1, size=3)
    return pd.DataFrame({"day": dates, "value": values.round(1)})


def demo_answer(sql: str) -> pd.DataFrame:
    """Very small heuristic result set keyed off the SQL text."""
    s = sql.lower()
    if "pm25" in s or "air" in s or "pollutant" in s or "openaq" in s:
        return pd.DataFrame({
            "city": ["Delhi", "Lahore", "Dhaka", "Ulaanbaatar", "Kolkata",
                     "Beijing", "Jakarta", "Hanoi", "Mumbai", "Kathmandu"],
            "avg_pm25": [153.2, 141.8, 129.5, 118.7, 104.3, 97.6, 92.1, 88.4, 84.9, 81.2],
        })
    if "crime" in s:
        return pd.DataFrame({
            "month": pd.date_range("2023-01-01", periods=12, freq="MS"),
            "crime_count": [18234, 17102, 19876, 20321, 21987, 23456,
                            24102, 23876, 22103, 21045, 19234, 18765],
        })
    if "bike" in s or "cycle" in s or "station" in s:
        return pd.DataFrame({
            "start_station_name": ["Hyde Park Corner", "Waterloo Station", "King's Cross",
                                   "Albert Gate", "Belgrove Street"],
            "rides": [287431, 254102, 231876, 219034, 201245],
        })
    return pd.DataFrame({
        "complaint_description": ["Loose Dog", "Street Light Out", "Pothole",
                                  "Noise Complaint", "Missed Trash Pickup",
                                  "Water Leak", "Graffiti", "Abandoned Vehicle",
                                  "Traffic Signal Issue", "Illegal Dumping"],
        "request_count": [48231, 41876, 39452, 35109, 31872,
                          28934, 25610, 23487, 21093, 19876],
    })
