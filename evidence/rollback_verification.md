# Rollback Strategy and Verification Evidence

## Objective

Verify that a model selected for rollback satisfies the
same approval requirements as a normal model release.

## Azure ML Registry State

- Model: it-support-ticket-classifier
- Available registered version: 1
- Stage: Development
- Approval status: passed
- Macro F1: 0.7494
- Minimum category recall: 0.4792

The Azure ML endpoint was deleted after deployment and
authenticated inference evidence was collected to
minimize Azure student subscription costs.

## Local Verification

Test file: tests/test_rollback_verification.py

Command:

    python -m unittest discover -s tests -p "test_rollback_verification.py" -v

Results:

- Tests executed: 6
- Passed: 6
- Failed: 0

Verified scenarios:

1. Approved model metadata accepted.
2. Unapproved model rejected.
3. Incorrect model version rejected.
4. Macro F1 below 0.65 rejected.
5. Minimum recall below 0.45 rejected.
6. Missing approval metadata rejected.

## Proposed Rollback Procedure

If a newly deployed model performs incorrectly:

1. Identify a previously approved model version in
   the Azure ML registry.
2. Verify its approval tags and evaluation metrics.
3. Update the deployment configuration to reference
   that model version.
4. Restore the approved version using a controlled
   Azure ML deployment update or release procedure.
5. Verify the deployment's model reference and
   provisioning status.
6. Perform authenticated inference using a known
   synthetic test ticket.
7. Record the restored version and verification results.

## Limitations

Only model version 1 is currently registered.
No earlier approved version is available for restoration.

The six passing tests validate local model eligibility
logic using registry metadata. They do not perform
a live deployment, traffic switch, or rollback.

## Conclusion

The rollback eligibility checks passed, and the intended
recovery and verification procedure is documented.
A live rollback was not performed, consistent with the
assessment's allowance for non-live rollback verification.