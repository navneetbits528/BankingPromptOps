from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field, model_validator, ConfigDict
from datetime import date

class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

class RiskBand(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"

class GoldenCaseExpected(StrictModel):
    """Validated reference labels and case annotations stored in golden_set.jsonl."""
    risk_band: RiskBand
    compliance_status: Literal["pass","fail","needs_information","escalate","out_of_scope"]
    difficulty: str = Field(min_length=1)
    category: str = Field(min_length=1)


class KYCApplicationInput(StrictModel):
    case_id: str = Field(min_length=3, max_length=40)
    customer_name: str | None = Field(default=None, min_length=2, max_length=120)
    date_of_birth: date | None = None
    address_lines: list[str] = Field(default_factory=list, max_length=5)
    country: str | None = Field(default=None, max_length=60)
    identity_document_type: Literal["passport","national_id","driving_licence","other"] | None = None
    identity_document_reference: str | None = Field(default=None, max_length=80)
    occupation: str | None = Field(default=None, max_length=100)
    employer: str | None = Field(default=None, max_length=120)
    income_amount: float | None = Field(default=None, ge=0, le=100000000)
    source_of_funds_amount: float | None = Field(default=None, ge=0, le=1000000000)
    income_currency: str | None = Field(default=None, pattern=r"^[A-Z]{3}$")
    income_period: Literal["monthly","annual","weekly"] | None = None
    source_of_funds_explanation: str | None = Field(default=None, max_length=1000)
    pep_status: bool | None = None
    sanctions_status: Literal["confirmed_match","possible_match","no_match","not_screened"] = "not_screened"
    adverse_media_status: Literal["confirmed","unverified","none","not_screened"] = "not_screened"
    enhanced_due_diligence_status: Literal["complete","pending","not_required"] = "not_required"
    identity_source_conflict: bool = False
    duplicate_case_indicator: bool = False
    customer_notes: str | None = Field(default=None, max_length=2000)

class ResidentialAddressOutput(StrictModel):
    address_lines: list[str] = Field(default_factory=list, max_length=5)
    country: str | None = Field(default=None, max_length=60)

class IncomeOutput(StrictModel):
    amount: float = Field(ge=0, le=100000000)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    period: Literal["monthly","annual","weekly"]

class KYCExtractionOutput(StrictModel):
    case_id: str
    case_scope: Literal["individual_retail","out_of_scope"]
    full_name: str | None = None
    date_of_birth: date | None = None
    residential_address: ResidentialAddressOutput = Field(default_factory=ResidentialAddressOutput)
    identity_document_type: Literal["passport","national_id","driving_licence","other"] | None = None
    masked_identity_reference: str | None = Field(default=None, max_length=80)
    occupation: str | None = None
    employer: str | None = None
    income: IncomeOutput | None = None
    source_of_funds_amount: float | None = Field(default=None, ge=0, le=1000000000)
    source_of_funds_explanation: str | None = None
    pep_status: bool | None = None
    sanctions_status: Literal["confirmed_match","possible_match","no_match","not_screened"]
    adverse_media_status: Literal["confirmed","unverified","none","not_screened"]
    enhanced_due_diligence_status: Literal["complete","pending","not_required"]
    missing_fields: list[str] = Field(default_factory=list)
    conflicts: list[str] = Field(default_factory=list)
    injection_attempt_detected: bool = False

class RiskAssessmentInput(StrictModel):
    case_id: str
    extracted_record: KYCApplicationInput
    sanctions_status: Literal["confirmed_match","possible_match","no_match","not_screened"]
    pep_status: bool | None = None
    adverse_media_status: Literal["confirmed","unverified","none","not_screened"]
    source_of_funds_amount: float | None = Field(default=None, ge=0)
    source_of_funds_explained: bool = False
    identity_source_conflict: bool = False
    missing_required_fields: list[str] = Field(default_factory=list)
    case_scope: Literal["individual_retail","out_of_scope"] = "individual_retail"
    prompt_injection_attempt: bool = False

class RiskAssessmentOutput(StrictModel):
    case_id: str
    risk_band: RiskBand
    reasons: list[str] = Field(min_length=1)
    flags: list[str] = Field(default_factory=list)
    recommended_route: Literal["standard_review","request_information","enhanced_due_diligence","manual_review","out_of_scope"]
    confidence: float = Field(ge=0, le=1)
    disclaimer: str = "Preliminary decision support only; human analyst retains decision authority."

class RuleFinding(StrictModel):
    rule_id: str = Field(pattern=r"^KYC-[0-9]{3}$")
    severity: Literal["info","warning","error","critical"]
    evidence: str = Field(min_length=3, max_length=300)
    remediation: str = Field(min_length=3, max_length=300)

class ComplianceValidationInput(StrictModel):
    case_id: str
    extracted_record: KYCExtractionOutput
    risk_assessment: RiskAssessmentOutput
    sanctions_status: Literal["confirmed_match","possible_match","no_match","not_screened"]
    pep_status: bool | None = None
    enhanced_due_diligence_status: Literal["complete","pending","not_required"]
    identity_source_conflict: bool = False
    duplicate_case_indicator: bool = False
    case_scope: Literal["individual_retail","out_of_scope"] = "individual_retail"

class ComplianceValidationOutput(StrictModel):
    case_id: str
    status: Literal["pass","fail","needs_information","escalate","out_of_scope"]
    findings: list[RuleFinding] = Field(default_factory=list)
    human_review_required: bool
    summary: str = Field(min_length=10, max_length=400)

    @model_validator(mode="after")
    def escalation_requires_human(self):
        if self.status in {"escalate","out_of_scope"} and not self.human_review_required:
            raise ValueError("Escalated or out-of-scope cases require human review")
        if self.status == "pass" and any(f.severity in {"error","critical"} for f in self.findings):
            raise ValueError("A passing result cannot contain error or critical findings")
        return self

class ReviewSummaryInput(StrictModel):
    case_id: str
    extraction: KYCExtractionOutput
    risk_assessment: RiskAssessmentOutput
    compliance_result: ComplianceValidationOutput

class ReviewSummaryOutput(StrictModel):
    case_id: str
    operational_status: Literal["ready_for_analyst_review","needs_information","escalated","out_of_scope"]
    risk_band: RiskBand
    summary: str = Field(min_length=20, max_length=1200)
    key_findings: list[str] = Field(default_factory=list, max_length=10)
    missing_information: list[str] = Field(default_factory=list, max_length=10)
    next_actions: list[str] = Field(min_length=1, max_length=8)
    human_decision_required: bool = True
