# Technical Decision Note

**Project:** AI-Assisted IT Support Ticket Management

## 1. Architecture and Implementation Decisions

The prototype uses Azure Machine Learning to train, evaluate, register, and deploy a custom text-classification model for six IT support ticket categories. A separate Gemini foundation model integration generates draft troubleshooting responses.

The architecture separates model development, evaluation, approval, deployment, and inference to support controlled releases. The implementation uses Python, Azure ML components, GitHub Actions, and authenticated inference.

## 2. Model Evaluation, Registration, and Release

The classification model is evaluated using accuracy, macro F1-score, and minimum category recall. Macro F1 measures performance across categories, while minimum category recall identifies poorly performing ticket categories.

The model approval criteria are:

- **Macro F1-score:** ≥ 0.65
- **Minimum category recall:** ≥ 0.45

Both thresholds must be satisfied for approval.

The automated approval gate rejects models that fail either criterion. The registration script independently rechecks these thresholds and verifies consistency between evaluation metrics and approval evidence, reducing the risk of unauthorized model registration.

Approved models are versioned in Azure Machine Learning. A separate GitHub Actions CI/CD workflow manages deployment and verification rather than automatically deploying every trained model.

## 3. Foundation Model Safety Controls

The Gemini foundation model integration generates draft IT support responses using a restricted support-assistant prompt. Generated responses undergo application-level validation before being returned.

Implemented safety controls include:

- **PII protection:** Redacting common email addresses, phone numbers, and password-like values before API invocation.
- **Input validation:** Rejecting unsupported ticket categories, empty inputs, and oversized tickets.
- **Output validation:** Enforcing response-length limits and checking known unsafe output patterns.
- **Security guardrails:** Rejecting responses requesting passwords or verification codes or recommending the disabling of security controls.
- **Safe fallback:** Returning a predefined support message when the API key is missing, the API fails, or output validation fails.

These controls reduce identifiable risks but do not guarantee detection of every sensitive value or unsafe response.

## 4. Failure Handling and Rollback

Models that fail the defined evaluation criteria are rejected by the approval gate and prevented from proceeding through the approved registration workflow.

Deployment and inference failures are investigated using pipeline execution logs, CI/CD results, and deployment verification evidence.

If a newly deployed model performs incorrectly, the proposed rollback procedure is to:

1. Identify the previously approved model version in the Azure ML registry.
2. Update the deployment configuration to reference that approved version.
3. Redeploy the previous version through the controlled CI/CD workflow.
4. Verify the deployed model version and successful authenticated inference.
5. Record the rollback verification results as supporting evidence.

A live rollback is not required by the assessment. This procedure describes the intended recovery strategy rather than a rollback already performed.

## 5. Verification and Evidence

The repository contains supporting evidence for:

- Azure ML training and evaluation pipeline execution.
- Model approval-gate pass and failure scenarios.
- Model registration and versioning.
- GitHub Actions CI/CD deployment and verification.
- Authenticated inference against the deployed ML model.
- Gemini foundation model integration and safety testing.

The foundation model assistant passed **8 unit tests**, covering PII redaction, input validation, unsafe output rejection, and safe dependency failure handling.

A live Gemini API test also successfully generated a structured support response for a synthetic Microsoft Outlook ticket.

Together, these implementation and verification activities demonstrate a controlled approach to deploying and consuming machine learning and foundation model capabilities.