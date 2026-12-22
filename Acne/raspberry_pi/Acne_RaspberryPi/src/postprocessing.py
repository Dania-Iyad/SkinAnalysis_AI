
import numpy as np


INPUT_SIZE = 416
NUM_POINTS = 3549


def build_geometry():

    geometry = np.asarray([
        [
            (col + 0.5) * stride,
            (row + 0.5) * stride,
            stride
        ]
        for size, stride in [
            (52, 8),
            (26, 16),
            (13, 32)
        ]
        for row in range(size)
        for col in range(size)
    ], dtype=np.float32)

    return geometry[:, :2], geometry[:, 2]


def stable_sigmoid(logits):

    logits = np.asarray(
        logits,
        dtype=np.float32
    )

    if not np.isfinite(logits).all():

        raise ValueError("Non-finite logits")

    result = np.empty_like(logits)

    positive = logits >= 0
    negative = ~positive

    result[positive] = (
        1.0 / (1.0 + np.exp(-logits[positive]))
    )

    exp_values = np.exp(logits[negative])

    result[negative] = (
        exp_values / (1.0 + exp_values)
    )

    return result


def decode_boxes(
    encoded,
    points,
    strides,
    clip=True
):

    encoded = np.asarray(
        encoded,
        dtype=np.float32
    )

    points = np.asarray(
        points,
        dtype=np.float32
    )

    strides = np.asarray(
        strides,
        dtype=np.float32
    )

    if encoded.shape != (len(points), 4):

        raise ValueError("Invalid regression shape")

    if points.shape != (len(strides), 2):

        raise ValueError("Invalid point geometry")

    if not np.isfinite(encoded).all():

        raise ValueError("Non-finite regression")

    if not np.isfinite(points).all():

        raise ValueError("Invalid points")

    if not np.isfinite(strides).all():

        raise ValueError("Invalid strides")

    if np.any(strides <= 0):

        raise ValueError("Non-positive stride")

    stride_column = strides[:, None]

    offsets = np.clip(
        encoded[:, :2],
        -INPUT_SIZE / stride_column,
        INPUT_SIZE / stride_column
    )

    log_sizes = np.clip(
        encoded[:, 2:],
        np.log(1e-3 / stride_column),
        np.log(
            INPUT_SIZE * 2.0 / stride_column
        )
    )

    centers = (
        points + offsets * stride_column
    )

    sizes = (
        np.exp(log_sizes) * stride_column
    )

    boxes = np.concatenate([
        centers - sizes / 2.0,
        centers + sizes / 2.0
    ], axis=-1)

    if clip:

        boxes = np.clip(
            boxes,
            0.0,
            float(INPUT_SIZE)
        )

    if not np.isfinite(boxes).all():

        raise ValueError("Non-finite decoded boxes")

    return boxes.astype(np.float32)


def valid_box_mask(boxes):

    boxes = np.asarray(
        boxes,
        dtype=np.float32
    ).reshape(-1, 4)

    return (
        np.isfinite(boxes).all(axis=1)
        & (boxes[:, 2] > boxes[:, 0])
        & (boxes[:, 3] > boxes[:, 1])
    )


def iou_one_to_many(box, boxes):

    box = np.asarray(
        box,
        dtype=np.float64
    ).reshape(4)

    boxes = np.asarray(
        boxes,
        dtype=np.float64
    ).reshape(-1, 4)

    intersection_min = np.maximum(
        box[:2],
        boxes[:, :2]
    )

    intersection_max = np.minimum(
        box[2:],
        boxes[:, 2:]
    )

    intersection_size = np.maximum(
        intersection_max - intersection_min,
        0.0
    )

    intersection = np.prod(
        intersection_size,
        axis=1
    )

    area_a = np.prod(
        np.maximum(
            box[2:] - box[:2],
            0.0
        )
    )

    area_b = np.prod(
        np.maximum(
            boxes[:, 2:] - boxes[:, :2],
            0.0
        ),
        axis=1
    )

    union = (
        area_a + area_b - intersection
    )

    return np.divide(
        intersection,
        union,
        out=np.zeros_like(intersection),
        where=union > 0
    )


def nms(boxes, scores, iou_threshold):

    boxes = np.asarray(
        boxes,
        dtype=np.float32
    ).reshape(-1, 4)

    scores = np.asarray(
        scores,
        dtype=np.float32
    ).reshape(-1)

    if len(boxes) != len(scores):

        raise ValueError("Box-score length mismatch")

    if not 0.0 <= iou_threshold <= 1.0:

        raise ValueError("Invalid NMS threshold")

    if not np.isfinite(scores).all():

        raise ValueError("Non-finite scores")

    if not valid_box_mask(boxes).all():

        raise ValueError("Invalid NMS boxes")

    # Stable ordering makes equal-score results reproducible.
    order = np.argsort(
        -scores,
        kind="stable"
    )

    keep = []

    while len(order):

        current = int(order[0])

        keep.append(current)

        remaining = order[1:]

        if len(remaining) == 0:

            break

        overlaps = iou_one_to_many(
            boxes[current],
            boxes[remaining]
        )

        order = remaining[
            overlaps <= iou_threshold
        ]

    return np.asarray(
        keep,
        dtype=np.int64
    )


