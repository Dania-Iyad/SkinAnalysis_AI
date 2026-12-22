import math

DETECTION_KEY = 'pigmentation_detected'
INDEX_KEY = 'pigmentation_measure'

MODEL_VERSION = "V4_Epoch06"
MODEL_VARIANT = "Float32"

MODEL_SHA256 = 'ffeaa803bcb8b6d0743a146b4ef8eed3ff5f8242365de20a48c797f8cff2ee9a'
CONFIGURATION_SHA256 = '0ee264836db986749f5813d6a4f09c6424c95fae824c36146ee69ca879437af4'

MEASUREMENT_TYPE = 'thresholded_soft_melasma_index'
MEASUREMENT_UNIT = 'index_0_100'
MEASUREMENT_VERSION = '1.0-experimental'


def adapt_result(raw):

    if not isinstance(raw, dict):

        raise ValueError("Expected JSON object")

    if raw.get("status") != "experimental_unvalidated_capture":

        raise ValueError("Unexpected source status")

    if raw.get("model_scope") != "melasma_focused":

        raise ValueError("Unexpected model scope")

    if raw.get("configuration_id") != "MELASMA_V4_E06_EXP_V1":

        raise ValueError("Unexpected configuration")

    if raw.get("measurement_type") != MEASUREMENT_TYPE:

        raise ValueError("Unexpected measurement type")

    if raw.get("measurement_unit") != MEASUREMENT_UNIT:

        raise ValueError("Unexpected measurement unit")

    if raw.get("measurement_version") != MEASUREMENT_VERSION:

        raise ValueError("Unexpected measurement version")

    for flag in [
        "measurement_validated",
        "longitudinal_comparison_validated",
        "clinically_validated",
        "capture_quality_validated",
        "whole_face_verified",
        "production_approved"
    ]:

        if raw.get(flag) is not False:

            raise ValueError(
                f"Unexpected validation flag: {flag}"
            )

    if raw.get("model_version") != MODEL_VERSION:

        raise ValueError("Unexpected model version")

    if raw.get("model_variant") != MODEL_VARIANT:

        raise ValueError("Unexpected model variant")

    if raw.get("pigmentation_detected") is not None:

        raise ValueError(
            "Unexpected validated detection result"
        )

    if raw.get("pigmentation_measure") is not None:

        raise ValueError(
            "Unexpected validated measurement result"
        )

    obj = raw.get("experimental_prediction")

    if not isinstance(obj, dict):

        raise ValueError("Missing experimental result")

    if DETECTION_KEY not in obj:

        raise ValueError("Missing detection field")

    if INDEX_KEY not in obj:

        raise ValueError("Missing index field")

    detected = obj[DETECTION_KEY]

    index = obj[INDEX_KEY]

    if type(detected) is not bool:

        raise ValueError("Detection must be boolean")

    if index is not None:

        if type(index) not in (int, float):

            raise ValueError("Index must be numeric")

        if not math.isfinite(index):

            raise ValueError("Non-finite index")

        if not 0 <= index <= 100:

            raise ValueError("Index outside valid range")

        index = float(index)

    if not detected and index != 0.0:

        raise ValueError(
            "Negative detection must have zero gated index"
        )

    if detected and index == 0.0:

        raise ValueError(
            "Positive detection cannot have zero gated index"
        )

    diagnostics = raw.get("diagnostics")

    if not isinstance(diagnostics, dict):

        raise ValueError("Missing diagnostics object")

    inference_ms = diagnostics.get("inference_ms")

    if inference_ms is not None:

        if (
            type(inference_ms) not in (int, float)
            or not math.isfinite(inference_ms)
            or inference_ms < 0
        ):

            raise ValueError("Invalid inference time")

        inference_ms = float(inference_ms)

    return {
        "schemaVersion": "1.0-draft",
        "status": "experimental",
        "modelScope": "melasma_focused",
        "modelVersion": MODEL_VERSION,
        "modelVariant": MODEL_VARIANT,
        "modelSha256": MODEL_SHA256,
        "configurationSha256": CONFIGURATION_SHA256,
        "pigmentationDetected": None,
        "pigmentationMeasure": None,
        "experimental": {
            "melasmaDetected": detected,
            "approximatePigmentationIndex": index,
            "measurementType": MEASUREMENT_TYPE,
            "measurementUnit": MEASUREMENT_UNIT,
            "measurementVersion": MEASUREMENT_VERSION
        },
        "inferenceMs": inference_ms,
        "measurementValidated": False,
        "longitudinalComparisonValidated": False,
        "progressCalculationEnabled": False,
        "clinicallyValidated": False,
        "productionApproved": False
    }
