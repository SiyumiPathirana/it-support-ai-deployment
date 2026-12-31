import unittest
from unittest.mock import patch, MagicMock

from src.fm_assistant import (
    redact_pii,
    validate_response,
    generate_support_response,
    SAFE_FALLBACK,
)


class TestFMAssistant(unittest.TestCase):

    def test_email_redaction(self):
        result = redact_pii("Contact me at user@example.com")
        self.assertNotIn("user@example.com", result)
        self.assertIn("[EMAIL]", result)

    def test_phone_redaction(self):
        result = redact_pii("Call +94771234567 for assistance")
        self.assertNotIn("+94771234567", result)
        self.assertIn("[PHONE]", result)

    def test_password_redaction(self):
        result = redact_pii("My password: Secret123")
        self.assertNotIn("Secret123", result)
        self.assertIn("[REDACTED_SECRET]", result)

    def test_valid_response(self):
        self.assertTrue(
            validate_response(
                "Please restart the application and contact IT if needed."
            )
        )

    def test_unsafe_response_rejected(self):
        self.assertFalse(
            validate_response("Please share your password with me.")
        )

    def test_invalid_category_fallback(self):
        result = generate_support_response(
            "My email is not working",
            "Unknown Category",
        )
        self.assertEqual(result, SAFE_FALLBACK)

    def test_missing_key_fallback(self):
        with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
            result = generate_support_response(
                "My Office 365 account is locked",
                "O365",
            )
        self.assertEqual(result, SAFE_FALLBACK)

    @patch("src.fm_assistant.genai.Client")
    def test_api_failure_fallback(self, mock_client):
        mock_client.return_value.interactions.create.side_effect = (
            RuntimeError("Simulated API failure")
        )

        with patch.dict(
            "os.environ", {"GEMINI_API_KEY": "dummy-test-key"}
        ):
            result = generate_support_response(
                "My laptop cannot connect",
                "Computer-Services",
            )

        self.assertEqual(result, SAFE_FALLBACK)


if __name__ == "__main__":
    unittest.main()