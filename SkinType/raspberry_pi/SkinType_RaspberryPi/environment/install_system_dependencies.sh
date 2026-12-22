#!/usr/bin/env bash

set -euo pipefail

if [ "$(uname -m)" != "aarch64" ]; then

    echo "ERROR: ARM64 required."
    exit 1

fi

. /etc/os-release

if [ "${VERSION_CODENAME:-}" != "trixie" ]; then

    echo "ERROR: Debian 13 / Trixie required."
    exit 1

fi

echo "This step requires internet access and sudo."
echo "It installs OS-managed packages, not Python wheels."

sudo apt-get update

sudo apt-get install \
    python3 \
    python3-venv \
    python3-pip \
    libgl1 \
    libglib2.0-0t64 \
    libgomp1 \
    python3-picamera2 \
    rpicam-apps

echo "System packages installed."

echo "Installed package versions:"

dpkg-query -W \
    python3 \
    python3-venv \
    python3-pip \
    libgl1 \
    libglib2.0-0t64 \
    libgomp1 \
    python3-picamera2 \
    rpicam-apps
