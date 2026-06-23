"""ApplicantDB MCP Server - Analyzes applicant profile and employment history."""

import json
from typing import Any, Dict
from datetime import datetime
from src.models import ApplicantInfo, CreditHistory, ApplicantAnalysis
from src.config import INCOME_STABILITY_RULES, EMPLOYMENT_RISK_MAPPING
from src.utils import setup_logging

logger = setup_logging(__name__)


class ApplicantDBAgent:
    """Agent for analyzing applicant profile and employment history."""

    def __init__(self):
        self.name = "ApplicantDB"
        logger.info("ApplicantDB Agent initialized")

    def get_applicant_profile(
        self, applicant_info: Dict[str, Any], credit_history: Dict[str, Any]
    ) -> ApplicantAnalysis:
        """Analyze applicant profile and employment history."""
        try:
            applicant = ApplicantInfo(**applicant_info)
            credit = CreditHistory(**credit_history)

            income_stability_score = self._calculate_income_stability(applicant)
            employment_risk = self._assess_employment_risk(applicant)
            completeness_flags = self._check_data_completeness(applicant, credit)
            credit_summary = self._summarize_credit_history(credit)

            analysis = ApplicantAnalysis(
                income_stability_score=income_stability_score,
                employment_risk=employment_risk,
                credit_history_summary=credit_summary,
                application_completeness_flags=completeness_flags,
            )

            logger.info(
                f"Applicant {applicant.applicant_id} profile analyzed. "
                f"Income Stability: {income_stability_score}, Employment Risk: {employment_risk}"
            )
            return analysis

        except Exception as e:
            logger.error(f"Error analyzing applicant profile: {str(e)}")
            raise

    def validate_applicant_data(
        self, applicant_info: Dict[str, Any], credit_history: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Validate applicant data completeness and format."""
        try:
            ApplicantInfo(**applicant_info)
            CreditHistory(**credit_history)

            return {
                "is_valid": True,
                "errors": [],
                "message": "All applicant data is valid and complete",
            }
        except Exception as e:
            logger.warning(f"Data validation failed: {str(e)}")
            return {
                "is_valid": False,
                "errors": [str(e)],
                "message": "Validation failed - check errors",
            }

    def analyze_employment_stability(
        self, applicant_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calculate employment stability score and risk level."""
        try:
            applicant = ApplicantInfo(**applicant_info)

            score = self._calculate_income_stability(applicant)
            risk = self._assess_employment_risk(applicant)

            return {
                "applicant_id": applicant.applicant_id,
                "employment_type": applicant.employment_type,
                "years_employed": applicant.years_employed,
                "income_stability_score": score,
                "employment_risk": risk,
                "analysis_timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error analyzing employment stability: {str(e)}")
            raise

    def _calculate_income_stability(self, applicant: ApplicantInfo) -> float:
        """Calculate income stability score based on employment history."""
        employment_type = applicant.employment_type.lower()

        if applicant.years_employed >= 5:
            base_score = 85
        elif applicant.years_employed >= 2:
            base_score = 60
        else:
            base_score = 30

        # Adjust based on employment type
        employment_factor = {
            "employed": 1.0,
            "self-employed": 0.9,
            "retired": 0.85,
            "student": 0.3,
            "unemployed": 0.0,
        }.get(employment_type, 0.5)

        final_score = base_score * employment_factor
        return min(100, max(0, final_score))

    def _assess_employment_risk(self, applicant: ApplicantInfo) -> str:
        """Assess employment risk level."""
        employment_type = applicant.employment_type.lower()

        if employment_type not in EMPLOYMENT_RISK_MAPPING:
            return "medium"

        risk_score = EMPLOYMENT_RISK_MAPPING[employment_type]["risk_score"]

        if applicant.years_employed >= 5:
            risk_score *= 0.7
        elif applicant.years_employed < 1:
            risk_score *= 1.3

        if risk_score < 25:
            return "low"
        elif risk_score < 50:
            return "medium"
        else:
            return "high"

    def _check_data_completeness(
        self, applicant: ApplicantInfo, credit: CreditHistory
    ) -> list:
        """Check for data completeness issues."""
        flags = []

        if applicant.years_employed < 1:
            flags.append("Less than 1 year employment history")

        if applicant.income < 20000:
            flags.append("Low annual income")

        if credit.delinquencies_count > 0:
            flags.append(f"{credit.delinquencies_count} delinquencies found")

        if credit.credit_history_length_years < 3:
            flags.append("Limited credit history")

        return flags

    def _summarize_credit_history(self, credit: CreditHistory) -> str:
        """Generate credit history summary."""
        score = credit.credit_score
        history = credit.credit_history_length_years
        delinquencies = credit.delinquencies_count

        if score >= 750:
            score_desc = "Excellent"
        elif score >= 700:
            score_desc = "Very Good"
        elif score >= 650:
            score_desc = "Good"
        elif score >= 550:
            score_desc = "Fair"
        else:
            score_desc = "Poor"

        delinquency_desc = (
            f" with {delinquencies} delinquencies"
            if delinquencies > 0
            else " with clean payment history"
        )

        return f"{score_desc} credit score ({score}) with {history} years history{delinquency_desc}"


# Tool definitions for MCP exposure
async def get_applicant_profile_tool(applicant_info: str, credit_history: str) -> str:
    """MCP Tool: Get applicant profile analysis"""
    try:
        agent = ApplicantDBAgent()
        result = agent.get_applicant_profile(
            json.loads(applicant_info), json.loads(credit_history)
        )
        return json.dumps(result.model_dump())
    except Exception as e:
        return json.dumps({"error": str(e)})


async def validate_applicant_data_tool(
    applicant_info: str, credit_history: str
) -> str:
    """MCP Tool: Validate applicant data"""
    try:
        agent = ApplicantDBAgent()
        result = agent.validate_applicant_data(
            json.loads(applicant_info), json.loads(credit_history)
        )
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


async def analyze_employment_stability_tool(applicant_info: str) -> str:
    """MCP Tool: Analyze employment stability"""
    try:
        agent = ApplicantDBAgent()
        result = agent.analyze_employment_stability(json.loads(applicant_info))
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})
