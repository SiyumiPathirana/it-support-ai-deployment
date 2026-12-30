import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--metrics-path", required=True)
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--approval-path", required=True)
    parser.add_argument("--subscription-id", required=True)
    parser.add_argument("--resource-group", required=True)
    parser.add_argument("--workspace-name", required=True)
    args = parser.parse_args()

    # Step 1: Verify the approval artifact
    approval_path = Path(args.approval_path)

    if not approval_path.is_file():
        print("REJECTED: Approval artifact missing.")
        raise SystemExit(1)

    try:
        with approval_path.open(encoding="utf-8") as f:
            approval = json.load(f)
    except (OSError, ValueError):
        print("REJECTED: Approval artifact invalid.")
        raise SystemExit(1)

    if not isinstance(approval, dict) or approval.get("approved") is not True:
        print("REJECTED: Model has no valid PASS approval.")
        raise SystemExit(1)

    # Step 2: Load the evaluation metrics
    with open(args.metrics_path, encoding="utf-8") as f:
        metrics = json.load(f)

    categories = [
        "Active Directory",
        "Computer-Services",
        "Fileservice",
        "O365",
        "Software",
        "Support general",
    ]

    report = metrics["classification_report"]
    macro_f1 = float(metrics["macro_f1"])
    recalls = [float(report[c]["recall"]) for c in categories]
    min_recall = min(recalls)

    # Step 3: Check approval artifact consistency
    if (
        approval.get("macro_f1_threshold") != 0.65
        or approval.get("minimum_recall_threshold") != 0.45
        or abs(float(approval.get("macro_f1", -1)) - macro_f1) > 0.0001
        or abs(
            float(approval.get("minimum_category_recall", -1))
            - min_recall
        ) > 0.0001
    ):
        print("REJECTED: Approval artifact and evaluation metrics disagree.")
        raise SystemExit(1)

    print("Macro F1:", round(macro_f1, 4))
    print("Minimum category recall:", round(min_recall, 4))

    # Step 4: Independently enforce the thresholds
    if macro_f1 < 0.65 or min_recall < 0.45:
        print("REJECTED: Model registration blocked.")
        raise SystemExit(1)

    # Step 5: Verify the model artifact
    model_path = Path(args.model_path)

    if not model_path.is_file():
        raise FileNotFoundError("Model file not found")

    # Step 6: Authenticate only after all checks pass
    from azure.ai.ml import MLClient
    from azure.ai.ml.entities import Model
    from azure.ai.ml.constants import AssetTypes
    from azure.identity import DefaultAzureCredential

    client = MLClient(
        DefaultAzureCredential(),
        args.subscription_id,
        args.resource_group,
        args.workspace_name,
    )

    # Step 7: Register as a Development model
    model = Model(
        name="it-support-ticket-classifier",
        path=str(model_path),
        type=AssetTypes.CUSTOM_MODEL,
        description="Six-category IT support classifier",
        stage="Development",
        tags={
            "approval_gate": "passed",
            "macro_f1": str(round(macro_f1, 4)),
            "minimum_recall": str(round(min_recall, 4)),
        },
    )

    registered = client.models.create_or_update(model)
    print("REGISTERED:", registered.name, registered.version)


if __name__ == "__main__":
    main()