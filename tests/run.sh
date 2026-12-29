#!/bin/sh
# Tests in containers: sh tests/run.sh [version of pytest-homeassistant-custom-component ...]
# By default the oldest supported Home Assistant (2026.3) and the newest the test library knows.
set -eu
cd "$(dirname "$0")/.."
DOCKER=${DOCKER:-docker}
run() {
  $DOCKER run --rm --cpus 3 -v "$PWD:/src:ro" -v ha-kosmos-uv:/root/.cache/uv ghcr.io/astral-sh/uv:python3.14-trixie sh -c "
    cp -r /src /app && cd /app && uv venv -q /v && . /v/bin/activate &&
    uv pip install -q ruff pytest-homeassistant-custom-component$1 >/tmp/i 2>&1 || { tail -20 /tmp/i; exit 1; }
    python -c 'import homeassistant.const as c; print(\"Home Assistant\", c.__version__)'
    ruff check . && ruff format --check --diff . ; pytest -q -p no:cacheprovider"
}
[ $# -gt 0 ] || set -- "==0.13.320" ""
for version in "$@"; do run "$version"; done
