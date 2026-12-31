# AI-Assisted IT Support Ticket Management

**Applied AI Deployment Assessment**  
MSc in Data Science and Artificial Intelligence  
University of Moratuwa

**Developed by:** Siyumi Pathirana

## 1. Project Overview

This project demonstrates an AI-assisted IT support ticket management prototype using Microsoft Azure Machine Learning and Google's Gemini API.

The system combines two AI capabilities:

1. **Custom ML classification:** An Azure ML-hosted text classifier predicts the category of an incoming IT support ticket.
2. **Foundation model assistance:** Gemini generates a draft troubleshooting response using the ticket description and predicted category.

A Streamlit application integrates these capabilities into a single workflow.

The project also demonstrates cloud-based model training, evaluation, approval gating, model registration, controlled CI/CD deployment, authenticated inference, input privacy checks, output validation, safety controls, and dependency failure handling.

The primary objective is to demonstrate reliable and controlled AI deployment rather than build a production-ready helpdesk platform.

## 2. Implemented Workflow

```text
IT Support Ticket
       |
       v
Streamlit Application
       |
       v
Input Validation
       |
       v
Azure ML Managed Online Endpoint
       |
       v
Custom Ticket Classification Model
       |
       v
Predicted Ticket Category
       |
       v
Gemini Foundation Model Assistant
       |
       +--> PII Redaction Before Gemini API Invocation
       |
       v
Draft Support Response
       |
       v
Output Validation and Safety Checks
       |
       +--> Valid: Display Draft Response
       |
       +--> Invalid / API Failure: Safe Fallback
```

The Streamlit application calls the Azure ML classifier first. If classification fails, the application does not invent a category or continue to Gemini. Instead, it indicates that manual IT support review is required.

If classification succeeds, the predicted category and ticket description are passed to the Gemini assistant.

The generated response is validated before being displayed as a draft for IT staff review.

## 3. Supported Ticket Categories

The classification model predicts one of six categories:

| Category | Description |
| --- | --- |
| O365 | Microsoft 365 and related application issues |
| Computer-Services | Computer and workstation-related issues |
| Software | Software-related support issues |
| Fileservice | File access and file service issues |
| Active Directory | Directory and account-related issues |
| Support general | General IT support issues |

These are the labels used in the trained classification model.

## 4. System Architecture

The solution consists of four main parts:

### 4.1 Azure ML Model Development

The Azure ML pipeline is designed with four stages:

1. Training
2. Evaluation
3. Approval gate
4. Model registration

### 4.2 Model Release and Deployment

GitHub Actions provides a separate, manually triggered CI/CD process for checking model approval and controlling deployment.

### 4.3 Authenticated Inference

The approved classifier is deployed to an Azure ML managed online endpoint using key-based authentication.

### 4.4 Foundation Model Integration

A local Streamlit application connects the Azure ML classification result to Gemini, with input protection, output validation, and safe fallback handling.

The solution also includes a documented rollback procedure and local rollback eligibility tests.

### Architecture Diagram

docs/architecture/it_support_final_architecture.png

> The architecture diagram should reflect the final integrated Streamlit implementation. The endpoint may be deleted after evidence collection to minimize Azure costs.

## 5. Custom Machine Learning Model

### 5.1 Model Architecture

The classification model uses a scikit-learn pipeline containing:

- Word-level TF-IDF vectorization with unigram and bigram features.
- Character-level TF-IDF vectorization using character n-grams of length 3–5.
- FeatureUnion to combine word and character features.
- Logistic Regression with balanced class weights.

Key training settings include:

- `max_iter=1500`
- `class_weight="balanced"`
- `random_state=42`

The trained model is serialized using Joblib as:

`model.joblib`

### 5.2 Training and Evaluation Data

The training and evaluation scripts expect CSV files containing:

| Column | Purpose |
| --- | --- |
| text | IT support ticket description |
| category_truth | Ground-truth ticket category |

An additional `id` column may be present.

The scripts reject datasets missing required columns or containing missing values in the required fields.

