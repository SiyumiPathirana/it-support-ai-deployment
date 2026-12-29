import argparse
import json
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--metrics-path", required=True)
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

approved = macro_f1 >= 0.65 and min_recall >= 0.50

print("Macro F1:", round(macro_f1, 4))
print("Minimum category recall:", round(min_recall, 4))
print("Approval decision:", "PASS" if approved else "FAIL")

if not approved:
    sys.exit(1)