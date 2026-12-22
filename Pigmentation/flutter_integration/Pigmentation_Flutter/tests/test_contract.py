import json
import copy
import unittest

from pathlib import Path

from reference_adapter import (
    adapt_result,
    DETECTION_KEY,
    INDEX_KEY
)

ROOT = Path(__file__).resolve().parents[1]

EXAMPLES = json.loads(
    (
        ROOT / "examples/Original_CELL81_Results.json"
    ).read_text()
)

EXPECTED = json.loads(
    (
        ROOT / "examples/Adapted_External_Results.json"
    ).read_text()
)

class ContractTests(unittest.TestCase):

    def setUp(self):

        self.positive = copy.deepcopy(
            next(
                row["result"]
                for row in EXAMPLES
                if row["result"]["experimental_prediction"][
                    DETECTION_KEY
                ] is True
            )
        )

        self.negative = copy.deepcopy(
            next(
                row["result"]
                for row in EXAMPLES
                if row["result"]["experimental_prediction"][
                    DETECTION_KEY
                ] is False
            )
        )

    def test_all_nine_actual_examples(self):

        self.assertEqual(len(EXAMPLES), 9)

        for raw, expected in zip(EXAMPLES, EXPECTED):

            with self.subTest(
                image_id=raw["image_id"]
            ):

                self.assertEqual(
                    raw["image_id"],
                    expected["image_id"]
                )

                self.assertEqual(
                    adapt_result(raw["result"]),
                    expected["result"]
                )

    def test_positive_detection(self):

        result = adapt_result(self.positive)

        self.assertTrue(
            result["experimental"]["melasmaDetected"]
        )

    def test_negative_detection(self):

        result = adapt_result(self.negative)

        self.assertFalse(
            result["experimental"]["melasmaDetected"]
        )

        self.assertEqual(
            result["experimental"][
                "approximatePigmentationIndex"
            ],
            0.0
        )

    def test_invalid_detection_type(self):

        self.positive["experimental_prediction"][
            DETECTION_KEY
        ] = "true"

        with self.assertRaises(ValueError):

            adapt_result(self.positive)

    def test_missing_detection(self):

        del self.positive["experimental_prediction"][
            DETECTION_KEY
        ]

        with self.assertRaises(ValueError):

            adapt_result(self.positive)

    def test_missing_index(self):

        del self.positive["experimental_prediction"][
            INDEX_KEY
        ]

        with self.assertRaises(ValueError):

            adapt_result(self.positive)

    def test_negative_index(self):

        self.positive["experimental_prediction"][
            INDEX_KEY
        ] = -1

        with self.assertRaises(ValueError):

            adapt_result(self.positive)

    def test_out_of_range_index(self):

        self.positive["experimental_prediction"][
            INDEX_KEY
        ] = 101

        with self.assertRaises(ValueError):

            adapt_result(self.positive)

    def test_nonfinite_index(self):

        self.positive["experimental_prediction"][
            INDEX_KEY
        ] = float("nan")

        with self.assertRaises(ValueError):

            adapt_result(self.positive)

    def test_boolean_index_rejected(self):

        self.positive["experimental_prediction"][
            INDEX_KEY
        ] = True

        with self.assertRaises(ValueError):

            adapt_result(self.positive)

    def test_string_index_rejected(self):

        self.positive["experimental_prediction"][
            INDEX_KEY
        ] = "12.5"

        with self.assertRaises(ValueError):

            adapt_result(self.positive)

    def test_negative_nonzero_index_rejected(self):

        self.negative["experimental_prediction"][
            INDEX_KEY
        ] = 12.0

        with self.assertRaises(ValueError):

            adapt_result(self.negative)

    def test_negative_null_index_rejected(self):

        self.negative["experimental_prediction"][
            INDEX_KEY
        ] = None

        with self.assertRaises(ValueError):

            adapt_result(self.negative)

    def test_positive_zero_index_rejected(self):

        self.positive["experimental_prediction"][
            INDEX_KEY
        ] = 0.0

        with self.assertRaises(ValueError):

            adapt_result(self.positive)

    def test_positive_unavailable_index(self):

        self.positive["experimental_prediction"][
            INDEX_KEY
        ] = None

        result = adapt_result(self.positive)

        self.assertTrue(
            result["experimental"]["melasmaDetected"]
        )

        self.assertIsNone(
            result["experimental"][
                "approximatePigmentationIndex"
            ]
        )

    def test_float16_rejected(self):

        self.positive["model_variant"] = "Float16"

        with self.assertRaises(ValueError):

            adapt_result(self.positive)

    def test_wrong_model_version(self):

        self.positive["model_version"] = "unknown"

        with self.assertRaises(ValueError):

            adapt_result(self.positive)

    def test_production_fields_remain_null(self):

        result = adapt_result(self.positive)

        self.assertIsNone(
            result["pigmentationDetected"]
        )

        self.assertIsNone(
            result["pigmentationMeasure"]
        )

    def test_unapproved_production_value_rejected(self):

        self.positive["pigmentation_measure"] = 10

        with self.assertRaises(ValueError):

            adapt_result(self.positive)

    def test_progress_disabled(self):

        result = adapt_result(self.positive)

        self.assertFalse(
            result["progressCalculationEnabled"]
        )

        self.assertFalse(
            result["longitudinalComparisonValidated"]
        )

    def test_validation_flags(self):

        result = adapt_result(self.positive)

        self.assertFalse(
            result["measurementValidated"]
        )

        self.assertFalse(
            result["clinicallyValidated"]
        )

        self.assertFalse(
            result["productionApproved"]
        )

    def test_invalid_inference_time(self):

        self.positive["diagnostics"]["inference_ms"] = -1

        with self.assertRaises(ValueError):

            adapt_result(self.positive)

    def test_missing_inference_time(self):

        self.positive["diagnostics"].pop("inference_ms", None)

        result = adapt_result(self.positive)

        self.assertIsNone(result["inferenceMs"])

    def test_no_raw_image_fields(self):

        result = adapt_result(self.positive)

        for key in [
            "image",
            "rawImage",
            "imageBase64",
            "imageUrl"
        ]:

            self.assertNotIn(key, result)

if __name__ == "__main__":

    unittest.main(verbosity=2)
