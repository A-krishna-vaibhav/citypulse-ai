"""BigQuery access with a hard byte-scan cap, plus a demo-mode fallback."""

import pandas as pd

from .config import GCP_PROJECT, MAX_BYTES_BILLED
from .demo_data import demo_answer

_client = None
_client_error = None


def _get_client():
    global _client, _client_error
    if _client is not None or _client_error is not None:
        return _client
    try:
        from google.cloud import bigquery
        _client = bigquery.Client(project=GCP_PROJECT)
        # cheap auth check
        _client.query("SELECT 1").result(timeout=20)
        return _client
    except Exception as e:
        _client_error = str(e)
        _client = None
        return None


def bq_available() -> bool:
    return _get_client() is not None


def run_query(sql: str) -> tuple[pd.DataFrame, str]:
    """Execute SQL. Returns (dataframe, mode) where mode is 'live' or 'demo'."""
    client = _get_client()
    if client is None:
        return demo_answer(sql), "demo"
    from google.cloud import bigquery
    job_config = bigquery.QueryJobConfig(maximum_bytes_billed=MAX_BYTES_BILLED)
    df = client.query(sql, job_config=job_config).to_dataframe()
    if len(df) > 1000:
        df = df.head(1000)
    return df, "live"
