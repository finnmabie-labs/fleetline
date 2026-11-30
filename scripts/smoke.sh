#!/usr/bin/env bash
# End-to-end smoke test against a running API (default http://localhost:8000).
set -euo pipefail
BASE="${1:-http://localhost:8000}"

echo "Waiting for $BASE/health ..."
for i in $(seq 1 30); do
  if curl -fsS "$BASE/health" >/dev/null 2>&1; then break; fi
  sleep 1
  if [ "$i" -eq 30 ]; then echo "API never became healthy" >&2; exit 1; fi
done

id=$(curl -fsS -X POST "$BASE/shipments" \
  -H 'content-type: application/json' \
  -d '{"origin":"Newark, NJ","destination":"Jersey City, NJ","weight_kg":4.2}' |
  python3 -c 'import json,sys; print(json.load(sys.stdin)["id"])')
echo "created shipment $id"

curl -fsS -X POST "$BASE/shipments/$id/events" -H 'content-type: application/json' -d '{"status":"picked_up"}' >/dev/null
status=$(curl -fsS "$BASE/shipments/$id" | python3 -c 'import json,sys; print(json.load(sys.stdin)["status"])')
[ "$status" = "picked_up" ] || { echo "expected picked_up, got $status" >&2; exit 1; }

curl -fsS -X POST "$BASE/routes/optimize" -H 'content-type: application/json' \
  -d '{"depot":[40.7357,-74.1724],"stops":[[40.7128,-74.006],[40.6782,-73.9442]]}' >/dev/null

echo "smoke test passed"