def postprocess(
    acne_logits,
    box_regression,
    confidence_threshold,
    nms_iou_threshold,
    points=None,
    strides=None
):

    if not 0.0 <= confidence_threshold <= 1.0:

        raise ValueError("Invalid confidence threshold")

    if not 0.0 <= nms_iou_threshold <= 1.0:

        raise ValueError("Invalid NMS threshold")

    logits = np.asarray(acne_logits)
    regression = np.asarray(box_regression)

    if logits.dtype != np.float32:

        raise TypeError("Logits must be Float32")

    if regression.dtype != np.float32:

        raise TypeError("Regression must be Float32")

    if logits.shape == (1, NUM_POINTS, 1):

        logits = logits[0, :, 0]

    elif logits.shape == (NUM_POINTS, 1):

        logits = logits[:, 0]

    elif logits.shape != (NUM_POINTS,):

        raise ValueError("Invalid logits shape")

    if regression.shape == (1, NUM_POINTS, 4):

        regression = regression[0]

    if regression.shape != (NUM_POINTS, 4):

        raise ValueError("Invalid regression shape")

    if not np.isfinite(logits).all():

        raise ValueError("Non-finite model logits")

    if not np.isfinite(regression).all():

        raise ValueError("Non-finite model regression")

    if points is None and strides is None:

        points, strides = build_geometry()

    elif points is None or strides is None:

        raise ValueError("Incomplete geometry")

    points = np.asarray(
        points,
        dtype=np.float32
    )

    strides = np.asarray(
        strides,
        dtype=np.float32
    )

    if points.shape != (NUM_POINTS, 2):

        raise ValueError("Invalid points shape")

    if strides.shape != (NUM_POINTS,):

        raise ValueError("Invalid strides shape")

    if not np.isfinite(points).all():

        raise ValueError("Invalid point geometry")

    if not np.isfinite(strides).all():

        raise ValueError("Invalid stride geometry")

    if np.any(strides <= 0):

        raise ValueError("Invalid stride values")

    scores = stable_sigmoid(logits)

    candidate_indices = np.flatnonzero(
        scores >= confidence_threshold
    )

    if len(candidate_indices) == 0:

        return {
            "boxes": np.empty(
                (0, 4),
                dtype=np.float32
            ),

            "scores": np.empty(
                (0,),
                dtype=np.float32
            ),

            "point_indices": np.empty(
                (0,),
                dtype=np.int64
            ),

            "raw_max_score": float(scores.max()),

            "confidence_candidates": 0,

            "invalid_boxes_rejected": 0,

            "nms_suppressed": 0
        }

    decoded = decode_boxes(
        regression[candidate_indices],
        points[candidate_indices],
        strides[candidate_indices],
        clip=True
    )

    valid = valid_box_mask(decoded)

    rejected = int((~valid).sum())

    valid_boxes = decoded[valid]

    valid_indices = candidate_indices[valid]

    valid_scores = scores[valid_indices]

    keep = nms(
        valid_boxes,
        valid_scores,
        nms_iou_threshold
    )

    return {
        "boxes": valid_boxes[keep],

        "scores": valid_scores[keep],

        "point_indices": valid_indices[keep],

        "raw_max_score": float(scores.max()),

        "confidence_candidates": int(
            len(candidate_indices)
        ),

        "invalid_boxes_rejected": rejected,

        "nms_suppressed": int(
            len(valid_boxes) - len(keep)
        )
    }


def to_acne_result(
    detections,
    original_width=416,
    original_height=416
):

    if (
        not np.isfinite(original_width)
        or not np.isfinite(original_height)
        or original_width <= 0
        or original_height <= 0
    ):

        raise ValueError("Invalid original dimensions")

    boxes = np.asarray(
        detections["boxes"],
        dtype=np.float64
    ).reshape(-1, 4)

    if not valid_box_mask(boxes).all():

        raise ValueError("Invalid final boxes")

    if np.any(boxes < 0) or np.any(boxes > INPUT_SIZE):

        raise ValueError("Boxes outside model image")

    scale = np.asarray([
        original_width / INPUT_SIZE,
        original_height / INPUT_SIZE,
        original_width / INPUT_SIZE,
        original_height / INPUT_SIZE
    ], dtype=np.float64)

    restored_boxes = boxes * scale

    locations = restored_boxes.tolist()

    count = len(locations)

    return {
        "acne_detected": bool(count > 0),
        "acne_measure": int(count),
        "acne_locations": locations
    }
