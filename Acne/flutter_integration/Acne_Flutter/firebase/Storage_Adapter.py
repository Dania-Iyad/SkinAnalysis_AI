"""Convert model JSON to Firestore-compatible data.

No Firebase credentials or network operations.
Use inside the existing authorized backend.
"""

import math


def acne_to_firestore(result):

    if not isinstance(result, dict):
        raise ValueError("Expected an Acne result object.")

    if set(result) != {
        "acne_detected",
        "acne_measure",
        "acne_locations"
    }:
        raise ValueError("Invalid Acne result fields.")

    detected = result["acne_detected"]
    count = result["acne_measure"]
    boxes = result["acne_locations"]

    if type(detected) is not bool:
        raise ValueError("Invalid Acne presence.")

    if type(count) is not int or count < 0:
        raise ValueError("Invalid Acne count.")

    if not isinstance(boxes, list):
        raise ValueError("Invalid Acne locations.")

    if count != len(boxes) or detected != (count > 0):
        raise ValueError("Inconsistent Acne result.")

    locations = []

    for box in boxes:

        if not isinstance(box, list) or len(box) != 4:
            raise ValueError("Invalid bounding box.")

        if not all(
            type(v) in (int, float)
            and math.isfinite(v)
            and v >= 0
            for v in box
        ):
            raise ValueError("Invalid coordinates.")

        x1, y1, x2, y2 = box

        if x2 <= x1 or y2 <= y1:
            raise ValueError("Invalid box dimensions.")

        locations.append({
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2
        })

    return {
        "acneStatus": "completed",
        "acne": {
            "acne_detected": detected,
            "acne_measure": count,
            "acne_locations": locations
        }
    }


def acne_failed():
    return {
        "acneStatus": "failed",
        "acne": None
    }


def acne_pending():
    return {
        "acneStatus": "pending",
        "acne": None
    }
