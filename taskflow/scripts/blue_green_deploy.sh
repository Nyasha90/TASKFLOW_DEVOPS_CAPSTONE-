#!/usr/bin/env bash
# Blue-Green release: deploy to the idle colour, smoke-test it, then flip the Service selector.
# usage: IMAGE_REPO=user/taskflow ./scripts/blue_green_deploy.sh <tag>
set -euo pipefail
NS="${NS:-taskflow}"
IMAGE_REPO="${IMAGE_REPO:?set IMAGE_REPO}"
TAG="${1:?usage: $0 <image-tag>}"
REPLICAS="${REPLICAS:-3}"

ACTIVE=$(kubectl -n "$NS" get svc taskflow -o jsonpath='{.spec.selector.version}')
[ "$ACTIVE" = "blue" ] && IDLE="green" || IDLE="blue"
echo ">> live=$ACTIVE  idle=$IDLE  deploying $IMAGE_REPO:$TAG to $IDLE"

kubectl -n "$NS" set image "deployment/taskflow-$IDLE" taskflow="$IMAGE_REPO:$TAG"
kubectl -n "$NS" scale "deployment/taskflow-$IDLE" --replicas="$REPLICAS"
kubectl -n "$NS" rollout status "deployment/taskflow-$IDLE" --timeout=180s

echo ">> smoke test on taskflow-$IDLE (no live traffic yet)"
kubectl -n "$NS" run "smoke-$RANDOM" --rm -i --restart=Never --image=curlimages/curl:8.8.0 -- \
  curl -fsS --retry 5 --retry-delay 2 "http://taskflow-$IDLE/health"

echo ">> switching live traffic to $IDLE"
kubectl -n "$NS" patch svc taskflow -p "{\"spec\":{\"selector\":{\"app\":\"taskflow\",\"version\":\"$IDLE\"}}}"

if [ "${SCALE_DOWN_OLD:-false}" = "true" ]; then
  kubectl -n "$NS" scale "deployment/taskflow-$ACTIVE" --replicas=0
else
  echo ">> $ACTIVE kept running for instant rollback:  ./scripts/blue_green_rollback.sh"
fi
echo ">> done: $IDLE is live"