The project uses a publicly sourced IT support ticket classification dataset, with cleaned training and test data prepared for the six-category task.

Synthetic ticket descriptions are used for demonstration and safety testing.

**Dataset provenance:** The original dataset URL, license, and any redistribution restrictions should be documented alongside the dataset files before final submission. No real credentials or personal information should be used in demonstration inputs.

### 5.3 Evaluation Metrics

The evaluation script calculates:

- Accuracy
- Macro F1-score
- Per-category precision
- Per-category recall
- Per-category F1-score

Results are written to:

`metrics.json`

The classification report is used to calculate the minimum recall across the six categories.

## 6. Evaluation-Based Approval Gate

The model approval criteria are:

| Criterion | Required value |
| --- | --- |
| Macro F1-score | >= 0.65 |
| Minimum category recall | >= 0.45 |

Both conditions must be satisfied.

The approval gate reads the evaluation metrics and checks the thresholds.

If the model fails either criterion, the gate exits with a failure status and blocks the approved registration path.

If the model passes, the gate produces:

`approval.json`

This artifact records the approval decision, evaluation metrics, and thresholds.

The registration script independently verifies:

- The approval artifact exists.
- The approval decision is valid.
- The evaluation metrics agree with the approval artifact.
- Both evaluation thresholds are satisfied.
- The model artifact exists.

Authentication and model registration occur only after these checks pass.

### Verified Registered Model

| Property | Value |
| --- | --- |
| Model name | `it-support-ticket-classifier` |
| Registered version | `1` |
| Stage | `Development` |
| Approval tag | `passed` |
| Macro F1 | `0.7494` |
| Minimum category recall | `0.4792` |

The model satisfies the configured approval criteria.

### Registration Implementation Note

The original four-stage Azure ML pipeline was configured to train, evaluate, apply the approval gate, and register the model.

During implementation, the registration stage encountered Azure identity and authentication issues.

Registration was subsequently completed through a separate guarded registration process using the approved model and evaluation artifacts.

The repository preserves the four-stage pipeline configuration, registration component, retry configuration, and supporting evidence.

This distinction is important: the original four-stage pipeline should not be presented as having completed registration successfully within the same run.

## 7. Azure Machine Learning Configuration

The development environment uses:

| Resource | Configuration |
| --- | --- |
| Resource group | `rg-it-support-ai-dev` |
| Azure ML workspace | `mlw-it-support-ai-dev` |
| Region | `centralindia` |
| Training compute | `cpu-it-support-dev` |
| Default datastore | `workspaceblobstore` |
| Registered model | `it-support-ticket-classifier:1` |
| Online endpoint | `it-support-classifier-dev` |
| Deployment name | `blue` |
| Deployment VM | `Standard_DS2_v2` |
| Instance count | `1` |
| Authentication | Key-based |

The endpoint configuration uses a system-assigned managed identity.

The online deployment uses:

- `deployment/score.py`
- `deployment/conda.yml`
- `deployment/blue_deployment.yml`

The endpoint is a temporary demonstration resource and may be removed after evidence collection to avoid ongoing Azure student-subscription charges.

## 8. GitHub Actions CI/CD

Two workflows are maintained in:

`.github/workflows/`

### 8.1 Model Deployment Verification

File:

`deploy_model.yml`

This manually triggered workflow:

1. Validates the requested model version.
2. Authenticates to Azure using OIDC.
3. Verifies the registered Azure ML model.
4. Checks approval metadata and evaluation thresholds.

This workflow performs validation and approval verification. It does not itself create the online deployment.

### 8.2 Endpoint Deployment Provisioning

File:

`provision_endpoint.yml`

This workflow supports two operations:

| Operation | Behavior |
| --- | --- |
| CHECK_ONLY | Checks model approval and deployment prerequisites without creating resources |
| DEPLOY | Creates the blue deployment when the configured prerequisites are satisfied |

The reviewed workflow supports model version 1.

It requires the endpoint to already exist and checks that a blue deployment does not already exist.

