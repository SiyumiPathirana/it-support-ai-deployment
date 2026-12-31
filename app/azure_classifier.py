import os

import requests


ALLOWED_CATEGORIES = {
    "O365",
    "Computer-Services",
    "Software",
    "Fileservice",
    "Active Directory",
    "Support general",
}


class ClassificationError(Exception):
    """A safe error for Azure ML classification failures."""


def classify_ticket(ticket):
    """Classify one ticket using the Azure ML online endpoint."""

    if not isinstance(ticket, str) or not ticket.strip():
        raise ClassificationError("Please enter a ticket description.")

    if len(ticket) > 5000:
        raise ClassificationError("Ticket exceeds 5000 characters.")

    endpoint_url = os.environ.get("AZURE_ML_SCORING_URI")
    api_key = os.environ.get("AZURE_ML_ENDPOINT_KEY")

    if not endpoint_url or not api_key:
        raise ClassificationError(
            "Azure ML endpoint is not configured or available."
        )

    if not endpoint_url.startswith("https://"):
        raise ClassificationError(
            "Azure ML scoring URL must use HTTPS."
        )

    try:
        response = requests.post(
            endpoint_url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={"texts": [ticket]},
            timeout=30,
        )

        response.raise_for_status()
        result = response.json()

        if not isinstance(result, dict):
            raise ClassificationError(
                "Azure ML returned an invalid response."
            )

        predictions = result.get("predictions")

        if (
            not isinstance(predictions, list)
            or len(predictions) != 1
            or predictions[0] not in ALLOWED_CATEGORIES
        ):
            raise ClassificationError(
                "Azure ML returned an invalid prediction."
            )

        return predictions[0]

    except requests.RequestException:
        raise ClassificationError(
            "Azure ML classification is temporarily unavailable."
        ) from None

    except (ValueError, TypeError):
        raise ClassificationError(
            "Azure ML returned an unreadable response."
        ) from None