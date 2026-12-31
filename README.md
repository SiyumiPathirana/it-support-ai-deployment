
# AI-Assisted IT Support Ticket Management

Applied AI Deployment Assessment | MSc in Data Science and AI | University of Moratuwa

## 1. Project Overview

This project demonstrates the deployment and safe consumption of two AI capabilities for IT support:

1. A custom machine learning model that classifies IT support tickets into six categories.
2. A Gemini foundation model integration that generates draft troubleshooting responses for IT support staff.

The prototype uses Azure Machine Learning for training, evaluation, model registration, deployment, and authenticated classification inference. GitHub Actions provides a separate, controlled deployment workflow.

The Azure ML classifier and Gemini assistant have been tested separately. An automatic end-to-end connection between them has not been demonstrated.

## 2. Ticket Categories

The classification model supports:

- O365
- Computer-Services
- Software
- Fileservice
- Active Directory
- Support general

## 3. Architecture

### Custom ML Model

Training data → Azure ML training → Evaluation → Approval gate → Model registration → GitHub Actions deployment → Azure ML online endpoint → Authenticated inference

The registration gate requires:

- Macro F1-score >= 0.65
- Minimum category recall >= 0.45

Both thresholds must be satisfied. A failing model is rejected and cannot proceed through the approved registration workflow.

### Foundation Model Assistant

IT support ticket → Input validation and PII redaction → Gemini API → Output validation → Draft support response

A predefined safe fallback is returned when the API key is unavailable, an API request fails, or the generated output fails validation.

The assistant is implemented in `src/fm_assistant.py`.

## 4. Machine Learning Implementation

The classifier uses:

- Word-level TF-IDF features with unigrams and bigrams.
- Character-level TF-IDF features using 3–5 character n-grams.
- A Logistic Regression classifier with balanced class weights.

The model is saved as `model.joblib`.

Evaluation generates `metrics.json`, containing accuracy, macro F1-score, and a classification report with category-level metrics.

The approval gate produces `approval.json` for passing models. The registration script independently checks the evaluation results and approval evidence before registering the model.

## 5. Azure ML Deployment

The configured Azure resources include:

| Resource | Configuration |
| --- | --- |
| Resource group | `rg-it-support-ai-dev` |
| Workspace | `mlw-it-support-ai-dev` |
| Training compute | `cpu-it-support-dev` |
| Model | `it-support-ticket-classifier` |
| Deployment model version | `1` |
| Online endpoint | `it-support-classifier-dev` |
| Deployment | `blue` |
| Authentication | Key-based |
| Deployment instance | `Standard_DS2_v2` |

The deployment uses `deployment/score.py` for inference.

The scoring function accepts a JSON object containing a `texts` list with 1–32 nonempty strings, each at most 5,000 characters.

Example request:

```json
{
  "texts": [
    "Microsoft Outlook is not opening on my laptop."
  ]
}
```

The response contains predicted categories and a model-version field.

The endpoint configuration uses model version 1. The scoring script also returns a hardcoded model-version value of `1`, so this response field should not be treated as independent registry-version verification.

## 6. GitHub Actions CI/CD

The repository includes separate GitHub Actions workflows for model verification and deployment provisioning.

The reviewed workflows:

- Use manual `workflow_dispatch` triggers.
- Authenticate to Azure using OpenID Connect (OIDC).
- Verify the registered model version and approval metadata.
- Recheck the macro F1 and minimum recall thresholds.
- Support deployment verification and controlled provisioning.

The provisioning workflow supports:

- `CHECK_ONLY`: Validate prerequisites without creating resources.
- `DEPLOY`: Create the blue deployment when the configured prerequisites are satisfied.

The reviewed deployment configuration currently supports model version 1.

## 7. Foundation Model Integration

The foundation model assistant uses Google's Gemini API through the `google-genai` Python SDK.

Configured model: `gemini-3.8-flash`

The assistant applies:

- Email-address redaction.
- Phone-number redaction.
- Basic password and secret redaction.
- Supported-category validation.
- Ticket-length validation.
- Response-length validation.
- Checks for known unsafe output patterns.
- Safe fallback handling for missing API keys and API failures.

These safeguards reduce identifiable risks but do not guarantee that all sensitive information or unsafe responses will be detected.

### Live Integration Test