The workflow uses GitHub Actions OIDC authentication rather than storing an Azure account password.

Deployment is manually triggered rather than automatically performed after each model registration.

## 9. Authenticated Azure ML Inference

The deployed model exposes a managed online scoring endpoint.

### Request Format

The scoring script expects a JSON object containing a `texts` list.

Example:

```json
{
  "texts": [
    "Microsoft Outlook is not opening on my laptop."
  ]
}
```

The scoring script accepts:

- 1 to 32 ticket descriptions per request.
- Nonempty strings only.
- A maximum of 5,000 characters per ticket.

### Example Verified Response

```json
{
  "predictions": ["O365"],
  "model_version": "1"
}
```

This response was observed during a successful live Azure ML endpoint invocation.

The `model_version` field is currently hardcoded in the scoring script, so the actual deployed model reference should also be verified through Azure ML deployment metadata.

### Endpoint Authentication

The deployed endpoint uses key-based authentication.

The Streamlit application reads:

- `AZURE_ML_SCORING_URI`
- `AZURE_ML_ENDPOINT_KEY`

from environment variables.

The endpoint key must never be committed to GitHub or displayed in screenshots.

## 10. Foundation Model Integration

The foundation model assistant is implemented in:

`src/fm_assistant.py`

The configured Gemini model is:

`gemini-3.8-flash`

The application uses the Google Gen AI Python SDK.

The assistant receives:

1. The ticket description.
2. The category predicted by Azure ML.

It then prepares a prompt requesting a short, professional IT support response containing basic, reversible troubleshooting guidance.

### 10.1 Input Protection

The implementation includes:

- Supported-category validation.
- Empty-ticket rejection.
- Ticket-length validation.
- Redaction of common email addresses.
- Redaction of common phone-number patterns.
- Redaction of password-like and verification-code values.

These controls are applied before the ticket is sent to Gemini.

### 10.2 Output Validation

Generated responses are checked for:

- String output.
- Permitted response length.
- Known unsafe instructions.
- Basic signs of incomplete output.

The application rejects responses that fail its validation checks.

These are application-level safeguards and do not guarantee that every sensitive value, unsafe instruction, or incomplete response will be detected.

### 10.3 Safe Dependency Failure Handling

A predefined fallback response is returned when:

- The Gemini API key is unavailable.
- The Gemini API invocation fails.
- The generated response is invalid.
- The request does not satisfy the assistant's input requirements.

The application does not automatically approve generated troubleshooting instructions.

Responses are presented as drafts for IT support review.

## 11. Streamlit Application

The integrated user interface is implemented in:

- `app/app.py`
- `app/azure_classifier.py`

The application supports:

1. Ticket submission.
2. Input validation.
3. Authenticated Azure ML classification.
4. Display of the predicted category.
5. Gemini support response generation.
6. Output validation and safe fallback.
7. Manual-review messaging when classification fails.
8. A structured results interface for support staff.

The enhanced interface also includes processing-status messages and response export functionality.

### Example Demonstration Tickets

**O365 example**

```text
Microsoft Outlook is not opening on my laptop.
```

**Active Directory example**

```text
My Active Directory account is locked after several failed sign-in attempts.
```

**Fileservice example**

```text
I cannot access the shared department folder on the file server.
```

These are synthetic examples. Actual predicted categories depend on the deployed model.

## 12. Repository Structure

```text
it-support-ai-deployment/
|
|-- .github/
|   `-- workflows/
|       |-- deploy_model.yml
|       `-- provision_endpoint.yml
|
|-- app/
|   |-- app.py
|   `-- azure_classifier.py
|
|-- data/
|
|-- deployment/
|   |-- endpoint.yml
|   |-- blue_deployment.yml
|   |-- conda.yml
|   `-- score.py
|
|-- docs/
|   |-- architecture/
|   |   `-- it_support_final_architecture.png
|   |-- Proposal.md
|   `-- Technical_Decision_Note.md
|
|-- evidence/
|
|-- notebooks/
|
|-- pipelines/
|   |-- ml_pipeline.yml
|   |-- train_component.yml
|   |-- evaluate_component.yml
|   |-- approval_gate_component.yml
|   |-- register_component.yml
|   `-- register_retry_job.yml
|
|-- src/
|   |-- train.py
|   |-- evaluate.py
|   |-- approval_gate.py
|   |-- register_approved_model.py
|   `-- fm_assistant.py
|
|-- tests/
|   |-- test_fm_assistant.py
|   `-- test_rollback_verification.py
|
|-- .gitignore
`-- README.md
```

