import argparse
import json
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--metrics-path", required=True)
parser.add_argument("--approval-output-dir", default=None)
args = parser.parse_args()

with open(args.metrics_path, "r") as f:
    metrics = json.load(f)

macro_f1 = metrics["macro_f1"]
report = metrics["classification_report"]

categories = [
    "Active Directory",
    "Computer-Services",
    "Fileservice",
    "O365",
    "Software",
    "Support general"
]

min_recall = min(report[c]["recall"] for c in categories)

approved = macro_f1 >= 0.65 and min_recall >= 0.45

print("Macro F1:", round(macro_f1, 4))
print("Minimum category recall:", round(min_recall, 4))
print("Approval decision:", "PASS" if approved else "FAIL")

if not approved:
    sys.exit(1)

if args.approval_output_dir:
    from pathlib import Path

    output_dir = Path(args.approval_output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    approval_record = {
        "approved": True,
        "macro_f1": round(macro_f1, 4),
        "minimum_category_recall": round(min_recall, 4),
        "macro_f1_threshold": 0.65,
        "minimum_recall_threshold": 0.45
    }

    with open(output_dir / "approval.json", "w", encoding="utf-8") as f:
        json.dump(approval_record, f, indent=4)

    print("Approval artifact written: approval.json")