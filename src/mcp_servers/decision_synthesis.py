"""DecisionSynthesis MCP Server - Synthesizes analyses into final decision."""

import json
from typing import Any, Dict, List
from datetime import datetime
from src.models import ApplicantAnalysis, RiskAnalysis, ApprovalDecision
from src.config import DECISION_THRESHOLDS
from src.utils import setup_logging, generate_case_id

logger = setup_logging(__name__)


class DecisionSynthesisAgent:
    """Agent for synthesizing all analyses into final decision."""

    def __init__(self):
        self.name = "DecisionSynthesis"
        logger.info("DecisionSynthesis Agent initialized")

    def calculate_risk_score(
        self,
        applicant_analysis: Dict[str, Any],
        risk_analysis: Dict[str, Any],
    ) -> float:
        """Aggregate all risk factors into 0-100 risk score."""
        try:
            app_analysis = ApplicantAnalysis(**applicant_analysis)
            risk_an = RiskAnalysis(**risk_analysis)

            # Start with base score
            base_score = 50

            # Income stability impact (0-30 points reduction)
            stability_adjustment = (100 - app_analysis.income_stability_score) * 0.3
            base_score += stability_adjustment

            # Credit risk impact (20-40 points)
            if risk_an.credit_score_risk_level == "low":
                base_score -= 15
            elif risk_an.credit_score_risk_level == "medium":
                base_score += 5
            else:  # high
                base_score += 25

            # DTI ratio impact
            if risk_an.dti_ratio > 43:
                base_score += 20
            elif risk_an.dti_ratio > 36:
                base_score += 10
            elif risk_an.dti_ratio > 28:
                base_score += 5

            # Loan amount risk
            if risk_an.loan_amount_risk == "high":
                base_score += 15
            elif risk_an.loan_amount_risk == "medium":
                base_score += 5

            # Anomalies impact
            base_score += len(risk_an.anomalies_detected) * 5

            # Clamp between 0-100
            final_score = max(0, min(100, base_score))
            return final_score

        except Exception as e:
            logger.error(f"Error calculating risk score: {str(e)}")
            return 75  # Default to higher risk on error

    def synthesize_decision(
        self,
        applicant_analysis: Dict[str, Any],
        risk_analysis: Dict[str, Any],
    ) -> ApprovalDecision:
        """Synthesize all analyses into final decision."""
        try:
            risk_score = self.calculate_risk_score(applicant_analysis, risk_analysis)

            # Determine classification based on risk score
            if risk_score < 35:
                classification = "Approved"
                confidence = 0.95
                factors = ["Low risk profile", "Good credit history", "Stable income"]
            elif risk_score < 50:
                classification = "Approved"
                confidence = 0.80
                factors = [
                    "Moderate risk profile",
                    "Enhanced monitoring recommended",
                ]
            elif risk_score < 70:
                classification = "Requires Manual Review"
                confidence = 0.75
                factors = ["Medium-to-high risk indicators", "Requires expert judgment"]
            else:
                classification = "Rejected"
                confidence = 0.90
                factors = ["High risk profile", "Compliance concerns"]

            explanation = self._generate_explanation(
                classification, risk_score, applicant_analysis, risk_analysis
            )

            decision = ApprovalDecision(
                case_id=generate_case_id(),
                classification=classification,
                risk_score=risk_score,
                confidence_level=confidence,
                key_decision_factors=factors,
                explanation=explanation,
                applicant_analysis=ApplicantAnalysis(**applicant_analysis),
                risk_analysis=RiskAnalysis(**risk_analysis),
            )

            logger.info(
                f"Decision synthesized: {classification} "
                f"(Risk Score: {risk_score:.1f}, Confidence: {confidence:.0%})"
            )
            return decision

        except Exception as e:
            logger.error(f"Error synthesizing decision: {str(e)}")
            raise

    def generate_explanation(
        self,
        applicant_analysis: Dict[str, Any],
        risk_analysis: Dict[str, Any],
        risk_score: float,
        classification: str,
    ) -> str:
        """Generate human-readable explanation."""
        return self._generate_explanation(
            classification, risk_score, applicant_analysis, risk_analysis
        )

    def _generate_explanation(
        self,
        classification: str,
        risk_score: float,
        applicant_analysis: Dict[str, Any],
        risk_analysis: Dict[str, Any],
    ) -> str:
        """Create detailed explanation for decision."""
        app_analysis = ApplicantAnalysis(**applicant_analysis)
        risk_an = RiskAnalysis(**risk_analysis)

        parts = [
            f"Application Decision: {classification}",
            f"Overall Risk Score: {risk_score:.1f}/100",
            "",
            "Analysis Summary:",
        ]

        # Add income stability
        parts.append(
            f"- Income Stability: {app_analysis.income_stability_score:.0f}/100 "
            f"({app_analysis.employment_risk} risk)"
        )

        # Add credit assessment
        parts.append(
            f"- Credit Profile: {app_analysis.credit_history_summary} "
            f"({risk_an.credit_score_risk_level} risk)"
        )

        # Add DTI ratio
        parts.append(f"- Debt-to-Income Ratio: {risk_an.dti_ratio:.1f}%")

        # Add loan amount risk
        parts.append(f"- Loan Amount Risk: {risk_an.loan_amount_risk}")

        # Add anomalies if any
        if risk_an.anomalies_detected:
            parts.append(f"- Anomalies Detected: {len(risk_an.anomalies_detected)}")
            for anomaly in risk_an.anomalies_detected:
                if isinstance(anomaly, dict):
                    parts.append(f"  • {anomaly.get('type', 'Unknown')}")
                else:
                    parts.append(f"  • {anomaly}")

        # Add decision rationale
        parts.append("")
        if classification == "Approved":
            parts.append("Rationale: Application meets all approval criteria.")
            if risk_score < 35:
                parts.append("Terms: Standard loan terms offered.")
            else:
                parts.append("Terms: Enhanced monitoring and rate adjustment recommended.")
        elif classification == "Requires Manual Review":
            parts.append(
                "Rationale: Application requires expert review due to mixed risk indicators."
            )
            parts.append(
                "Action: Application will be escalated to a loan officer for detailed evaluation."
            )
        else:  # Rejected
            parts.append("Rationale: Application does not meet approval criteria.")
            if risk_an.compliance_hard_stop:
                parts.append(f"Reason: {risk_an.compliance_reason or 'Compliance violation'}")
            else:
                parts.append("Reason: Risk profile exceeds acceptable thresholds.")

        return "\n".join(parts)


