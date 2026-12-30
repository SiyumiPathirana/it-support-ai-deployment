
import json
import subprocess
import sys
from pathlib import Path

import pytest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "register_approved_model.py"
)

CATEGORIES = [
    "Active Directory",
    "Computer-Services",
    "Fileservice",
    "O365",
    "Software",
    "Support general",
]


def run_registration(
    tmp_path,
    macro_f1=0.70,
    recalls=None,
    approval_mode="valid",
):
    if recalls is None:
        recalls = [0.80] * len(CATEGORIES)

    metrics = {
        "macro_f1": macro_f1,
        "classification_report": {
            category: {"recall": recall}
            for category, recall in zip(CATEGORIES, recalls)
        },
    }

    metrics_file = tmp_path / "metrics.json"
    metrics_file.write_text(
        json.dumps(metrics),
        encoding="utf-8",
    )

    approval_file = tmp_path / "approval.json"

    approval = {
        "approved": True,
        "macro_f1": round(macro_f1, 4),
        "minimum_category_recall": round(min(recalls), 4),
        "macro_f1_threshold": 0.65,
        "minimum_recall_threshold": 0.45,
    }

    if approval_mode == "rejected":
        approval["approved"] = False

    elif approval_mode == "mismatch":
        approval["macro_f1"] = 0.99

    elif approval_mode == "invalid":
        approval_file.write_text(
            "{invalid json",
            encoding="utf-8",
        )

    if approval_mode not in ("missing", "invalid"):
        approval_file.write_text(
            json.dumps(approval),
            encoding="utf-8",
        )

    return subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--metrics-path",
            str(metrics_file),
            "--model-path",
            str(tmp_path / "nonexistent.joblib"),
            "--approval-path",
            str(approval_file),
            "--subscription-id",
            "test-subscription",
            "--resource-group",
            "test-resource-group",
            "--workspace-name",
            "test-workspace",
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def test_missing_approval_artifact(tmp_path):
    result = run_registration(
        tmp_path,
        approval_mode="missing",
    )

    assert result.returncode == 1
    assert "REJECTED: Approval artifact missing." in result.stdout


def test_invalid_approval_artifact(tmp_path):
    result = run_registration(
        tmp_path,
        approval_mode="invalid",
    )

    assert result.returncode == 1
    assert "REJECTED: Approval artifact invalid." in result.stdout


def test_rejected_approval_artifact(tmp_path):
    result = run_registration(
        tmp_path,
        approval_mode="rejected",
    )

    assert result.returncode == 1
    assert "REJECTED: Model has no valid PASS approval." in result.stdout


def test_inconsistent_approval_metrics(tmp_path):
    result = run_registration(
        tmp_path,
        approval_mode="mismatch",
    )

    assert result.returncode == 1
    assert (
        "REJECTED: Approval artifact and evaluation metrics disagree."
        in result.stdout
    )


def test_rejects_low_macro_f1(tmp_path):
    result = run_registration(
        tmp_path,
        macro_f1=0.60,
        recalls=[0.80, 0.80, 0.80, 0.80, 0.4792, 0.80],
    )

    assert result.returncode == 1
    assert "REJECTED: Model registration blocked." in result.stdout


def test_rejects_low_category_recall(tmp_path):
    result = run_registration(
        tmp_path,
        macro_f1=0.70,
        recalls=[0.80, 0.80, 0.80, 0.80, 0.4375, 0.80],
    )

    assert result.returncode == 1
    assert "REJECTED: Model registration blocked." in result.stdout


def test_passing_metrics_reach_model_file_check(tmp_path):
    result = run_registration(
        tmp_path,
        macro_f1=0.70,
        recalls=[0.80, 0.80, 0.80, 0.80, 0.4792, 0.80],
    )

    assert result.returncode != 0
    assert "Model file not found" in result.stderr
    assert "REGISTERED:" not in result.stdout