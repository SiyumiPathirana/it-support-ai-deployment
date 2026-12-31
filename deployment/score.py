import json
import os
from pathlib import Path

import joblib

model = None


def init():
    global model

    model_dir = Path(os.environ["AZUREML_MODEL_DIR"])

    if model_dir.is_file():
        model_path = model_dir
    else:
        candidates = list(model_dir.rglob("model.joblib"))
        if len(candidates) != 1:
            raise RuntimeError(
                f"Expected one model.joblib, found {len(candidates)}"
            )
        model_path = candidates[0]

    model = joblib.load(model_path)


def run(raw_data):
    try:
        if model is None:
            raise RuntimeError("Model is not initialized")

        payload = (
            json.loads(raw_data)
            if isinstance(raw_data, str)
            else raw_data
        )

        if not isinstance(payload, dict):
            raise ValueError("Request must be a JSON object")

        texts = payload.get("texts")

        if (
            not isinstance(texts, list)
            or not texts
            or len(texts) > 32
            or any(
                not isinstance(text, str)
                or not text.strip()
                or len(text) > 5000
                for text in texts
            )
        ):
            raise ValueError(
                "texts must contain 1-32 nonempty strings, "
                "each at most 5000 characters"
            )

        predictions = model.predict(texts)

        return {
            "predictions": [
                str(label) for label in predictions
            ],
            "model_version": "1"
        }

    except (ValueError, TypeError, json.JSONDecodeError) as exc:
        return {"error": str(exc)}