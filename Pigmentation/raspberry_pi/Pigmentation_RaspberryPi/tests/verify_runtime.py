import sys
import json
import platform
import subprocess
import importlib.metadata

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():

    config = json.loads(
        (
            ROOT / "config/deployment_config.json"
        ).read_text()
    )

    expected = config["runtime"]["locked_libraries"]

    errors = []

    if platform.machine() != "aarch64":

        errors.append("Expected ARM64/aarch64")

    if sys.version_info[:2] != (3, 13):

        errors.append("Expected Python 3.13.x")

    if sys.prefix == sys.base_prefix:

        errors.append(
            "Activate the existing shared virtual environment"
        )

    os_release = Path("/etc/os-release")

    os_info = (
        os_release.read_text()
        if os_release.exists()
        else ""
    )

    if "trixie" not in os_info.lower():

        errors.append("Expected Trixie OS")

    model_file = Path("/proc/device-tree/model")

    device_model = (
        model_file.read_bytes()
        .decode(errors="replace")
        .strip(chr(0))
        if model_file.exists()
        else None
    )

    if not device_model or "Raspberry Pi 4" not in device_model:

        errors.append("Raspberry Pi 4 not confirmed")

    libraries = []

    for name, version in expected.items():

        try:

            installed = importlib.metadata.version(name)

        except importlib.metadata.PackageNotFoundError:

            installed = None

        match = installed == version

        libraries.append({
            "library": name,
            "expected": version,
            "installed": installed,
            "passed": match
        })

        if not match:

            errors.append(
                f"{name}: expected {version}, got {installed}"
            )

    opencv_packages = []

    for name in [
        "opencv-python",
        "opencv-python-headless",
        "opencv-contrib-python",
        "opencv-contrib-python-headless"
    ]:

        try:

            importlib.metadata.version(name)

            opencv_packages.append(name)

        except importlib.metadata.PackageNotFoundError:

            pass

    if opencv_packages != ["opencv-contrib-python"]:

        errors.append(
            f"Unexpected OpenCV distributions: {opencv_packages}"
        )

    imports = {}

    for name in [
        "numpy",
        "cv2",
        "PIL",
        "ai_edge_litert.interpreter"
    ]:

        try:

            __import__(name)

            imports[name] = True

        except Exception as error:

            imports[name] = False

            errors.append(
                f"Import failure: {name}: {error}"
            )

    pip_check = subprocess.run(
        [sys.executable, "-m", "pip", "check"],
        capture_output=True,
        text=True
    )

    if pip_check.returncode != 0:

        errors.append("pip check failed")

    report = {
        "architecture": platform.machine(),
        "python": platform.python_version(),
        "device_model": device_model,
        "virtual_environment": sys.prefix,
        "os_release": os_info,
        "libraries": libraries,
        "opencv_distributions": opencv_packages,
        "imports": imports,
        "pip_check_stdout": pip_check.stdout,
        "pip_check_stderr": pip_check.stderr,
        "errors": errors,
        "passed": not errors
    }

    print(json.dumps(report, indent=2))

    if errors:

        raise SystemExit(1)

if __name__ == "__main__":

    main()
