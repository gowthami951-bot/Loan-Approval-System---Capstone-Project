"""Tests for Pydantic data models."""

import pytest
from datetime import datetime
from src.models import (
    ApplicantInfo,
    CreditHistory,
    LoanRequest,
    LoanApplication,
    ApplicantAnalysis,
    RiskAnalysis,
    ApprovalDecision,
)


class TestApplicantInfo:
    def test_valid_applicant_info(self):
        applicant = ApplicantInfo(
            applicant_id="APP001",
            age=35,
            income=75000,
            employment_type="employed",
            years_employed=5,
            location="California",
        )
        assert applicant.applicant_id == "APP001"
        assert applicant.age == 35
        assert applicant.income == 75000

    def test_invalid_age_below_minimum(self):
        with pytest.raises(ValueError):
            ApplicantInfo(
                applicant_id="APP001",
                age=17,
                income=75000,
                employment_type="employed",
                years_employed=5,
                location="California",
            )

    def test_invalid_negative_income(self):
        with pytest.raises(ValueError):
            ApplicantInfo(
                applicant_id="APP001",
                age=35,
                income=-1000,
                employment_type="employed",
                years_employed=5,
                location="California",
            )


class TestCreditHistory:
    def test_valid_credit_history(self):
        credit = CreditHistory(
            credit_score=720,
            credit_history_length_years=10,
            payment_history_summary="good",
            delinquencies_count=0,
        )
        assert credit.credit_score == 720
        assert credit.delinquencies_count == 0

    def test_invalid_credit_score_too_low(self):
        with pytest.raises(ValueError):
            CreditHistory(
                credit_score=200,
                credit_history_length_years=10,
                payment_history_summary="good",
                delinquencies_count=0,
            )

    def test_invalid_credit_score_too_high(self):
        with pytest.raises(ValueError):
            CreditHistory(
                credit_score=900,
                credit_history_length_years=10,
                payment_history_summary="good",
                delinquencies_count=0,
            )


class TestLoanRequest:
    def test_valid_loan_request(self):
        loan = LoanRequest(
            loan_amount=250000,
            loan_tenure_months=360,
            loan_purpose="home",
        )
        assert loan.loan_amount == 250000
        assert loan.loan_tenure_months == 360

    def test_invalid_negative_loan_amount(self):
        with pytest.raises(ValueError):
            LoanRequest(
                loan_amount=-100000,
                loan_tenure_months=360,
                loan_purpose="home",
            )


class TestLoanApplication:
    def test_valid_complete_application(self):
        app = LoanApplication(
            applicant_info=ApplicantInfo(
                applicant_id="APP001",
                age=35,
                income=75000,
                employment_type="employed",
                years_employed=5,
                location="California",
            ),
            credit_history=CreditHistory(
                credit_score=720,
                credit_history_length_years=10,
                payment_history_summary="good",
                delinquencies_count=0,
            ),
            loan_request=LoanRequest(
                loan_amount=250000,
                loan_tenure_months=360,
                loan_purpose="home",
            ),
            existing_liabilities=50000,
        )
        assert app.applicant_info.applicant_id == "APP001"
        assert app.credit_history.credit_score == 720


class TestApplicantAnalysis:
    def test_valid_applicant_analysis(self):
        analysis = ApplicantAnalysis(
            income_stability_score=85.5,
            employment_risk="low",
            credit_history_summary="Excellent credit with clean history",
            application_completeness_flags=[],
        )
        assert analysis.income_stability_score == 85.5
        assert analysis.employment_risk == "low"

    def test_income_stability_score_bounds(self):
        with pytest.raises(ValueError):
            ApplicantAnalysis(
                income_stability_score=150,
                employment_risk="low",
                credit_history_summary="Test",
                application_completeness_flags=[],
            )


class TestRiskAnalysis:
    def test_valid_risk_analysis(self):
        analysis = RiskAnalysis(
            dti_ratio=25.5,
            credit_score_risk_level="low",
            loan_amount_risk="low",
            anomalies_detected=[],
            risk_reasoning="Positive risk indicators across all dimensions",
            compliance_hard_stop=False,
        )
        assert analysis.dti_ratio == 25.5
        assert analysis.compliance_hard_stop is False

    def test_risk_analysis_with_anomalies(self):
        analysis = RiskAnalysis(
            dti_ratio=45.0,
            credit_score_risk_level="medium",
            loan_amount_risk="high",
            anomalies_detected=["high_loan_to_income", "short_credit_history"],
            risk_reasoning="Multiple risk factors detected",
            compliance_hard_stop=False,
        )
        assert len(analysis.anomalies_detected) == 2


class TestApprovalDecision:
    def test_valid_approval_decision(self):
        decision = ApprovalDecision(
            case_id="CASE-20240623120530-ABC123D",
            classification="Approved",
            risk_score=35.0,
            confidence_level=0.95,
            key_decision_factors=["Low risk profile", "Good credit"],
            explanation="Application approved based on strong profile",
        )
        assert decision.classification == "Approved"
        assert decision.risk_score == 35.0

    def test_decision_classification_values(self):
        valid_classifications = ["Approved", "Rejected", "Requires Manual Review"]
        for classification in valid_classifications:
            decision = ApprovalDecision(
                case_id="CASE-TEST",
                classification=classification,
                risk_score=50.0,
                confidence_level=0.80,
                key_decision_factors=["Test"],
                explanation="Test",
            )
            assert decision.classification == classification