Additional test files, evidence files, and notebooks may be present in the repository.

## 13. Reproducing the Project

### 13.1 Prerequisites

For local application execution:

- Python 3.10 or compatible Python environment
- pip
- Streamlit
- requests
- google-genai
- Access to a configured Gemini API key

For Azure ML reproduction:

- Azure subscription with sufficient permissions and quota
- Azure ML workspace
- Azure CLI
- Azure ML CLI extension
- Registered model or the ability to train and register one
- Permissions to create managed online endpoints and deployments

Azure resources may incur charges.

### 13.2 Clone the Repository

Clone this repository using GitHub Desktop or Git:

```bash
git clone <YOUR_REPOSITORY_CLONE_URL>
cd it-support-ai-deployment
```

Replace the placeholder with the actual GitHub clone URL.

### 13.3 Create a Python Environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate on Linux or macOS:

```bash
source .venv/bin/activate
```

### 13.4 Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install streamlit requests google-genai pandas scikit-learn joblib
```

Azure training and inference environments are separately defined in the component YAML and deployment Conda files.

### 13.5 Configure Environment Variables

The local application requires:

```text
AZURE_ML_SCORING_URI
AZURE_ML_ENDPOINT_KEY
GEMINI_API_KEY
```

On Windows PowerShell, configure the scoring URI:

```powershell
$env:AZURE_ML_SCORING_URI = "<YOUR_AZURE_SCORING_URI>"
```

Enter the Azure endpoint key securely:

```powershell
$secureKey = Read-Host "Azure ML endpoint key" -AsSecureString
$credential = New-Object System.Management.Automation.PSCredential("unused", $secureKey)
$env:AZURE_ML_ENDPOINT_KEY = $credential.GetNetworkCredential().Password
Remove-Variable secureKey, credential
```

Repeat the secure-input method for the Gemini key, changing the environment variable name to `GEMINI_API_KEY`.

Never commit credentials, hardcode keys, or include secret values in screenshots.

Environment variables set this way are available to processes launched from the same PowerShell session.

### 13.6 Run the Streamlit Application

From the repository root:

```bash
python -m streamlit run app/app.py
```

Open the local URL displayed by Streamlit, normally:

`http://localhost:8501`

Submit a synthetic IT support ticket and select **Analyze Ticket**.

When the Azure endpoint and Gemini API are available, the application displays the predicted category and validated draft support response.

If the Azure endpoint is unavailable, the application displays a manual-review message instead of generating an unsupported category.

## 14. Running the Tests

### Foundation Model Tests

```bash
python -m unittest discover -s tests -p "test_fm_assistant.py" -v
```

The original FM assistant test suite contains eight tests covering:

- Email redaction.
- Phone-number redaction.
- Password redaction.
- Valid response acceptance.
- Unsafe response rejection.
- Invalid category fallback.
- Missing API key fallback.
- Simulated API failure fallback.

### Rollback Eligibility Tests

```bash
python -m unittest discover -s tests -p "test_rollback_verification.py" -v
```

Six tests verify:

- Approved model metadata acceptance.
- Unapproved model rejection.
- Incorrect version rejection.
- Insufficient macro F1 rejection.
- Insufficient recall rejection.
- Missing approval metadata rejection.

These are local eligibility tests and do not perform a live rollback.

### Full Test Discovery

```bash
python -m unittest discover -s tests -v
```

Test results should be checked against the final committed code before submission.

## 15. Reproducing the Azure ML Workflow

