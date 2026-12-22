"""Verify the existing unified Raspberry Pi environment."""

from pathlib import Path
from importlib.metadata import version, PackageNotFoundError
import platform
import struct
import sys
import json

ROOT = Path(__file__).resolve().parents[1]


def check_environment():

    config = json.loads(
        (
            ROOT / "Environment"
            / "SmartMirror_Runtime_V1_LOCKED.json"
        ).read_text()
    )

    checks = {}

    checks["arm64"] = (
        platform.machine().lower() in ("aarch64", "arm64")
    )

    checks["64_bit_python"] = (
        struct.calcsize("P") * 8 == 64
    )

    checks["python_3_13"] = (
        sys.version_info[:2] == (3, 13)
    )

    checks["cpython"] = (
        platform.python_implementation() == "CPython"
    )

    checks["virtual_environment"] = (
        sys.prefix != sys.base_prefix
    )

    os_file = Path("/etc/os-release")

    os_info = (
        os_file.read_text()
        if os_file.exists()
        else ""
    )

    checks["trixie"] = (
        "VERSION_CODENAME=trixie" in os_info
        or 'VERSION_CODENAME="trixie"' in os_info
    )

    model_file = Path("/proc/device-tree/model")

    hardware = (
        model_file.read_bytes().decode(
            "utf-8", errors="replace"
        ).strip("\x00")
        if model_file.exists()
        else "UNKNOWN"
    )

    checks["raspberry_pi_4"] = (
        "Raspberry Pi 4" in hardware
    )

    libraries = {}

    for name, required in config["libraries"].items():

        try:
            installed = version(name)
        except PackageNotFoundError:
            installed = None

        libraries[name] = {
            "required": required,
            "installed": installed,
            "pass": installed == required
        }

    conflicting_opencv = []

    for name in [
        "opencv-python",
        "opencv-python-headless",
        "opencv-contrib-python-headless"
    ]:

        try:
            version(name)
            conflicting_opencv.append(name)
        except PackageNotFoundError:
            pass

    checks["no_conflicting_opencv"] = (
        not conflicting_opencv
    )

    report = {
        "hardware": hardware,
        "architecture": platform.machine(),
        "python": platform.python_version(),
        "python_executable": sys.executable,
        "virtual_environment_path": sys.prefix,
        "checks": checks,
        "libraries": libraries,
        "conflicting_opencv": conflicting_opencv,
        "environment_pass": (
            all(checks.values())
            and all(
                x["pass"] for x in libraries.values()
            )
        ),
        "unified_environment_identity_requires_confirmation": True
    }

    return report


if __name__ == "__main__":

    report = check_environment()

    print(json.dumps(report, indent=4))

    if not report["environment_pass"]:
        raise SystemExit(1)
