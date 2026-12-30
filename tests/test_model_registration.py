import json
import subprocess
import sys
from pathlib import Path

import pytest


SCRIPT = Path(__file__).resolve().parents[1] / "src" / "register_approved_model.py"

CATEGORIES = [
    "Active Directory",
    "Computer-Services",
    "Fileservice",
    "O365",
    "Software",
    "Support general",
]


def run_registration(tmp_path, macro_f1, recalls):
    metrics = {
        "macro_f1": macro_f1,
        "classification_report": {
            category: {"recall": recall}
            for category, recall in zip(CATEGORIES, recalls)
        },
    }

    metrics_file = tmp_path / "metrics.json"
    metrics_file.write_text(json.dumps(metrics), encoding="utf-8")

    return subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--metrics-path", str(metrics_file),
            "--model-path", str(tmp_path / "nonexistent.joblib"),
            "--subscription-id", "test-subscription",
            "--resource-group", "test-resource-group",
            "--workspace-name", "test-workspace",
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def test_rejects_low_macro_f1(tmp_path):
    result = run_registration(
        tmp_path, 0.60, [0.80] * 6
    )

    assert result.returncode == 1
    assert "REJECTED: Model registration blocked." in result.stdout


def test_rejects_low_category_recall(tmp_path):
    result = run_registration(
        tmp_path, 0.70, [0.80, 0.80, 0.80, 0.80, 0.40, 0.80]
    )

    assert result.returncode == 1
    assert "REJECTED: Model registration blocked." in result.stdout


def test_passing_metrics_reach_model_file_check(tmp_path):
    result = run_registration(
        tmp_path, 0.70, [0.80] * 6
    )

    assert result.returncode != 0
    assert "Model file not found" in result.stderr
    assert "REJECTED: Model registration blocked." not in result.stdout