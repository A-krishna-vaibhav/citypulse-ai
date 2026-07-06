#!/usr/bin/env bash
# Deploy CityPulse AI to Cloud Run. Run this in Google Cloud Shell
# (console.cloud.google.com -> terminal icon) from inside the citypulse-ai folder.
set -euo pipefail

PROJECT_ID="ai-for-better-living-501605"
REGION="asia-south1"
SERVICE="citypulse-ai"

gcloud config set project "$PROJECT_ID"

echo "==> Enabling required APIs..."
gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
  aiplatform.googleapis.com bigquery.googleapis.com artifactregistry.googleapis.com

echo "==> Deploying to Cloud Run (build from source)..."
gcloud run deploy "$SERVICE" \
  --source . \
  --region "$REGION" \
  --allow-unauthenticated \
  --memory 1Gi \
  --set-env-vars "GOOGLE_GENAI_USE_VERTEXAI=true,GOOGLE_CLOUD_PROJECT=$PROJECT_ID,GOOGLE_CLOUD_LOCATION=global"

echo "==> Done. Your live URL:"
gcloud run services describe "$SERVICE" --region "$REGION" --format 'value(status.url)'
