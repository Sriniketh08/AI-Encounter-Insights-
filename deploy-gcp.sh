#!/bin/bash
# Usage: bash deploy-gcp.sh PROJECT_ID REGION
set -e
PROJECT=${1:?Usage: bash deploy-gcp.sh PROJECT_ID REGION}
REGION=${2:-us-central1}
gcloud config set project "$PROJECT"
gcloud builds submit --tag "gcr.io/$PROJECT/ai-encounter-insights"
gcloud run deploy ai-encounter-insights \
  --image "gcr.io/$PROJECT/ai-encounter-insights" \
  --platform managed --region "$REGION" --allow-unauthenticated
