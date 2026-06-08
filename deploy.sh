#!/bin/bash
set -e

if [ -f .env ]; then
    set -a
    source .env
    set +a
fi

DOCKERHUB_USER="${DOCKERHUB_USER:-mjackson}"
IMAGE_NAME="${IMAGE_NAME:-speedtest-dashboard}"
IMAGE_TAG="${IMAGE_TAG:-latest}"
NAMESPACE="${NAMESPACE:-speed-test}"

FULL_IMAGE="${DOCKERHUB_USER}/${IMAGE_NAME}:${IMAGE_TAG}"

echo "=== K3s Speed Test Deploy ==="
echo "Image:   $FULL_IMAGE"
echo "Arch:    $(uname -m)"
echo ""

if [ -n "${DOCKERHUB_TOKEN:-}" ]; then
    echo "Logging into Docker Hub..."
    echo "$DOCKERHUB_TOKEN" | docker login -u "$DOCKERHUB_USER" --password-stdin
fi

echo "Building multi-arch image (arm64 + amd64)..."
docker buildx build \
    --platform linux/arm64,linux/amd64 \
    -t "$FULL_IMAGE" \
    --push \
    dashboard/

echo "Deploying helm chart..."
helm upgrade --install speed-test chart/ \
    --namespace "$NAMESPACE" \
    --create-namespace \
    --set "dashboard.image=${DOCKERHUB_USER}/${IMAGE_NAME}" \
    --set "dashboard.tag=${IMAGE_TAG}" \
    --set "dashboard.pullPolicy=Always"

echo ""
echo "Done! Dashboard will be available on the LoadBalancer IP at port 80"
echo "  kubectl -n $NAMESPACE get svc speedtest-dashboard"
