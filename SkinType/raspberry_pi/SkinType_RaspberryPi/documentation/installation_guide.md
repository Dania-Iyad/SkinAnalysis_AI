# Smart Mirror Skin Type — Installation Guide

## Target platform

- Raspberry Pi 4
- Raspberry Pi OS 64-bit
- Debian 13 / Trixie
- ARM64 / aarch64
- CPython 3.13.x

Do not install this wheelhouse on Windows, x86 Linux,
32-bit Raspberry Pi OS, or another Python version.

## 1. Extract the ZIP

Open a terminal inside the extracted package directory.

## 2. Check the operating system

    uname -m
    python3 --version
    cat /etc/os-release

Expected architecture: aarch64.
Expected Python: 3.13.x.
Expected distribution codename: trixie.

## 3. Install missing system dependencies

This step requires internet access and sudo.

    bash environment/install_system_dependencies.sh

The system package list is a proposed baseline.
Additional native libraries may be required.

## 4. Install Python packages offline

    bash environment/install.sh

This script creates an isolated virtual environment,
verifies wheel hashes, installs pinned packages,
and runs environment and inference tests.

Do not use sudo pip install.
Do not install TensorFlow or MediaPipe.
Do not install another OpenCV distribution.

## 5. Run inference on a face-focused image

    .venv/bin/python src/skin_type_inference.py --image face.jpg

The default model is Float32.

To test Float16:

    .venv/bin/python src/skin_type_inference.py --image face.jpg --variant float16

## 6. Verify the camera

Use system Python, not the model virtual environment.

    /usr/bin/python3 tests/test_camera.py

## 7. Capture an image

    /usr/bin/python3 src/camera_capture.py --output captured_face.jpg

Ensure the image is focused on facial skin.
Face framing and lighting are not automatically verified.

## 8. Classify the captured image

    .venv/bin/python src/skin_type_inference.py --image captured_face.jpg

Remove temporary personal images when no longer needed.

## 9. Benchmark both models

    .venv/bin/python tests/benchmark.py --iterations 100 --threads 1

## Important

Camera packages are managed by the operating system.

The camera runs in system Python.
The classifier runs in an isolated virtual environment.

Actual Raspberry Pi compatibility, native dependencies,
camera performance and mirror integration must be
verified on the physical device.
