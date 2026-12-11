#!/usr/bin/env bash
# Example curl commands for Cookie House's Fides System Inventory workflow.
# Usage:
#   export FIDES_BASE_URL="https://fides-ethyca-interview.us.fides.ethyca.com"
#   export FIDES_USERNAME="your-username"
#   export FIDES_PASSWORD="your-password"
#   bash scripts/examples.sh

set -euo pipefail

BASE_URL="${FIDES_BASE_URL:-https://fides-ethyca-interview.us.fides.ethyca.com}"
: "${FIDES_USERNAME:?Set FIDES_USERNAME}"
: "${FIDES_PASSWORD:?Set FIDES_PASSWORD}"

echo "1) Authenticating via POST /api/v1/login..."
TOKEN=$(curl -sS -X POST "${BASE_URL}/api/v1/login" \
  -H "Content-Type: application/json" \
  -d "{\"username\": \"${FIDES_USERNAME}\", \"password\": \"${FIDES_PASSWORD}\"}" \
  | jq -r '.token_data.access_token')

echo "2) Listing existing systems (fides_key + name)..."
curl -sS "${BASE_URL}/api/v1/system" \
  -H "Authorization: Bearer ${TOKEN}" \
  | jq -r '.[] | "\(.fides_key)\t\(.name)"'

echo "3) Creating cookie_house_analytics_database via POST /api/v1/system..."
curl -sS -X POST "${BASE_URL}/api/v1/system" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d @scripts/analytics_system.json | jq .

echo "4) Updating system safely (GET -> append egress -> PUT /api/v1/system)..."
curl -sS "${BASE_URL}/api/v1/system/cookie_house_analytics_database" \
  -H "Authorization: Bearer ${TOKEN}" \
  | jq '.egress += [{"fides_key": "cookie_house_bi_dashboard", "type": "system", "data_categories": ["user.contact.email"]}]' \
  | curl -sS -X PUT "${BASE_URL}/api/v1/system" \
      -H "Authorization: Bearer ${TOKEN}" \
      -H "Content-Type: application/json" \
      -d @- | jq .
