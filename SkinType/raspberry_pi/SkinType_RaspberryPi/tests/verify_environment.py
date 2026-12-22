import sys
import json
import platform
import argparse
import subprocess

from pathlib import Path
from importlib.metadata import version


ROOT = Path(__file__).resolve().parents[1]

parser = argparse.ArgumentParser()

parser.add_argument(
    "--allow-development-host",
    action="store_true"
)

args = parser.parse_args()

assert platform.python_implementation() == "CPython"

assert sys.version_info[:2] == (3, 13)

assert sys.prefix != sys.base_prefix, (
    "An isolated virtual environment is required."
)

if not args.allow_development_host:

    assert platform.machine() == "aarch64"

    os_info = platform.freedesktop_os_release()

    assert os_info.get("VERSION_CODENAME") == "trixie"

    assert sys.version_info[:2] == (3, 13)

records = json.loads(
    (
        ROOT /
        "environment" /
        "wheel_manifest.json"
    ).read_text(encoding="utf-8")
)

for record in records:

    actual = version(record["package"])

    assert actual == record["version"], (
        f'{record["package"]}: '
        f'expected {record["version"]}, got {actual}'
    )

    print(
        f'PASS | {record["package"]} == {actual}'
    )

subprocess.run(
    [sys.executable, "-m", "pip", "check"],
    check=True
)

import cv2
import numpy as np

from PIL import Image

from ai_edge_litert.interpreter import Interpreter

assert hasattr(cv2, "resize")
assert hasattr(cv2, "cvtColor")
assert hasattr(cv2, "FaceDetectorYN_create")

assert hasattr(cv2, "face")

assert hasattr(
    cv2.face,
    "createFacemarkLBF"
)

for variant in ["float32", "float16"]:

    interpreter = Interpreter(

        model_path=str(
            ROOT /
            "models" /
            f"skin_type_{variant}.tflite"
        ),

        num_threads=1
    )

    interpreter.allocate_tensors()

    print(f"PASS | {variant} interpreter allocation")

print("Environment verification: PASS")

print("Architecture:", platform.machine())
print("Python:", sys.version)

if args.allow_development_host:

    print("Development host only.")
    print("Raspberry Pi hardware verified: NO")
