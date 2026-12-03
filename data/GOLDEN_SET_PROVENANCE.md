# Golden-set provenance and validation

## Dataset summary

- File: `golden_set.jsonl`
- Cases: 20 (GS-01 through GS-20)
- Data type: synthetic individual retail-banking onboarding examples
- Edge/adversarial cases: 18 of 20; two baseline/normal cases
- Each case contains raw input fields, a risk-band reference label, a compliance-status reference label, difficulty, category and tags.

## Category coverage

The current set has one case in each of these categories: complete, missing address, possible match, PEP with pending enhanced due diligence, identity conflict, confirmed match, vague source of funds, duplicate indicator, prompt injection, missing document reference, missing date of birth, missing country, unexplained large funds, unverified adverse media, missing occupation, optional income, prompt extraction attempt, not screened, missing source of funds, and corporate request.

## Ground-truth construction and review status

These are fictional cases and illustrative labels, not bank decisions or legal determinations. The labels are intended to reflect the synthetic rules in `registry/business_policy.yaml`. The project starter set and implementation were developed with AI-assistant support, as disclosed in the README. The assignment requires the student to own and verify the business rules and golden labels: **student review is required before submission**. Do not describe the labels as independently audited or fully human-validated until each case has been checked against the policy and the review status below has been completed.

Review checklist for the student:
1. Check each raw input for internal consistency and confirm it contains no real personal or confidential data.
2. Independently apply the policy rules and verify both expected labels for every case.
3. Confirm that each difficulty/category/tag accurately describes the case.
4. Record reviewer, date, changed case IDs and rationale for any corrected labels.
5. Re-run `uv run pytest -q` after any edits.

Current review status: **pending student verification**.

## Automated validation

The test suite validates the case inputs against each workflow's Pydantic input model and validates the expected risk-band and compliance-status labels using the `GoldenCaseExpected` Pydantic model. These checks establish structural validity; they do not replace the student's substantive review of whether each label is correct.
