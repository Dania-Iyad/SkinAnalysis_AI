#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT"

echo "Smart Mirror Skin Type - Offline Installation"

if [ "$(uname -m)" != "aarch64" ]; then

    echo "ERROR: ARM64/aarch64 required."
    exit 1

fi

if [ ! -f /etc/os-release ]; then

    echo "ERROR: Cannot identify operating system."
    exit 1

fi

. /etc/os-release

if [ "${VERSION_CODENAME:-}" != "trixie" ]; then

    echo "ERROR: Expected Debian 13 / Trixie."
    exit 1

fi

python3 - <<'PY'
import sys
import platform

assert platform.python_implementation() == "CPython"
assert sys.version_info[:2] == (3, 13), sys.version

print("Python version:", sys.version)
PY

echo "Verifying wheel checksums..."

sha256sum -c environment/WHEEL_SHA256SUMS.txt

if [ -e "$ROOT/.venv" ]; then

    echo "ERROR: .venv already exists."
    echo "Use a fresh package directory or review the existing environment."
    exit 1

fi

echo "Creating isolated virtual environment..."

python3 -m venv "$ROOT/.venv"

PYTHON="$ROOT/.venv/bin/python"

echo "Installing pinned Python packages offline..."

"$PYTHON" -m pip --isolated install \
    --no-index \
    --find-links "$ROOT/wheels_arm64" \
    --require-hashes \
    --only-binary=:all: \
    --disable-pip-version-check \
    -r "$ROOT/environment/requirements_raspberry_pi_hashed.txt"

"$PYTHON" -m pip check

echo "Verifying runtime..."

"$PYTHON" "$ROOT/tests/verify_environment.py"

echo "Running inference tests..."

"$PYTHON" "$ROOT/tests/test_inference.py"

echo "Python environment and inference tests passed."
echo "Camera verification is a separate step."