A live Gemini API test generated a troubleshooting response for the synthetic ticket:

> Microsoft Outlook is not opening on my laptop.

The response included basic troubleshooting guidance and escalation advice.

Eight FM assistant unit tests were reported as passing.

## 8. Repository Structure

```text
it-support-ai-deployment/
├── .github/
│   └── workflows/
├── data/
├── deployment/
│   ├── blue_deployment.yml
│   ├── conda.yml
│   ├── endpoint.yml
│   └── score.py
├── docs/
│   ├── architecture/
│   ├── Proposal.md
│   └── Technical_Decision_Note.md
├── evidence/
├── notebooks/
├── pipelines/
│   ├── approval_gate_component.yml
│   ├── evaluate_component.yml
│   ├── ml_pipeline.yml
│   ├── register_component.yml
│   ├── register_retry_job.yml
│   └── train_component.yml
├── src/
│   ├── approval_gate.py
│   ├── evaluate.py
│   ├── fm_assistant.py
│   ├── register_approved_model.py
│   └── train.py
├── tests/
└── README.md
```

## 9. Setup and Execution

### Prerequisites

- Python and pip
- An Azure subscription with access to Azure Machine Learning
- Azure CLI with the Azure ML extension for cloud operations
- A Gemini API key for foundation model testing
- Access to the configured Azure resources for reproducing cloud deployment

### Install Python Dependencies

From the repository root:

```bash
python -m pip install pandas scikit-learn joblib google-genai
```

Azure ML training and deployment dependencies are separately specified in the component and deployment environment configurations.

### Run Foundation Model Tests

```bash
python -m unittest discover -s tests -p "test_fm_assistant.py" -v
```

### Test Gemini Integration

Set `GEMINI_API_KEY` securely as an environment variable. Do not commit the key or store it in source code.

Then run:

```bash
python -c "from src.fm_assistant import generate_support_response; print(generate_support_response('Microsoft Outlook is not opening on my laptop.', 'O365'))"
```

A successful request should produce a draft support response. Invalid requests, unsafe output, or dependency failures may return the predefined safe fallback.

### Validate the Azure ML Pipeline

With Azure CLI authentication and the Azure ML extension configured:

```bash
az ml job validate \
  --file pipelines/ml_pipeline.yml \
  --resource-group rg-it-support-ai-dev \
  --workspace-name mlw-it-support-ai-dev
```

Running the full pipeline or provisioning cloud resources may incur Azure charges. Existing resources and permissions should be checked before execution.

## 10. Failure Handling and Rollback

Models that fail the approval thresholds are rejected before approved registration.

The registration script also rejects missing or invalid approval evidence, inconsistent metrics, and models that do not satisfy the thresholds.

For deployment rollback, the intended procedure is to:

1. Identify a previously approved model version.
2. Update the deployment configuration to reference that version.
3. Deploy it through the controlled release process.
4. Verify the deployed model identity and authenticated predictions.
5. Preserve verification evidence.

A live rollback has not been demonstrated in the material reviewed.

## 11. Supporting Evidence

Supporting evidence is maintained in the `evidence/` directory.

Examples include:

- `azure_four_stage_pipeline_validation.png`
- `azure_model_registered_v1.png`
- `azure_training_completed.png`
- `azure_train_evaluate_completed.png`
- `azure_authenticated_inference_success.png`
- `github_actions_approval_gate_pass.png`
- `github_actions_blue_deployment_success.png`
- `github_actions_oidc_success.png`
- `model_gate_fail.png`
- `fm_assistant_live_test.md`
- `fm_assistant_live_test proof.png`

The technical decision note is available in `docs/Technical_Decision_Note.md`.

## 12. Limitations

- The classifier and foundation model have been demonstrated as separate capabilities.
- Automated low-confidence routing to human reviewers is not implemented in the reviewed scoring script.
- The deployment configuration currently references model version 1.
- The implemented PII and output checks are basic safeguards rather than comprehensive security guarantees.
- Rollback is documented as a proposed procedure rather than a completed live operation.

## 13. Security and Cost Considerations

- API keys and Azure credentials must not be committed.
- GitHub Actions uses OIDC for Azure authentication.
- Azure ML inference uses endpoint authentication.
- Only synthetic or approved data should be used.
- Cloud resources should be cleaned up after required evidence is captured.