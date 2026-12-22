
import numpy as np

from scipy.optimize import linear_sum_assignment


INPUT_SIZE = 416

CENTER_RADIUS = 1.5

MAX_ADDITIONAL_POSITIVES = 4

EPSILON = 1e-6


def encode_boxes(boxes, points, strides):

    boxes = np.asarray(
        boxes,
        dtype=np.float32
    ).reshape(-1, 4)

    points = np.asarray(
        points,
        dtype=np.float32
    )

    strides = np.asarray(
        strides,
        dtype=np.float32
    )

    assert points.shape == (len(boxes), 2)
    assert strides.shape == (len(boxes),)
    assert (strides > 0).all()

    widths = boxes[:, 2] - boxes[:, 0]
    heights = boxes[:, 3] - boxes[:, 1]

    assert (widths > 0).all()
    assert (heights > 0).all()

    centers = (
        boxes[:, :2] + boxes[:, 2:]
    ) / 2.0

    offsets = (
        centers - points
    ) / strides[:, None]

    log_width = np.log(
        widths / strides
    )

    log_height = np.log(
        heights / strides
    )

    encoded = np.column_stack([
        offsets[:, 0],
        offsets[:, 1],
        log_width,
        log_height
    ]).astype(np.float32)

    assert np.isfinite(encoded).all()

    return encoded


def decode_boxes(
    encoded,
    points,
    strides,
    clip=False,
    safe_prediction=False
):

    encoded = np.asarray(
        encoded,
        dtype=np.float32
    ).reshape(-1, 4)

    points = np.asarray(
        points,
        dtype=np.float32
    )

    strides = np.asarray(
        strides,
        dtype=np.float32
    )

    assert points.shape == (len(encoded), 2)
    assert strides.shape == (len(encoded),)

    assert np.isfinite(encoded).all()
    assert (strides > 0).all()

    offsets = encoded[:, :2]

    log_sizes = encoded[:, 2:]

    if safe_prediction:

        # Numerical safety for future raw predictions.
        # These bounds are not confidence thresholds.

        offsets = np.clip(
            offsets,
            -INPUT_SIZE / strides[:, None],
            INPUT_SIZE / strides[:, None]
        )

        log_sizes = np.clip(
            log_sizes,
            np.log(
                1e-3 / strides[:, None]
            ),
            np.log(
                INPUT_SIZE * 2 / strides[:, None]
            )
        )

    centers = (
        points
        + offsets * strides[:, None]
    )

    sizes = (
        np.exp(log_sizes)
        * strides[:, None]
    )

    half_sizes = sizes / 2.0

    decoded = np.concatenate([
        centers - half_sizes,
        centers + half_sizes
    ], axis=1).astype(np.float32)

    assert np.isfinite(decoded).all()

    if clip:

        decoded = np.clip(
            decoded,
            0,
            INPUT_SIZE
        )

    return decoded


