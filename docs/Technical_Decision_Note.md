# Technical Decision Note

**Project:** AI-Assisted IT Support Ticket Management  
**Assessment:** Applied AI Deployment  
**Author:** Siyumi Pathirana

## 1. Architecture and Implementation Decisions

The prototype integrates a custom Azure Machine Learning (Azure ML) ticket classifier with a Google Gemini foundation model through a local Streamlit application. Azure ML manages model training, evaluation, registration, and authenticated inference, while Gemini generates draft troubleshooting responses using the predicted ticket category and ticket description.

The classifier combines word- and character-level TF-IDF features with balanced Logistic Regression to classify tickets into six IT support categories. This lightweight approach was selected for its suitability for text classification and manageable cloud resource requirements.

The implementation separates model development, approval, registration, and deployment. GitHub Actions provides manually triggered CI/CD verification and controlled deployment using Azure OpenID Connect (OIDC) authentication. The deployed Azure ML endpoint uses key-based authentication for development inference.

## 2. Model Registration and Release Criteria

The Azure ML pipeline defines four stages: training, evaluation, approval gating, and registration. Model suitability is assessed using accuracy, macro F1-score, and minimum category recall.

The approval requirements are:

- **Macro F1-score ≥ 0.65**
- **Minimum category recall ≥ 0.45**

Both thresholds must be satisfied. A failing model is rejected before approved registration. The registration script independently checks the evaluation metrics, approval artifact, thresholds, and model file before registering a model.

The original pipeline encountered authentication issues during registration. Registration was subsequently completed through a separate guarded process. The approved model, `it-support-ticket-classifier:1`, was registered in the Development stage with macro F1 of **0.7494** and minimum category recall of **0.4792**.

The separate GitHub Actions deployment workflow verifies model identity and approval metadata before permitting the controlled blue deployment.

## 3. Foundation Model Safety Controls

The Streamlit application sends the ticket to the authenticated Azure ML classifier and passes the predicted category to Gemini only after successful classification.

Before Gemini invocation, the assistant validates supported categories and input length, and redacts common email addresses, phone numbers, and password-like values. The prompt treats ticket content as untrusted data and restricts generated advice to basic, reversible troubleshooting steps.

Generated responses undergo length validation, incomplete-response checks, and known unsafe-pattern checks. Responses requesting passwords or verification codes, or recommending disabling security controls, are rejected.

These safeguards reduce identifiable risks but do not guarantee detection of all sensitive information or unsafe outputs.

## 4. Failure Handling and Rollback

If Azure ML classification fails, the application does not invent a category or invoke Gemini; the ticket is flagged for manual IT support review. If the Gemini API key is missing, the API fails, or the generated response is invalid, the application returns a predefined safe fallback.

For model rollback, the intended procedure is to:

1. Identify a previously approved model version in the Azure ML registry.
2. Verify its identity, approval tags, and evaluation thresholds.
3. Update the deployment configuration to reference that version.
4. Restore it through a controlled Azure ML deployment procedure.
5. Verify deployment state, model identity, and authenticated inference.

Six local rollback eligibility tests passed, covering approved-model acceptance and rejection of invalid candidates. Only model version 1 was confirmed in the registry, so no live rollback was performed.

## 5. Verification and Reproducibility

The repository includes version-controlled Azure ML pipeline components, GitHub Actions workflows, deployment configuration, source code, safety tests, rollback tests, and supporting evidence. Live authenticated classification and Gemini response generation were demonstrated through the integrated Streamlit prototype.

Azure online endpoint resources can be removed after evidence collection to minimize student subscription costs, while retaining the registered model, configuration, source code, and demonstration evidence.