#!/usr/bin/env bash
set -euo pipefail

# Config
REGISTRY_HOST="localhost:5001"
IMAGE_NAME="modal-demo"
IMAGE_TAG="latest"

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

cd "$ROOT_DIR"

# Ensure registry is running
if ! docker ps --format '{{.Names}}' | grep -q '^local-registry$'; then
  echo "Starting local registry on $REGISTRY_HOST ..."
  docker compose up -d registry
fi

FULL_TAG="$REGISTRY_HOST/$IMAGE_NAME:$IMAGE_TAG"

echo "Building image: $FULL_TAG"
docker build -t "$FULL_TAG" -f Dockerfile .

echo "Pushing image to $REGISTRY_HOST"
docker push "$FULL_TAG"

echo "Done. Use this image reference in your tools: $FULL_TAG"