The Azure ML implementation is defined using version-controlled component and pipeline YAML files.

### 15.1 Authenticate to Azure

```bash
az login
```

Install or verify the Azure ML extension:

```bash
az extension add --name ml --yes
```

Select the appropriate Azure subscription if required.

### 15.2 Prepare Azure ML Assets

The pipeline references registered Azure ML assets:

- `it_support_train_data:1`
- `it_support_test_data:1`
- `it_support_train:2`
- `it_support_evaluate:1`
- `it_support_approval_gate:3`
- `it_support_register:2`

These assets must exist in the target workspace before submitting the pipeline.

The repository contains the component definitions and training/evaluation scripts.

When reproducing in a new workspace, upload the prepared CSV files, register the required data assets, and register the components using their corresponding YAML files.

### 15.3 Validate the Pipeline

```bash
az ml job validate \
  --file pipelines/ml_pipeline.yml \
  --resource-group rg-it-support-ai-dev \
  --workspace-name mlw-it-support-ai-dev
```

### 15.4 Submit the Pipeline

After confirming the required data assets, components, compute, permissions, and storage access:

```bash
az ml job create \
  --file pipelines/ml_pipeline.yml \
  --resource-group rg-it-support-ai-dev \
  --workspace-name mlw-it-support-ai-dev
```

The registration stage requires appropriate Azure identity and registry permissions.

The original implementation encountered authentication issues at registration. The separate guarded registration approach and supporting evidence are retained in the repository.

A new workspace may require adjustments to resource names, subscription identifiers, compute configuration, and identity permissions.

## 16. Reproducing the Azure Online Deployment

The deployment files are located in:

`deployment/`

### 16.1 Create the Endpoint

```bash
az ml online-endpoint create \
  --file deployment/endpoint.yml \
  --resource-group rg-it-support-ai-dev \
  --workspace-name mlw-it-support-ai-dev
```

### 16.2 Create the Blue Deployment

The approved model version must already exist in the workspace registry.

```bash
az ml online-deployment create \
  --file deployment/blue_deployment.yml \
  --resource-group rg-it-support-ai-dev \
  --workspace-name mlw-it-support-ai-dev \
  --all-traffic
```

This creates a managed online deployment using billable compute.

### 16.3 Test Authenticated Inference

Create a synthetic JSON request file:

```json
{
  "texts": [
    "Microsoft Outlook is not opening on my laptop."
  ]
}
```

Save it as `ticket_test.json`.

Invoke the endpoint:

```bash
az ml online-endpoint invoke \
  --name it-support-classifier-dev \
  --resource-group rg-it-support-ai-dev \
  --workspace-name mlw-it-support-ai-dev \
  --request-file ticket_test.json
```

The verified model previously returned category `O365` for this example.

### 16.4 Configure the Local Application

Retrieve the scoring URI and endpoint authentication key through the Azure ML endpoint's Consume page.

Set the corresponding environment variables locally, then start Streamlit from that same terminal session.

### 16.5 Clean Up Azure Resources

After capturing the required evidence, delete the managed online endpoint:

```bash
az ml online-endpoint delete \
  --name it-support-classifier-dev \
  --resource-group rg-it-support-ai-dev \
  --workspace-name mlw-it-support-ai-dev \
  --yes
```

Verify cleanup:

```bash
az ml online-endpoint list \
  --resource-group rg-it-support-ai-dev \
  --workspace-name mlw-it-support-ai-dev \
  -o table
```

Deleting the endpoint removes live inference availability. The registered model and source repository remain available.

## 17. Rollback Strategy

The intended rollback procedure is:

1. Identify a previously approved model version.
2. Verify the registered model identity and approval metadata.
3. Recheck macro F1 and minimum category recall thresholds.
4. Update the deployment configuration to reference the selected version.
5. Restore that version through a controlled Azure ML deployment procedure.
6. Verify deployment state, model identity, and authenticated inference.
7. Preserve the recovery evidence.

Only model version 1 was confirmed in the registry during the project review.

