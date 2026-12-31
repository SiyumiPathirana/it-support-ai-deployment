import unittest


MODEL_NAME = "it-support-ticket-classifier"
MIN_MACRO_F1 = 0.65
MIN_CATEGORY_RECALL = 0.45


def verify_rollback_candidate(model, target_version):
    """
    Verify whether a registered model is eligible
    to be selected as a rollback candidate.

    This is a local metadata validation.
    It does not deploy or modify Azure resources.
    """

    if not isinstance(model, dict):
        return False

    if model.get("name") != MODEL_NAME:
        return False

    if str(model.get("version")) != str(target_version):
        return False

    tags = model.get("tags")

    if not isinstance(tags, dict):
        return False

    if tags.get("approval_gate") != "passed":
        return False

    try:
        macro_f1 = float(tags["macro_f1"])
        min_recall = float(tags["minimum_recall"])
    except (KeyError, TypeError, ValueError):
        return False

    import math

    if not math.isfinite(macro_f1) or not math.isfinite(min_recall):
        return False

    return (
        macro_f1 >= MIN_MACRO_F1
        and min_recall >= MIN_CATEGORY_RECALL
    )


class TestRollbackVerification(unittest.TestCase):

    def setUp(self):
        # Metadata based on the approved model version 1
        # previously confirmed in the Azure ML registry.
        self.approved_model = {
            "name": MODEL_NAME,
            "version": "1",
            "stage": "Development",
            "tags": {
                "approval_gate": "passed",
                "macro_f1": "0.7494",
                "minimum_recall": "0.4792",
            },
        }

    def test_approved_model_eligible(self):
        self.assertTrue(
            verify_rollback_candidate(self.approved_model, "1")
        )

    def test_unapproved_model_rejected(self):
        model = {
            **self.approved_model,
            "tags": {
                **self.approved_model["tags"],
                "approval_gate": "failed",
            },
        }
        self.assertFalse(
            verify_rollback_candidate(model, "1")
        )

    def test_wrong_version_rejected(self):
        self.assertFalse(
            verify_rollback_candidate(self.approved_model, "2")
        )

    def test_low_macro_f1_rejected(self):
        model = {
            **self.approved_model,
            "tags": {
                **self.approved_model["tags"],
                "macro_f1": "0.60",
            },
        }
        self.assertFalse(
            verify_rollback_candidate(model, "1")
        )

    def test_low_recall_rejected(self):
        model = {
            **self.approved_model,
            "tags": {
                **self.approved_model["tags"],
                "minimum_recall": "0.40",
            },
        }
        self.assertFalse(
            verify_rollback_candidate(model, "1")
        )

    def test_missing_approval_tags_rejected(self):
        model = {
            **self.approved_model,
            "tags": {},
        }
        self.assertFalse(
            verify_rollback_candidate(model, "1")
        )


if __name__ == "__main__":
    unittest.main()