# Tool definitions for MCP exposure
async def calculate_risk_score_tool(
    applicant_analysis: str, risk_analysis: str
) -> str:
    """MCP Tool: Calculate risk score"""
    try:
        agent = DecisionSynthesisAgent()
        result = agent.calculate_risk_score(
            json.loads(applicant_analysis), json.loads(risk_analysis)
        )
        return json.dumps({"risk_score": result})
    except Exception as e:
        return json.dumps({"error": str(e)})


async def synthesize_decision_tool(
    applicant_analysis: str, risk_analysis: str
) -> str:
    """MCP Tool: Synthesize decision"""
    try:
        agent = DecisionSynthesisAgent()
        result = agent.synthesize_decision(
            json.loads(applicant_analysis), json.loads(risk_analysis)
        )
        return json.dumps(result.model_dump(mode="json"))
    except Exception as e:
        return json.dumps({"error": str(e)})


async def generate_explanation_tool(
    applicant_analysis: str,
    risk_analysis: str,
    risk_score: str,
    classification: str,
) -> str:
    """MCP Tool: Generate explanation"""
    try:
        agent = DecisionSynthesisAgent()
        result = agent.generate_explanation(
            json.loads(applicant_analysis),
            json.loads(risk_analysis),
            float(risk_score),
            classification,
        )
        return json.dumps({"explanation": result})
    except Exception as e:
        return json.dumps({"error": str(e)})
