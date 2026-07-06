"""CityPulse AI — Decision Intelligence for Better Living.

Gen AI Academy APAC 2026 · Cohort 2 Hackathon · Team DevTECH
Google Cloud: Gemini (Vertex AI) + BigQuery + Cloud Run
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core import analytics, bq, llm
from core.config import DATASET_CATALOG, SAMPLE_QUESTIONS
from core.demo_data import demo_timeseries

st.set_page_config(page_title="CityPulse AI", page_icon="🏙️", layout="wide")

# ---------------------------------------------------------------- helpers
def catalog_text() -> str:
    return "\n".join(
        f"- `{v['table']}` — {v['description']} Columns: {v['schema']}"
        for v in DATASET_CATALOG.values()
    )


def auto_chart(df: pd.DataFrame):
    if df.empty or len(df.columns) < 2:
        return None
    num_cols = df.select_dtypes("number").columns.tolist()
    dt_cols = [c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])]
    if dt_cols and num_cols:
        return px.line(df, x=dt_cols[0], y=num_cols[0])
    other = [c for c in df.columns if c not in num_cols]
    if num_cols and other and len(df) <= 50:
        return px.bar(df, x=other[0], y=num_cols[0])
    return None


def remember_insight(title: str, text: str):
    st.session_state.setdefault("insights", []).append({"title": title, "text": text})


SERIES_QUERIES = {
    "Austin 311 — daily request volume": (
        "SELECT DATE(created_date) AS day, COUNT(*) AS value "
        "FROM `bigquery-public-data.austin_311.311_service_requests` "
        "WHERE created_date >= (SELECT TIMESTAMP_SUB(MAX(created_date), INTERVAL 180 DAY) "
        "FROM `bigquery-public-data.austin_311.311_service_requests`) "
        "GROUP BY day ORDER BY day"
    ),
    "Chicago — daily crime reports": (
        "SELECT DATE(date) AS day, COUNT(*) AS value "
        "FROM `bigquery-public-data.chicago_crime.crime` "
        "WHERE date >= (SELECT TIMESTAMP_SUB(MAX(date), INTERVAL 180 DAY) "
        "FROM `bigquery-public-data.chicago_crime.crime`) "
        "GROUP BY day ORDER BY day"
    ),
}


@st.cache_data(ttl=3600, show_spinner=False)
def load_series(name: str) -> tuple[pd.DataFrame, str]:
    if bq.bq_available():
        df, mode = bq.run_query(SERIES_QUERIES[name])
        df["day"] = pd.to_datetime(df["day"])
        return df, mode
    return demo_timeseries(), "demo"


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.title("🏙️ CityPulse AI")
    st.caption("Decision Intelligence for Better Living")
    st.divider()
    bq_ok, llm_ok = bq.bq_available(), llm.llm_available()
    st.markdown(f"**BigQuery:** {'🟢 live' if bq_ok else '🟡 demo data'}")
    st.markdown(f"**Gemini:** {'🟢 live' if llm_ok else '🟡 demo responses'}")
    st.divider()
    st.markdown("**Connected civic datasets**")
    for k, v in DATASET_CATALOG.items():
        with st.expander(k):
            st.caption(f"{v['domain']}\n\n{v['description']}")
    st.divider()
    st.caption("Team DevTECH · Gen AI Academy APAC C2\nGemini · BigQuery · Cloud Run")

st.title("CityPulse AI — Decision Intelligence Platform")
st.caption(
    "Ask questions about real city data in plain language. Detect anomalies, "
    "forecast trends, and generate AI-powered decision briefs for city stakeholders."
)

tab_ask, tab_anomaly, tab_forecast, tab_brief = st.tabs(
    ["💬 Ask the City", "🚨 Anomaly Watch", "📈 Forecast", "🧭 Decision Brief"]
)

# ---------------------------------------------------------------- Ask the City
with tab_ask:
    st.subheader("Conversational analytics over live civic data")
    cols = st.columns(len(SAMPLE_QUESTIONS[:3]))
    for c, q in zip(cols, SAMPLE_QUESTIONS[:3]):
        if c.button(q, use_container_width=True):
            st.session_state["question"] = q
    question = st.text_input(
        "Your question", value=st.session_state.get("question", ""),
        placeholder="e.g. What are the top 10 complaint types in Austin?"
    )
    if st.button("Analyze", type="primary") and question:
        with st.spinner("Gemini is writing SQL…"):
            sql = llm.nl_to_sql(question, catalog_text())
        if not llm.is_safe_sql(sql):
            st.error("Generated SQL failed the safety check (SELECT-only). Try rephrasing.")
            st.code(sql, language="sql")
        else:
            with st.expander("Generated BigQuery SQL", expanded=False):
                st.code(sql, language="sql")
            try:
                with st.spinner("Querying BigQuery…"):
                    df, mode = bq.run_query(sql)
                if mode == "demo":
                    st.info("Demo mode: showing representative sample data (no GCP credentials detected).")
                st.dataframe(df, use_container_width=True, height=280)
                fig = auto_chart(df)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
                with st.spinner("Gemini is analyzing results…"):
                    summary = llm.generate(
                        "You are a civic decision-intelligence analyst. The user asked: "
                        f"'{question}'.\nQuery results (top rows):\n"
                        f"{df.head(50).to_markdown(index=False)}\n\n"
                        "Give: 1) a 2-3 sentence insight summary, 2) three concrete, "
                        "actionable recommendations for city stakeholders. Be specific."
                    )
                st.markdown("#### 💡 AI Insight & Recommendations")
                st.markdown(summary)
                remember_insight(question, summary)
            except Exception as e:
                st.error(f"Query failed: {e}")

# ---------------------------------------------------------------- Anomaly Watch
with tab_anomaly:
    st.subheader("Automated anomaly detection on civic signals")
    series_name = st.selectbox("Signal", list(SERIES_QUERIES), key="anom_series")
    if st.button("Scan for anomalies", type="primary"):
        df, mode = load_series(series_name)
        if mode == "demo":
            st.info("Demo mode: synthetic signal shown.")
        res = analytics.detect_anomalies(df, "day", "value")
        anoms = res[res["is_anomaly"]]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=res["day"], y=res["value"], mode="lines", name="signal"))
        fig.add_trace(go.Scatter(x=anoms["day"], y=anoms["value"], mode="markers",
                                 marker=dict(color="red", size=10), name="anomaly"))
        st.plotly_chart(fig, use_container_width=True)
        st.metric("Anomalous days detected", len(anoms))
        if len(anoms):
            with st.spinner("Gemini is explaining anomalies…"):
                explain = llm.generate(
                    f"Signal: {series_name}. These days were statistical anomalies "
                    f"(rolling z-score > 2.5):\n{anoms.to_markdown(index=False)}\n\n"
                    "As a city operations analyst: 1) hypothesize likely causes, "
                    "2) recommend immediate checks and actions for the responsible department."
                )
            st.markdown("#### 🚨 AI Anomaly Briefing")
            st.markdown(explain)
            remember_insight(f"Anomalies in {series_name}", explain)

# ---------------------------------------------------------------- Forecast
with tab_forecast:
    st.subheader("Predictive analytics — 14-day outlook")
    series_name2 = st.selectbox("Signal", list(SERIES_QUERIES), key="fc_series")
    horizon = st.slider("Forecast horizon (days)", 7, 30, 14)
    if st.button("Generate forecast", type="primary"):
        df, mode = load_series(series_name2)
        if mode == "demo":
            st.info("Demo mode: synthetic signal shown.")
        fc = analytics.holt_forecast(df, "day", "value", horizon=horizon)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df["day"], y=df["value"], mode="lines", name="history"))
        fig.add_trace(go.Scatter(x=fc["day"], y=fc["forecast"], mode="lines",
                                 name="forecast", line=dict(dash="dash")))
        fig.add_trace(go.Scatter(x=pd.concat([fc["day"], fc["day"][::-1]]),
                                 y=pd.concat([fc["hi"], fc["lo"][::-1]]),
                                 fill="toself", opacity=0.2, line=dict(width=0),
                                 name="95% interval"))
        st.plotly_chart(fig, use_container_width=True)
        with st.spinner("Gemini is interpreting the forecast…"):
            interp = llm.generate(
                f"Signal: {series_name2}. Recent history (last 14 rows):\n"
                f"{df.tail(14).to_markdown(index=False)}\n\nForecast:\n"
                f"{fc.to_markdown(index=False)}\n\n"
                "As a city planning analyst, interpret the trend and give capacity/"
                "resource-planning recommendations in 3 bullet points."
            )
        st.markdown("#### 📈 AI Forecast Interpretation")
        st.markdown(interp)
        remember_insight(f"Forecast for {series_name2}", interp)

# ---------------------------------------------------------------- Decision Brief
with tab_brief:
    st.subheader("One-click executive decision brief")
    insights = st.session_state.get("insights", [])
    st.caption(f"{len(insights)} insight(s) collected this session from the other tabs.")
    if st.button("Compose decision brief", type="primary", disabled=not insights):
        body = "\n\n".join(f"### {i['title']}\n{i['text']}" for i in insights)
        with st.spinner("Gemini is composing the brief…"):
            brief = llm.generate(
                "Compose a crisp executive DECISION BRIEF for city leadership from the "
                f"following session insights:\n\n{body}\n\n"
                "Structure: Executive Summary; Key Findings; Risks & Anomalies; "
                "Recommended Actions (owner + urgency); Expected Community Impact. "
                "Markdown, under 500 words.",
                temperature=0.4,
            )
        st.markdown(brief)
        st.download_button("⬇️ Download brief (.md)", brief,
                           file_name="citypulse_decision_brief.md")
    if not insights:
        st.info("Run analyses in the other tabs first — findings collect here automatically.")
