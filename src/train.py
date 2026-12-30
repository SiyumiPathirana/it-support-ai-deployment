import argparse
from pathlib import Path

import joblib
import pandas as pd

from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-data", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()

    df = pd.read_csv(args.train_data)

    required_columns = {"text", "category_truth"}

    if not required_columns.issubset(df.columns):
        raise ValueError("Training dataset has missing columns")

    if df[["text", "category_truth"]].isna().any().any():
        raise ValueError("Training dataset contains missing values")

    model = Pipeline([
        ("features", FeatureUnion([
            ("word", TfidfVectorizer(
                ngram_range=(1, 2),
                min_df=2,
                sublinear_tf=True
            )),
            ("char", TfidfVectorizer(
                analyzer="char_wb",
                ngram_range=(3, 5),
                min_df=2,
                sublinear_tf=True
            ))
        ])),
        ("classifier", LogisticRegression(
            max_iter=1500,
            class_weight="balanced",
            random_state=42
        ))
    ])

    model.fit(df["text"], df["category_truth"])

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, output_dir / "model.joblib")

    print("Combined model trained successfully")
    print("Training records:", len(df))
    print("Model saved:", output_dir / "model.joblib")


if __name__ == "__main__":
    main()