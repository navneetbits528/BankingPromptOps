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
