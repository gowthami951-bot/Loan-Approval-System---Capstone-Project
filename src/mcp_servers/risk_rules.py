"""RiskRulesDB MCP Server - Financial risk analysis and compliance checks."""

import json
from typing import Any, Dict
from datetime import datetime
from src.models import LoanApplication, RiskAnalysis
from src.config import (
    COMPLIANCE_RULES,
    DTI_LIMITS,
    RISK_FACTORS,
    CREDIT_SCORE_RISK_MAPPING,
    ANOMALY_DETECTION_RULES,
)
from src.utils import setup_logging

logger = setup_logging(__name__)


class RiskRulesAgent:
    """Agent for financial risk analysis and compliance checks."""

    def __init__(self):
        self.name = "RiskRulesDB"
        logger.info("RiskRulesDB Agent initialized")

    def calculate_dti_ratio(self, loan_app: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate Debt-to-Income ratio."""
        try:
            app = LoanApplication(**loan_app)
            monthly_income = app.applicant_info.income / 12
            monthly_loan_payment = self._calculate_monthly_payment(
                app.loan_request.loan_amount, app.loan_request.loan_tenure_months
            )
            existing_monthly_liability = app.existing_liabilities / 12

            total_monthly_debt = monthly_loan_payment + existing_monthly_liability
            dti_ratio = (total_monthly_debt / monthly_income * 100) if monthly_income > 0 else 100

            return {
                "monthly_income": monthly_income,
                "monthly_new_loan_payment": monthly_loan_payment,
                "monthly_existing_liabilities": existing_monthly_liability,
                "total_monthly_debt": total_monthly_debt,
                "dti_ratio": min(100, dti_ratio),
                "calculation_timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error calculating DTI: {str(e)}")
            raise

    def assess_credit_risk(self, credit_score: int) -> Dict[str, Any]:
        """Map credit score to risk level."""
        for category, details in CREDIT_SCORE_RISK_MAPPING.items():
            score_range = details["range"]
            if score_range[0] <= credit_score <= score_range[1]:
                return {
                    "credit_score": credit_score,
                    "category": category,
                    "risk_level": details["risk"],
                    "risk_score_contribution": details["score_contribution"],
                    "assessment_timestamp": datetime.utcnow().isoformat(),
                }

        return {
            "credit_score": credit_score,
            "category": "unknown",
            "risk_level": "high",
            "risk_score_contribution": 75,
            "assessment_timestamp": datetime.utcnow().isoformat(),
        }

    def analyze_loan_amount_risk(self, loan_app: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze loan amount risk relative to income."""
        try:
            app = LoanApplication(**loan_app)
            annual_income = app.applicant_info.income
            loan_to_income_ratio = app.loan_request.loan_amount / annual_income

            if loan_to_income_ratio > 10:
                risk = "critical"
                score_contribution = 40
            elif loan_to_income_ratio > 5:
                risk = "high"
                score_contribution = 30
            elif loan_to_income_ratio > 3:
                risk = "medium"
                score_contribution = 15
            else:
                risk = "low"
                score_contribution = 5

            return {
                "loan_amount": app.loan_request.loan_amount,
                "annual_income": annual_income,
                "loan_to_income_ratio": loan_to_income_ratio,
                "risk_level": risk,
                "risk_score_contribution": score_contribution,
                "analysis_timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error analyzing loan amount risk: {str(e)}")
            raise

    def detect_anomalies(self, loan_app: Dict[str, Any]) -> Dict[str, Any]:
        """Detect anomalies and red flags."""
        try:
            app = LoanApplication(**loan_app)
            anomalies = []

            # Check for extremely high loan-to-income ratio
            loan_to_income = app.loan_request.loan_amount / app.applicant_info.income
            if loan_to_income > 10:
                anomalies.append({
                    "type": "extremely_high_loan_to_income",
                    "ratio": loan_to_income,
                    "severity": "critical",
                })

            # Check for delinquencies
            if app.credit_history.delinquencies_count > 0:
                anomalies.append({
                    "type": "payment_delinquencies",
                    "count": app.credit_history.delinquencies_count,
                    "severity": "high",
                })

            # Check short credit history
            if app.credit_history.credit_history_length_years < 2:
                anomalies.append({
                    "type": "short_credit_history",
                    "years": app.credit_history.credit_history_length_years,
                    "severity": "medium",
                })

            # Check liabilities to income ratio
            liabilities_ratio = app.existing_liabilities / app.applicant_info.income
            if liabilities_ratio > 3:
                anomalies.append({
                    "type": "high_existing_liabilities",
                    "ratio": liabilities_ratio,
                    "severity": "medium",
                })

            return {
                "anomalies_detected": anomalies,
                "anomaly_count": len(anomalies),
                "detection_timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error detecting anomalies: {str(e)}")
            raise

    def apply_compliance_rules(self, loan_app: Dict[str, Any]) -> Dict[str, Any]:
        """Apply hard compliance rules."""
        try:
            app = LoanApplication(**loan_app)
            hard_stops = []

            # Age check
            if app.applicant_info.age < COMPLIANCE_RULES["min_age"]:
                hard_stops.append("Age below minimum requirement (18)")
            if app.applicant_info.age > COMPLIANCE_RULES["max_age"]:
                hard_stops.append("Age exceeds maximum limit")

            # Credit score check
            if app.credit_history.credit_score < COMPLIANCE_RULES["min_credit_score"]:
                hard_stops.append(
                    f"Credit score below minimum ({COMPLIANCE_RULES['min_credit_score']})"
                )

            # Employment check
            if app.applicant_info.employment_type.lower() == "unemployed":
                hard_stops.append("Applicant is currently unemployed")

            # DTI check
            dti_info = self.calculate_dti_ratio(loan_app)
            dti_limit = DTI_LIMITS.get(
                app.loan_request.loan_purpose.lower(),
                COMPLIANCE_RULES["max_dti_ratio"],
            )

            if dti_info["dti_ratio"] > dti_limit:
                hard_stops.append(f"DTI ratio exceeds limit ({dti_info['dti_ratio']:.1f}% > {dti_limit}%)")

            return {
                "is_compliant": len(hard_stops) == 0,
                "hard_stops": hard_stops,
                "compliance_check_timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error applying compliance rules: {str(e)}")
            raise

    def _calculate_monthly_payment(
        self, principal: float, tenure_months: int, annual_rate: float = 0.06
    ) -> float:
        """Calculate approximate monthly payment using standard formula."""
        monthly_rate = annual_rate / 12
        if monthly_rate == 0:
            return principal / tenure_months

        monthly_payment = principal * (
            monthly_rate * (1 + monthly_rate) ** tenure_months
        ) / ((1 + monthly_rate) ** tenure_months - 1)
        return monthly_payment


# Tool definitions for MCP exposure
async def calculate_dti_ratio_tool(loan_app: str) -> str:
    """MCP Tool: Calculate DTI ratio"""
    try:
        agent = RiskRulesAgent()
        result = agent.calculate_dti_ratio(json.loads(loan_app))
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


async def assess_credit_risk_tool(credit_score: str) -> str:
    """MCP Tool: Assess credit risk"""
    try:
        agent = RiskRulesAgent()
        result = agent.assess_credit_risk(int(credit_score))
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


async def analyze_loan_amount_risk_tool(loan_app: str) -> str:
    """MCP Tool: Analyze loan amount risk"""
    try:
        agent = RiskRulesAgent()
        result = agent.analyze_loan_amount_risk(json.loads(loan_app))
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


async def detect_anomalies_tool(loan_app: str) -> str:
    """MCP Tool: Detect anomalies"""
    try:
        agent = RiskRulesAgent()
        result = agent.detect_anomalies(json.loads(loan_app))
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


async def apply_compliance_rules_tool(loan_app: str) -> str:
    """MCP Tool: Apply compliance rules"""
    try:
        agent = RiskRulesAgent()
        result = agent.apply_compliance_rules(json.loads(loan_app))
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})
