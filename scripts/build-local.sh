#!/usr/bin/env bash
# Build the Toucan2 firmware locally, in the same container image that
# .github/workflows/build.yml uses on GitHub.
#
#   ./scripts/build-local.sh              # every target in build.yaml
#   ./scripts/build-local.sh left         # only the toucan_left image
#   ./scripts/build-local.sh --clean left # rebuild one target from scratch
#   ./scripts/build-local.sh --help       # options and target filters
#
# The west workspace and build output live in a cache directory outside the
# repo, so the checkout stays clean. Rootless podman maps your user to root
# inside the container, which is why the image (which runs as root) can write
# into the mounted cache without leaving root-owned files behind; do not add
# --userns=keep-id.
set -euo pipefail

repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
image=${ZMK_IMAGE:-docker.io/zmkfirmware/zmk-build-arm:stable}
cache=${ZMK_CACHE_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/zmk-toucan2}

mkdir -p "$cache"

podman run --rm \
	--security-opt label=disable \
	-v "$repo":/repo \
	-v "$cache":/cache \
	"$image" \
	python3 /repo/scripts/build.py "$@"
