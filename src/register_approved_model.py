import argparse
import json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--metrics-path", required=True)
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--subscription-id", required=True)
    parser.add_argument("--resource-group", required=True)
    parser.add_argument("--workspace-name", required=True)
    args = parser.parse_args()

    with open(args.metrics_path, encoding="utf-8") as f:
        metrics = json.load(f)

    categories = [
        "Active Directory",
        "Computer-Services",
        "Fileservice",
        "O365",
        "Software",
        "Support general"
    ]

    report = metrics["classification_report"]
    macro_f1 = float(metrics["macro_f1"])
    recalls = [float(report[c]["recall"]) for c in categories]
    min_recall = min(recalls)

    print("Macro F1:", round(macro_f1, 4))
    print("Minimum category recall:", round(min_recall, 4))

    if macro_f1 < 0.65 or min_recall < 0.50:
        print("REJECTED: Model registration blocked.")
        raise SystemExit(1)

    model_path = Path(args.model_path)
    if not model_path.is_file():
        raise FileNotFoundError("Model file not found")

    from azure.ai.ml import MLClient
    from azure.ai.ml.entities import Model
    from azure.ai.ml.constants import AssetTypes
    from azure.identity import DefaultAzureCredential

    client = MLClient(
        DefaultAzureCredential(),
        args.subscription_id,
        args.resource_group,
        args.workspace_name
    )

    model = Model(
        name="it-support-ticket-classifier",
        path=str(model_path),
        type=AssetTypes.CUSTOM_MODEL,
        description="Six-category IT support classifier",
        stage="Development",
        tags={
            "approval_gate": "passed",
            "macro_f1": str(round(macro_f1, 4)),
            "minimum_recall": str(round(min_recall, 4))
        }
    )

    registered = client.models.create_or_update(model)
    print("REGISTERED:", registered.name, registered.version)


if __name__ == "__main__":
    main()