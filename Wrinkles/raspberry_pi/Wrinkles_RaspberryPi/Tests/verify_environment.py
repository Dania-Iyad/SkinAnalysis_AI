from pathlib import Path
from importlib import metadata
import platform
import sys
import subprocess
import json
import numpy as np
import cv2
from PIL import Image
from ai_edge_litert.interpreter import Interpreter

ROOT = Path(__file__).resolve().parents[1]

config = json.loads(
    (
        ROOT / "config/SmartMirror_Runtime_V1_LOCKED.json"
    ).read_text()
)

expected = config["pinned_runtime_packages"]

checks = {}

checks["arm64"] = (
    platform.machine().lower() == "aarch64"
)

checks["python313"] = (
    sys.version_info[:2] == (3, 13)
)

checks["virtual_environment"] = (
    sys.prefix != sys.base_prefix
)

os_release = Path("/etc/os-release")

os_text = (
    os_release.read_text().lower()
    if os_release.exists()
    else ""
)

checks["trixie"] = "trixie" in os_text

model_path = Path("/proc/device-tree/model")

hardware = (
    model_path.read_bytes()
    .decode(errors="replace")
    .strip("\x00")
    if model_path.exists()
    else "UNKNOWN"
)

checks["raspberry_pi_4"] = (
    "raspberry pi 4" in hardware.lower()
)

versions = {}

for package, version in expected.items():

    try:
        installed = metadata.version(package)
    except metadata.PackageNotFoundError:
        installed = None

    versions[package] = installed

    checks[package] = installed == version

checks["numpy_functional"] = (
    np.zeros((2, 2)).shape == (2, 2)
)

checks["opencv_functional"] = (
    cv2.resize(
        np.zeros((8, 8, 3), dtype=np.uint8),
        (4, 4)
    ).shape == (4, 4, 3)
)

checks["pillow_functional"] = (
    Image.new("RGB", (8, 8)).size == (8, 8)
)

checks["litert_api_available"] = callable(
    Interpreter
)

installed_names = {

    d.metadata["Name"].lower().replace("_", "-")

    for d in metadata.distributions()

    if d.metadata["Name"]
}

for package in [
    "tensorflow",
    "tensorflow-cpu",
    "torch",
    "mediapipe",
    "opencv-python",
    "opencv-python-headless",
    "opencv-contrib-python-headless"
]:

    checks[f"excluded_{package}"] = (
        package not in installed_names
    )

pip_check = subprocess.run(
    [sys.executable, "-m", "pip", "check"],
    capture_output=True,
    text=True
)

checks["pip_dependency_check"] = (
    pip_check.returncode == 0
)

report = {

    "hardware": hardware,
    "architecture": platform.machine(),
    "python": platform.python_version(),
    "python_executable": sys.executable,
    "virtual_environment": sys.prefix,
    "versions": versions,
    "checks": checks,
    "pip_check_stdout": pip_check.stdout,
    "pip_check_stderr": pip_check.stderr,
    "environment_checks_passed": all(checks.values()),
    "model_inference_verified": False,
    "camera_verified": False,
    "production_approved": False
}

print(json.dumps(report, indent=2))

raise SystemExit(
    0 if all(checks.values()) else 1
)
