"""
Capture a camera image using Raspberry Pi system Python.

This module does not import the model environment.
Camera and model environments are deliberately separated.
"""

import time
import argparse

from pathlib import Path


def capture_image(
    output_path,
    width=640,
    height=480,
    warmup_seconds=2.0
):

    from picamera2 import Picamera2

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    camera = Picamera2()

    started = False

    try:

        configuration = camera.create_still_configuration(

            main={
                "size": (width, height)
            }
        )

        camera.configure(configuration)

        camera.start()

        started = True

        time.sleep(warmup_seconds)

        camera.capture_file(str(output_path))

    finally:

        try:

            if started:

                camera.stop()

        finally:

            camera.close()

    if not output_path.is_file():

        raise RuntimeError("Camera did not create an image.")

    if output_path.stat().st_size == 0:

        raise RuntimeError("Camera created an empty image.")

    return output_path


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--output",
        required=True
    )

    parser.add_argument(
        "--width",
        type=int,
        default=640
    )

    parser.add_argument(
        "--height",
        type=int,
        default=480
    )

    args = parser.parse_args()

    path = capture_image(

        args.output,

        width=args.width,

        height=args.height
    )

    print("Captured image:", path)

    print(
        "Ensure the image is face-focused "
        "before running skin type classification."
    )


if __name__ == "__main__":

    main()