A live rollback was not performed.

Six local rollback eligibility tests passed, demonstrating acceptance of approved metadata and rejection of invalid rollback candidates.

See evidence/rollback_verification.md.

## 18. Assessment Evidence

The repository includes screenshots and supporting documents for the assessment requirements.

### Model Development and Release

| Requirement | Evidence |
| --- | --- |
| Azure ML pipeline | evidence/azure_four_stage_pipeline_validation.png |
| Training and evaluation | [Training and evaluation completion](evidence/azure_train_evaluate_completedence/azure_gate_rejection_pipeline.png |
| Registered model | evidence/azure_model_registered_v1.png |
| Approval verification | [GitHub Actions approval gate](evidence/github_actions_approval_gate_passevidence/github_actions_blue_deployment_success.png |
| Azure authentication | evidence/github_actions_oidc_success.png |
| Authenticated inference | evidence/azure_authenticated_inference_success.png |
| Rollback | [Rollback verification](eation.md |

### Foundation Model Integration

| Requirement | Evidence |
| --- | --- |
| Gemini API invocation | evidence/gemini_api_inference_success.png |
| Foundation model test | evidence/fm_assistant_live_test.md |
| Gemini response demonstration | evidence/fm_assistant_live_test%20proof.png |

### Documentation

- docs/Proposal.md
- docs/Technical_Decision_Note.md
- docs/architecture/it_support_final_architecture.png

### Integrated Application Evidence

The final Streamlit demonstration shows:

- Ticket submission.
- Authenticated Azure ML classification.
- Predicted ticket category.
- Gemini response generation.
- Application-level response validation and fallback handling.

The recorded demonstration is submitted separately or linked through the submission platform.

## 19. Demonstration

A recorded demonstration of no more than five minutes was prepared for the assessment.

The demonstration covers:

1. Azure ML model development, evaluation, and approval.
2. Registered model version and approval metadata.
3. Separate GitHub Actions deployment workflow.
4. Authenticated inference against the deployed classifier.
5. Integrated Streamlit ticket classification and Gemini response generation.
6. Foundation model safety and failure-handling tests.
7. Rollback eligibility verification.

The demonstration uses synthetic ticket descriptions and avoids displaying authentication credentials.

## 20. Security and Limitations

This project is an educational prototype and is not intended for production use without further security, reliability, and operational validation.

Known limitations include:

- PII redaction uses pattern-based checks and may not identify every sensitive value.
- Unsafe-output checks cover known patterns rather than all possible unsafe responses.
- Model predictions may be incorrect.
- No automated confidence-based routing is implemented.
- Generated responses require human review.
- Only model version 1 was confirmed in the registry.
- Rollback verification is local rather than a live model restoration.
- The endpoint uses key-based authentication suitable for development and demonstration.
- The deployed endpoint may be deleted after evidence capture to control Azure costs.
- The prototype does not implement persistent ticket storage, user authentication, or a production helpdesk queue.

## 21. Reused Components and Original Contributions

The implementation uses established libraries and managed services, including:

- scikit-learn for text classification.
- Joblib for model serialization.
- Azure Machine Learning for model lifecycle management.
- GitHub Actions for CI/CD.
- Google Gen AI SDK for Gemini integration.
- Streamlit for the user interface.

The project-specific implementation includes the IT ticket classification workflow, model evaluation and approval criteria, guarded registration logic, deployment configurations, Gemini safety handling, Streamlit integration, testing, and supporting evidence.

The original dataset and any directly reused workshop code or external examples should be credited explicitly where applicable.

## 22. Conclusion

This project demonstrates a controlled AI deployment workflow combining a custom Azure ML ticket classifier and a Gemini-based support response assistant.

The implementation includes evaluation-based model approval, registered model versioning, separate CI/CD deployment controls, authenticated inference, input privacy protection, output validation, safe dependency failure handling, and rollback eligibility verification.

The integrated Streamlit prototype demonstrates how these capabilities can be consumed together in an IT support workflow while retaining human review and safety controls.