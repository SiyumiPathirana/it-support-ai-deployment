import argparse
import json
from pathlib import Path

import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--test-data", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()

    model = joblib.load(args.model_path)
    test_df = pd.read_csv(args.test_data)

    required_columns = {"text", "category_truth"}

    if not required_columns.issubset(test_df.columns):
        raise ValueError("Test dataset has missing columns")

    if test_df[["text", "category_truth"]].isna().any().any():
        raise ValueError("Test dataset contains missing values")

    predictions = model.predict(test_df["text"])

    metrics = {
        "accuracy": float(
            accuracy_score(test_df["category_truth"], predictions)
        ),
        "macro_f1": float(
            f1_score(
                test_df["category_truth"],
                predictions,
                average="macro",
                zero_division=0
            )
        ),
        "classification_report": classification_report(
            test_df["category_truth"],
            predictions,
            output_dict=True,
            zero_division=0
        )
    }

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / "metrics.json", "w") as file:
        json.dump(metrics, file, indent=4)

    print("Evaluation completed")
    print("Accuracy:", round(metrics["accuracy"], 4))
    print("Macro F1:", round(metrics["macro_f1"], 4))
    print("Metrics saved to:", output_dir / "metrics.json")


if __name__ == "__main__":
    main()