def assign_targets(
    boxes,
    points,
    strides
):

    boxes = np.asarray(
        boxes,
        dtype=np.float32
    ).reshape(-1, 4)

    points = np.asarray(
        points,
        dtype=np.float32
    )

    strides = np.asarray(
        strides,
        dtype=np.float32
    )

    num_points = len(points)
    num_boxes = len(boxes)

    labels = np.zeros(
        num_points,
        dtype=np.int8
    )

    regression = np.zeros(
        (num_points, 4),
        dtype=np.float32
    )

    matched_gt = np.full(
        num_points,
        -1,
        dtype=np.int32
    )

    primary_mask = np.zeros(
        num_points,
        dtype=bool
    )

    if num_boxes == 0:

        return {
            "labels": labels,
            "regression": regression,
            "matched_gt": matched_gt,
            "primary_mask": primary_mask,
            "unassigned_gt": [],
            "fallback_gt": [],
            "outside_primary_gt": []
        }

    assert np.isfinite(boxes).all()
    assert (boxes >= 0).all()
    assert (boxes <= INPUT_SIZE).all()

    widths = boxes[:, 2] - boxes[:, 0]
    heights = boxes[:, 3] - boxes[:, 1]

    assert (widths > 0).all()
    assert (heights > 0).all()

    centers = (
        boxes[:, :2] + boxes[:, 2:]
    ) / 2.0

    px = points[None, :, 0]
    py = points[None, :, 1]

    dx = np.abs(
        px - centers[:, None, 0]
    )

    dy = np.abs(
        py - centers[:, None, 1]
    )

    normalized_dx = (
        dx / strides[None, :]
    )

    normalized_dy = (
        dy / strides[None, :]
    )

    center_distance = np.sqrt(
        normalized_dx ** 2
        + normalized_dy ** 2
    )

    inside = (
        (px > boxes[:, None, 0] + EPSILON)
        & (py > boxes[:, None, 1] + EPSILON)
        & (px < boxes[:, None, 2] - EPSILON)
        & (py < boxes[:, None, 3] - EPSILON)
    )

    local = (
        (normalized_dx <= CENTER_RADIUS)
        & (normalized_dy <= CENTER_RADIUS)
    )

    box_scale = np.maximum(
        widths,
        heights
    )

    preferred_stride = np.where(
        box_scale <= 64,
        8,
        np.where(
            box_scale <= 128,
            16,
            32
        )
    )

    preferred_level = (
        strides[None, :]
        == preferred_stride[:, None]
    )

    preferred = (
        inside
        & local
        & preferred_level
    )

    level_penalty = np.abs(
        np.log2(
            strides[None, :]
            / preferred_stride[:, None]
        )
    )

    # Prefer local, interior points.
    # Exterior local points remain valid when needed.

    cost = (
        center_distance
        + 0.25 * level_penalty
        + 2.0 * (~preferred)
        + 2.0 * (~inside)
    )

    valid = local

    valid_cost = np.where(
        valid,
        cost,
        1e9
    ).astype(np.float64)

    dummy_cost = np.full(
        (num_boxes, num_boxes),
        1e6,
        dtype=np.float64
    )

    matching_cost = np.concatenate([
        valid_cost,
        dummy_cost
    ], axis=1)

    gt_indices, point_indices = (
        linear_sum_assignment(
            matching_cost
        )
    )

    fallback_gt = []
    outside_primary_gt = []

    # Unique primary location for each lesion.

    for gt_idx, point_idx in zip(
        gt_indices,
        point_indices
    ):

        if point_idx >= num_points:
            continue

        if not valid[gt_idx, point_idx]:
            continue

        labels[point_idx] = 1
        matched_gt[point_idx] = gt_idx
        primary_mask[point_idx] = True

        if not preferred[gt_idx, point_idx]:

            fallback_gt.append(
                int(gt_idx)
            )

        if not inside[gt_idx, point_idx]:

            outside_primary_gt.append(
                int(gt_idx)
            )

    primary_assigned = set(
        matched_gt[primary_mask].tolist()
    )

    # Additional positives remain strictly interior.
    # Exterior fallback is used only for primary targets.

    candidates = []

    for gt_idx in sorted(primary_assigned):

        available = np.flatnonzero(
            preferred[gt_idx]
            & (matched_gt < 0)
        )

        for point_idx in available:

            candidates.append((
                float(cost[gt_idx, point_idx]),
                int(gt_idx),
                int(point_idx)
            ))

    candidates.sort()

    extra_counts = np.zeros(
        num_boxes,
        dtype=np.int32
    )

    for _, gt_idx, point_idx in candidates:

        if matched_gt[point_idx] >= 0:
            continue

        if (
            extra_counts[gt_idx]
            >= MAX_ADDITIONAL_POSITIVES
        ):
            continue

        labels[point_idx] = 1
        matched_gt[point_idx] = gt_idx
        extra_counts[gt_idx] += 1

    # Ignore ambiguous interior points.

    ambiguous = (
        inside.any(axis=0)
        & (matched_gt < 0)
    )

    labels[ambiguous] = -1

    positive = labels == 1

    regression[positive] = encode_boxes(
        boxes[matched_gt[positive]],
        points[positive],
        strides[positive]
    )

    unassigned_gt = sorted(
        set(range(num_boxes))
        - primary_assigned
    )

    # Never silently convert an unrepresented lesion
    # into a background training target.

    for gt_idx in unassigned_gt:

        labels[
            local[gt_idx]
            & (matched_gt < 0)
        ] = -1

    return {
        "labels": labels,
        "regression": regression,
        "matched_gt": matched_gt,
        "primary_mask": primary_mask,
        "unassigned_gt": unassigned_gt,
        "fallback_gt": fallback_gt,
        "outside_primary_gt": outside_primary_gt
    }
