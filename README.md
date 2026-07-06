# 🏙️ CityPulse AI — Decision Intelligence for Better Living

**Gen AI Academy APAC 2026 · Cohort 2 Hackathon · Team DevTECH**
Challenge track: *AI for Better Living and Smarter Communities*

CityPulse AI turns raw civic data into decisions. City stakeholders and citizens ask
questions in plain language over live BigQuery civic datasets; the platform detects
anomalies, forecasts demand, and composes AI-generated executive decision briefs.

## The problem
Communities generate massive structured/unstructured data (311 requests, public
safety, air quality, mobility), but turning it into timely, actionable decisions is
hard. Dashboards are static; analysts are scarce.

## The solution
| Capability | How |
|---|---|
| 💬 Conversational analytics | Gemini translates natural language → BigQuery SQL (SELECT-only, cost-capped), runs it, charts it, and explains it |
| 🚨 Anomaly Watch | Rolling z-score detection on civic signals + Gemini root-cause briefing |
| 📈 Predictive analytics | Holt's linear-trend 14-day forecasts with confidence bands + AI capacity-planning advice |
| 🧭 Decision Brief | One click: Gemini composes an executive brief (findings, risks, actions, impact) from session insights |

## Google Cloud technologies
- **Gemini on Vertex AI** — NL→SQL, insight generation, anomaly explanation, brief composition
- **BigQuery** — live queries over public civic datasets (Austin 311, Chicago crime, OpenAQ air quality, London bike-share) with `maximum_bytes_billed` cost guardrails
- **Cloud Run** — serverless, autoscaling deployment (deploy-from-source via Cloud Build)
- **Responsible AI** — SQL safety validation (SELECT-only), scan-size caps, explainable outputs

## Architecture
```
User ──> Streamlit UI (Cloud Run)
              │
              ├──> Gemini (Vertex AI): NL→SQL · insights · briefs
              └──> BigQuery: public civic datasets (cost-capped queries)
```

## Run locally
```bash
pip install -r requirements.txt
export GEMINI_API_KEY=your_key          # or Vertex env vars below
streamlit run app.py
```
No credentials? The app runs in **demo mode** with synthetic data.

## Deploy to Cloud Run
Open [Cloud Shell](https://console.cloud.google.com), upload this folder, then:
```bash
cd citypulse-ai && bash deploy.sh
```
The script enables APIs, builds from source, and prints your live URL.
Vertex AI auth on Cloud Run uses the service account automatically — no keys in code.

## Team
DevTECH — Gen AI Academy APAC Edition, Cohort 2
