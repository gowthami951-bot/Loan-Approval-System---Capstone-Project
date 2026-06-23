"""Tests for MCP Server agents."""

import pytest
from src.mcp_servers.applicant_db import ApplicantDBAgent
from src.mcp_servers.risk_rules import RiskRulesAgent
from src.mcp_servers.decision_synthesis import DecisionSynthesisAgent
from src.models import (
    ApplicantInfo,
    CreditHistory,
    LoanRequest,
    LoanApplication,
    ApplicantAnalysis,
    RiskAnalysis,
)


class TestApplicantDBAgent:
    def setup_method(self):
        self.agent = ApplicantDBAgent()
        self.sample_applicant = {
            "applicant_id": "APP001",
            "age": 35,
            "income": 75000,
            "employment_type": "employed",
            "years_employed": 5,
            "location": "California",
        }
        self.sample_credit = {
            "credit_score": 720,
            "credit_history_length_years": 10,
            "payment_history_summary": "good",
            "delinquencies_count": 0,
        }

    def test_get_applicant_profile(self):
        result = self.agent.get_applicant_profile(
            self.sample_applicant, self.sample_credit
        )
        assert isinstance(result, ApplicantAnalysis)
        assert result.employment_risk in ["low", "medium", "high"]
        assert 0 <= result.income_stability_score <= 100

    def test_validate_applicant_data_valid(self):
        result = self.agent.validate_applicant_data(
            self.sample_applicant, self.sample_credit
        )
        assert result["is_valid"] is True
        assert len(result["errors"]) == 0

    def test_validate_applicant_data_invalid(self):
        invalid_applicant = self.sample_applicant.copy()
        invalid_applicant["age"] = 10  # Too young
        result = self.agent.validate_applicant_data(
            invalid_applicant, self.sample_credit
        )
        assert result["is_valid"] is False

    def test_employment_stability_high(self):
        result = self.agent.analyze_employment_stability(self.sample_applicant)
        assert result["employment_risk"] in ["low", "medium", "high"]
        assert result["years_employed"] == 5

    def test_employment_stability_low(self):
        applicant = self.sample_applicant.copy()
        applicant["employment_type"] = "student"
        result = self.agent.analyze_employment_stability(applicant)
        assert result["employment_risk"] == "high"


class TestRiskRulesAgent:
    def setup_method(self):
        self.agent = RiskRulesAgent()
        self.sample_loan_app = {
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

    def test_calculate_dti_ratio(self):
        result = self.agent.calculate_dti_ratio(self.sample_loan_app)
        assert "dti_ratio" in result
        assert result["dti_ratio"] >= 0

    def test_assess_credit_risk_excellent(self):
        result = self.agent.assess_credit_risk(750)
        assert result["risk_level"] == "low"
        assert result["category"] == "excellent"

    def test_assess_credit_risk_poor(self):
        result = self.agent.assess_credit_risk(400)
        assert result["risk_level"] == "high"
        assert result["category"] == "poor"

    def test_analyze_loan_amount_risk_low(self):
        result = self.agent.analyze_loan_amount_risk(self.sample_loan_app)
        assert result["risk_level"] in ["low", "medium", "high", "critical"]

    def test_detect_anomalies_none(self):
        result = self.agent.detect_anomalies(self.sample_loan_app)
        assert "anomalies_detected" in result
        assert isinstance(result["anomalies_detected"], list)

    def test_detect_anomalies_high_dti(self):
        app = self.sample_loan_app.copy()
        app["loan_request"]["loan_amount"] = 2000000  # Very high
        result = self.agent.detect_anomalies(app)
        assert len(result["anomalies_detected"]) > 0

    def test_apply_compliance_rules_pass(self):
        result = self.agent.apply_compliance_rules(self.sample_loan_app)
        assert "is_compliant" in result
        assert isinstance(result["hard_stops"], list)

    def test_apply_compliance_rules_fail_age(self):
        app = self.sample_loan_app.copy()
        app["applicant_info"]["age"] = 15
        result = self.agent.apply_compliance_rules(app)
        assert result["is_compliant"] is False


class TestDecisionSynthesisAgent:
    def setup_method(self):
        self.agent = DecisionSynthesisAgent()
        self.sample_applicant_analysis = {
            "income_stability_score": 85.0,
            "employment_risk": "low",
            "credit_history_summary": "Excellent credit score of 720",
            "application_completeness_flags": [],
        }
        self.sample_risk_analysis = {
            "dti_ratio": 25.0,
            "credit_score_risk_level": "low",
            "loan_amount_risk": "low",
            "anomalies_detected": [],
            "risk_reasoning": "Low risk across all dimensions",
            "compliance_hard_stop": False,
            "compliance_reason": None,
        }

    def test_calculate_risk_score(self):
        risk_score = self.agent.calculate_risk_score(
            self.sample_applicant_analysis, self.sample_risk_analysis
        )
        assert 0 <= risk_score <= 100

    def test_calculate_risk_score_high_risk(self):
        risk_analysis = self.sample_risk_analysis.copy()
        risk_analysis["credit_score_risk_level"] = "high"
        risk_analysis["loan_amount_risk"] = "high"
        risk_analysis["dti_ratio"] = 50
        risk_score = self.agent.calculate_risk_score(
            self.sample_applicant_analysis, risk_analysis
        )
        assert risk_score > 50

    def test_synthesize_decision_approved(self):
        decision = self.agent.synthesize_decision(
            self.sample_applicant_analysis, self.sample_risk_analysis
        )
        assert decision.classification in ["Approved", "Rejected", "Requires Manual Review"]
        assert decision.case_id.startswith("CASE-")
        assert 0 <= decision.confidence_level <= 1

    def test_synthesize_decision_rejected(self):
        applicant_analysis = self.sample_applicant_analysis.copy()
        applicant_analysis["income_stability_score"] = 10
        risk_analysis = self.sample_risk_analysis.copy()
        risk_analysis["credit_score_risk_level"] = "high"
        risk_analysis["loan_amount_risk"] = "critical"

        decision = self.agent.synthesize_decision(applicant_analysis, risk_analysis)
        assert decision.risk_score > 50

    def test_generate_explanation(self):
        explanation = self.agent.generate_explanation(
            self.sample_applicant_analysis,
            self.sample_risk_analysis,
            35.0,
            "Approved",
        )
        assert len(explanation) > 0
        assert "Risk Score" in explanation or "risk" in explanation.lower()
