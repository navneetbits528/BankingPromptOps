import pytest
from pydantic import ValidationError
from schemas.models import ComplianceValidationOutput, RuleFinding, KYCApplicationInput
from registry.registry import PromptRegistry

def test_registry_has_four_prompts():
    reg=PromptRegistry()
    assert {x[0] for x in reg.list()} == {"kyc_extractor","risk_classifier","compliance_validator","review_summarizer"}

def test_p1_like_business_rule_escalation_requires_human():
    with pytest.raises(ValidationError):
        ComplianceValidationOutput(case_id="KYC-1",status="escalate",findings=[],human_review_required=False,summary="Needs escalation to analyst.")

def test_pass_cannot_have_critical_finding():
    finding=RuleFinding(rule_id="KYC-009",severity="critical",evidence="Confirmed match in supplied test data",remediation="Refer to compliance.")
    with pytest.raises(ValidationError):
        ComplianceValidationOutput(case_id="KYC-2",status="pass",findings=[finding],human_review_required=True,summary="This is a test result.")

def test_input_rejects_invalid_currency():
    with pytest.raises(ValidationError):
        KYCApplicationInput(case_id="KYC-3",income_currency="RUPEES")

def test_risk_prompt_has_two_versions():
    reg=PromptRegistry()
    assert reg.get("risk_classifier","1.0.0")
    assert reg.get("risk_classifier","1.1.0")


def test_nested_kyc_output_models_reject_invalid_income_currency():
    from pydantic import ValidationError
    from schemas.models import KYCExtractionOutput

    with pytest.raises(ValidationError):
        KYCExtractionOutput(
            case_id="KYC-TEST",
            case_scope="individual_retail",
            residential_address={"address_lines": ["1 Test Road"], "country": "India"},
            income={"amount": 1000, "currency": "RUPEES", "period": "monthly"},
            sanctions_status="no_match",
            adverse_media_status="none",
            enhanced_due_diligence_status="not_required",
        )


def test_risk_input_does_not_treat_income_as_source_of_funds_amount():
    from eval.evaluate import risk_input

    # Keep this unit test independent of the golden-set fixture collection.
    case = KYCApplicationInput(
        case_id="KYC-TEST-INCOME",
        income_amount=75000,
        income_currency="INR",
        income_period="monthly",
    ).model_dump(mode="json")

    derived = risk_input(case)
    assert derived["source_of_funds_amount"] is None
    assert derived["source_of_funds_explained"] is False
