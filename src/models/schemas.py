from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator


class ApplicantInfo(BaseModel):
    applicant_id: str = Field(..., description="Unique identifier for the applicant")
    age: int = Field(..., ge=18, le=100, description="Age of the applicant")
    income: float = Field(..., gt=0, description="Annual income in dollars")
    employment_type: str = Field(
        ..., description="Employment type (employed, self-employed, retired, student)"
    )
    years_employed: int = Field(..., ge=0, description="Years in current employment")
    location: str = Field(..., description="Geographic location (state or city)")


class CreditHistory(BaseModel):
    credit_score: int = Field(..., ge=300, le=850, description="FICO credit score")
    credit_history_length_years: int = Field(
        ..., ge=0, description="Years of credit history"
    )
    payment_history_summary: str = Field(
        ..., description="Payment history summary (good, fair, poor)"
    )
    delinquencies_count: int = Field(..., ge=0, description="Number of delinquencies")


class LoanRequest(BaseModel):
    loan_amount: float = Field(..., gt=0, description="Requested loan amount in dollars")
    loan_tenure_months: int = Field(
        ..., ge=1, le=360, description="Requested loan tenure in months"
    )
    loan_purpose: str = Field(
        ..., description="Purpose of loan (home, auto, education, debt_consolidation, personal)"
    )


class LoanApplication(BaseModel):
    applicant_info: ApplicantInfo
    credit_history: CreditHistory
    loan_request: LoanRequest
    existing_liabilities: float = Field(..., ge=0, description="Total existing debts")
    application_timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "applicant_info": {
                    "applicant_id": "APP001",
                    "age": 35,
                    "income": 75000,
                    "employment_type": "employed",
                    "years_employed": 5,
                    "location": "California",
                },
                "credit_history": {
                    "credit_score": 720,
                    "credit_history_length_years": 10,
                    "payment_history_summary": "good",
                    "delinquencies_count": 0,
                },
                "loan_request": {
                    "loan_amount": 250000,
                    "loan_tenure_months": 360,
                    "loan_purpose": "home",
                },
                "existing_liabilities": 50000,
            }
        }


class ApplicantAnalysis(BaseModel):
    income_stability_score: float = Field(
        ..., ge=0, le=100, description="Income stability score (0-100)"
    )
    employment_risk: str = Field(
        ..., description="Employment risk level (low, medium, high)"
    )
    credit_history_summary: str = Field(..., description="Summary of credit history")
    application_completeness_flags: List[str] = Field(
        default_factory=list, description="List of any data completeness issues"
    )
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)


class RiskAnalysis(BaseModel):
    dti_ratio: float = Field(..., ge=0, le=100, description="Debt-to-Income ratio")
    credit_score_risk_level: str = Field(
        ..., description="Credit risk level (low, medium, high)"
    )
    loan_amount_risk: str = Field(
        ..., description="Loan amount risk level (low, medium, high)"
    )
    anomalies_detected: List[str] = Field(
        default_factory=list, description="List of detected anomalies"
    )
    risk_reasoning: str = Field(..., description="Detailed reasoning for risk assessment")
    compliance_hard_stop: bool = Field(
        False, description="Whether there's a compliance violation"
    )
    compliance_reason: Optional[str] = Field(None, description="Reason for hard stop")
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)


class ApprovalDecision(BaseModel):
    case_id: str = Field(..., description="Unique case identifier")
    classification: str = Field(
        ..., description="Decision classification (Approved, Rejected, Requires Manual Review)"
    )
    risk_score: float = Field(
        ..., ge=0, le=100, description="Overall risk score (0-100)"
    )
    confidence_level: float = Field(
        ..., ge=0, le=1, description="Confidence level of decision (0-1)"
    )
    key_decision_factors: List[str] = Field(..., description="List of key factors")
    explanation: str = Field(..., description="Human-readable explanation of decision")
    decision_timestamp: datetime = Field(default_factory=datetime.utcnow)
    applicant_analysis: Optional[ApplicantAnalysis] = None
    risk_analysis: Optional[RiskAnalysis] = None


class ComplianceAction(BaseModel):
    case_id: str = Field(..., description="Reference to approval decision case ID")
    action_taken: str = Field(
        ..., description="Action taken (approved, rejected, escalated, pending_review)"
    )
    notification_sent: bool = Field(..., description="Whether notification was sent")
    notification_type: Optional[str] = Field(None, description="Type of notification")
    audit_log: Dict[str, Any] = Field(default_factory=dict, description="Audit trail")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    summary: str = Field(..., description="Summary of compliance check")


class OrchestratorState(BaseModel):
    loan_application: LoanApplication
    applicant_analysis: Optional[ApplicantAnalysis] = None
    risk_analysis: Optional[RiskAnalysis] = None
    approval_decision: Optional[ApprovalDecision] = None
    compliance_action: Optional[ComplianceAction] = None
    errors: List[str] = Field(default_factory=list)
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None

    class Config:
        arbitrary_types_allowed = True
