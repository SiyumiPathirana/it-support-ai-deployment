import unittest
from unittest.mock import Mock

from deployment import score


class TestScoring(unittest.TestCase):

    def setUp(self):
        self.original_model = score.model
        score.model = Mock()
        score.model.predict.return_value = ["O365", "Software"]

    def tearDown(self):
        score.model = self.original_model

    def test_valid_request(self):
        result = score.run({
            "texts": [
                "Cannot access Office 365",
                "Software installation failed"
            ]
        })

        self.assertEqual(
            result["predictions"],
            ["O365", "Software"]
        )
        self.assertEqual(result["model_version"], "1")

    def test_empty_texts_rejected(self):
        result = score.run({"texts": []})
        self.assertIn("error", result)

    def test_invalid_input_rejected(self):
        result = score.run({"texts": [123]})
        self.assertIn("error", result)

    def test_missing_texts_rejected(self):
        result = score.run({})
        self.assertIn("error", result)


if __name__ == "__main__":
    unittest.main()