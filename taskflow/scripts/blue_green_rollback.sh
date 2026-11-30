#!/usr/bin/env bash
# Instant rollback = point the Service back at the previous colour (it is still running).
set -euo pipefail
NS="${NS:-taskflow}"
ACTIVE=$(kubectl -n "$NS" get svc taskflow -o jsonpath='{.spec.selector.version}')
[ "$ACTIVE" = "blue" ] && PREV="green" || PREV="blue"
READY=$(kubectl -n "$NS" get deploy "taskflow-$PREV" -o jsonpath='{.status.readyReplicas}')
[ "${READY:-0}" -gt 0 ] || { echo "taskflow-$PREV has no ready pods; scale it up first"; exit 1; }
kubectl -n "$NS" patch svc taskflow -p "{\"spec\":{\"selector\":{\"app\":\"taskflow\",\"version\":\"$PREV\"}}}"
echo "rolled back: $PREV is live"
