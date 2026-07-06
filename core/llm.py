"""Gemini client wrapper. Works with Vertex AI (on GCP) or a Gemini API key.

Auth resolution order (handled by google-genai):
  1. GOOGLE_GENAI_USE_VERTEXAI=true + GOOGLE_CLOUD_PROJECT + GOOGLE_CLOUD_LOCATION
     -> Vertex AI with Application Default Credentials (Cloud Run service account).
  2. GEMINI_API_KEY / GOOGLE_API_KEY -> Gemini Developer API.
If neither is configured, the app falls back to canned demo responses so the
UI still works locally.
"""

import os
import re

from .config import MODEL_NAME

_client = None
_client_error = None


def _get_client():
    global _client, _client_error
    if _client is not None or _client_error is not None:
        return _client
    try:
        from google import genai
        _client = genai.Client()
        return _client
    except Exception as e:  # no key / no ADC
        _client_error = str(e)
        return None


def llm_available() -> bool:
    return _get_client() is not None


def generate(prompt: str, system: str | None = None, temperature: float = 0.3) -> str:
    """Single-shot text generation. Returns demo text if Gemini is unavailable."""
    client = _get_client()
    if client is None:
        return (
            "**[Demo mode — Gemini not configured]** Configure `GEMINI_API_KEY` or "
            "Vertex AI env vars to enable live AI responses.\n\n"
            "In live mode, Gemini analyzes the query results and produces an "
            "executive-ready insight summary with recommended actions."
        )
    from google.genai import types
    cfg = types.GenerateContentConfig(
        temperature=temperature,
        system_instruction=system,
    )
    resp = client.models.generate_content(
        model=MODEL_NAME, contents=prompt, config=cfg
    )
    return resp.text or ""


SQL_SYSTEM = """You are a senior data analyst writing BigQuery Standard SQL.
Rules:
- SELECT-only. Never write DML/DDL (no INSERT, UPDATE, DELETE, CREATE, DROP, MERGE).
- Only use the tables provided in the catalog. Use fully-qualified names in backticks.
- Always aggregate or LIMIT (max 1000 rows). Prefer GROUP BY summaries over raw rows.
- Filter partitioned/clustered columns (dates) where possible to reduce scan size.
- Return ONLY the SQL inside a ```sql code fence, nothing else."""


def nl_to_sql(question: str, catalog_text: str) -> str:
    """Translate a natural-language question into BigQuery SQL."""
    prompt = (
        f"Table catalog:\n{catalog_text}\n\n"
        f"User question: {question}\n\nWrite the BigQuery SQL."
    )
    raw = generate(prompt, system=SQL_SYSTEM, temperature=0.1)
    m = re.search(r"```(?:sql)?\s*(.*?)```", raw, re.DOTALL | re.IGNORECASE)
    sql = (m.group(1) if m else raw).strip()
    return sql


FORBIDDEN = re.compile(
    r"\b(insert|update|delete|merge|create|drop|alter|truncate|grant|call|begin|commit)\b",
    re.IGNORECASE,
)


def is_safe_sql(sql: str) -> bool:
    s = sql.strip().lower()
    return (s.startswith("select") or s.startswith("with")) and not FORBIDDEN.search(sql)
