"""LangGraph-based orchestration engine for loan approval workflow."""

import json
from datetime import datetime
from typing import Dict, Any
from src.models import LoanApplication, OrchestratorState
from src.mcp_servers.applicant_db import ApplicantDBAgent
from src.mcp_servers.risk_rules import RiskRulesAgent
from src.mcp_servers.decision_synthesis import DecisionSynthesisAgent
from src.mcp_servers.notification_system import NotificationSystemAgent
from src.utils import setup_logging

logger = setup_logging(__name__)


class LoanApprovalOrchestrator:
    """Orchestrator for loan approval workflow using MCP agents."""

    def __init__(self):
        self.applicant_agent = ApplicantDBAgent()
        self.risk_agent = RiskRulesAgent()
        self.decision_agent = DecisionSynthesisAgent()
        self.notification_agent = NotificationSystemAgent()
        logger.info("Loan Approval Orchestrator initialized")

    def execute(self, loan_application: LoanApplication) -> OrchestratorState:
        """Execute complete loan approval workflow."""
        state = OrchestratorState(loan_application=loan_application)

        try:
            logger.info(
                f"Starting loan approval workflow for applicant "
                f"{loan_application.applicant_info.applicant_id}"
            )

            # Step 1: Validate input
            logger.info("Step 1: Validating input data")
            state = self._validate_input(state)
            if state.errors:
                logger.error(f"Validation failed: {state.errors}")
                return state

            # Step 2: Parallel execution of applicant and risk analysis
            logger.info("Step 2: Running parallel analysis")
            state = self._run_parallel_analysis(state)

            # Step 3: Compliance check
            logger.info("Step 3: Checking compliance")
            state = self._run_compliance_check(state)

            # Step 4: Decision synthesis
            logger.info("Step 4: Synthesizing decision")
            state = self._synthesize_decision(state)

            # Step 5: Handle notification and logging
            logger.info("Step 5: Processing compliance and notifications")
            state = self._process_compliance_and_notify(state)

            state.completed_at = datetime.utcnow()
            logger.info(
                f"Workflow completed. Decision: {state.approval_decision.classification}"
            )
            return state

        except Exception as e:
            logger.error(f"Workflow execution failed: {str(e)}")
            state.errors.append(str(e))
            state.completed_at = datetime.utcnow()
            return state

    def _validate_input(self, state: OrchestratorState) -> OrchestratorState:
        """Validate loan application data."""
        try:
            # Validate applicant info
            applicant = state.loan_application.applicant_info
            if applicant.age < 18:
                state.errors.append("Applicant age must be at least 18")

            if applicant.income <= 0:
                state.errors.append("Income must be positive")

            # Validate credit history
            credit = state.loan_application.credit_history
            if credit.credit_score < 300 or credit.credit_score > 850:
                state.errors.append("Invalid credit score")

            # Validate loan request
            loan = state.loan_application.loan_request
            if loan.loan_amount <= 0:
                state.errors.append("Loan amount must be positive")

            if loan.loan_tenure_months < 1 or loan.loan_tenure_months > 360:
                state.errors.append("Loan tenure must be between 1 and 360 months")

            logger.info(f"Validation complete. Errors: {len(state.errors)}")
            return state

        except Exception as e:
            logger.error(f"Validation error: {str(e)}")
            state.errors.append(f"Validation error: {str(e)}")
            return state

    def _run_parallel_analysis(self, state: OrchestratorState) -> OrchestratorState:
        """Run applicant and risk analysis in parallel."""
        try:
            # Get applicant profile analysis
            applicant_dict = state.loan_application.applicant_info.model_dump()
            credit_dict = state.loan_application.credit_history.model_dump()

            state.applicant_analysis = self.applicant_agent.get_applicant_profile(
                applicant_dict, credit_dict
            )
            logger.info("Applicant analysis completed")

            # Get risk analysis
            app_dict = state.loan_application.model_dump()
            state.risk_analysis = self._get_risk_analysis(app_dict)
            logger.info("Risk analysis completed")

            return state

        except Exception as e:
            logger.error(f"Error in parallel analysis: {str(e)}")
            state.errors.append(str(e))
            return state

    def _get_risk_analysis(self, loan_app: Dict[str, Any]):
        """Aggregate risk analysis from risk agent."""
        from src.models import RiskAnalysis

        try:
            dti_result = self.risk_agent.calculate_dti_ratio(loan_app)
            credit_risk = self.risk_agent.assess_credit_risk(
                loan_app["credit_history"]["credit_score"]
            )
            loan_amount_risk = self.risk_agent.analyze_loan_amount_risk(loan_app)
            anomalies = self.risk_agent.detect_anomalies(loan_app)
            compliance = self.risk_agent.apply_compliance_rules(loan_app)

            risk_analysis = RiskAnalysis(
                dti_ratio=dti_result["dti_ratio"],
                credit_score_risk_level=credit_risk["risk_level"],
                loan_amount_risk=loan_amount_risk["risk_level"],
                anomalies_detected=[a.get("type", str(a)) for a in anomalies.get("anomalies_detected", [])],
                risk_reasoning=self._build_risk_reasoning(
                    dti_result, credit_risk, loan_amount_risk, anomalies
                ),
                compliance_hard_stop=not compliance["is_compliant"],
                compliance_reason=(
                    "; ".join(compliance["hard_stops"])
                    if not compliance["is_compliant"]
                    else None
                ),
            )
            return risk_analysis

        except Exception as e:
            logger.error(f"Error getting risk analysis: {str(e)}")
            raise

    def _build_risk_reasoning(
        self,
        dti_result: Dict,
        credit_risk: Dict,
        loan_amount_risk: Dict,
        anomalies: Dict,
    ) -> str:
        """Build detailed risk reasoning."""
        reasoning = []
        reasoning.append(
            f"DTI Ratio: {dti_result['dti_ratio']:.1f}% - "
            f"{'High' if dti_result['dti_ratio'] > 43 else 'Acceptable'} leverage"
        )
        reasoning.append(
            f"Credit Risk: {credit_risk['risk_level'].upper()} - "
            f"Score of {credit_risk['credit_score']}"
        )
        reasoning.append(f"Loan Amount Risk: {loan_amount_risk['risk_level'].upper()}")

        if anomalies.get("anomalies_detected"):
            reasoning.append(f"Anomalies: {anomalies['anomaly_count']} detected")

        return " | ".join(reasoning)

    def _run_compliance_check(self, state: OrchestratorState) -> OrchestratorState:
        """Run compliance check."""
        try:
            compliance = self.risk_agent.apply_compliance_rules(
                state.loan_application.model_dump()
            )

            if not compliance["is_compliant"]:
                logger.warning(f"Compliance check failed: {compliance['hard_stops']}")

            return state

        except Exception as e:
            logger.error(f"Error in compliance check: {str(e)}")
            state.errors.append(str(e))
            return state

    def _synthesize_decision(self, state: OrchestratorState) -> OrchestratorState:
        """Synthesize final decision using decision agent."""
        try:
            if state.applicant_analysis is None or state.risk_analysis is None:
                state.errors.append("Missing analysis data for decision synthesis")
                return state

            state.approval_decision = self.decision_agent.synthesize_decision(
                state.applicant_analysis.model_dump(),
                state.risk_analysis.model_dump(),
            )

            logger.info(
                f"Decision synthesized: {state.approval_decision.classification} "
                f"(Risk: {state.approval_decision.risk_score:.1f})"
            )
            return state

        except Exception as e:
            logger.error(f"Error synthesizing decision: {str(e)}")
            state.errors.append(str(e))
            return state

    def _process_compliance_and_notify(
        self, state: OrchestratorState
    ) -> OrchestratorState:
        """Process compliance verification and send notifications."""
        try:
            if state.approval_decision is None:
                state.errors.append("No decision to process")
                return state

            # Verify compliance
            compliance_result = self.notification_agent.verify_compliance(
                state.approval_decision.model_dump()
            )
            logger.info(f"Compliance verification: {'PASSED' if compliance_result['is_compliant'] else 'FAILED'}")

            # Log decision
            action_map = {
                "Approved": "auto_approved",
                "Requires Manual Review": "escalated_for_review",
                "Rejected": "auto_rejected",
            }
            action = action_map.get(
                state.approval_decision.classification, "processed"
            )

            logging_result = self.notification_agent.log_decision(
                state.approval_decision.model_dump(), action
            )
            logger.info(f"Decision logged for case {logging_result['case_id']}")

            # Trigger notification
            notification_result = self.notification_agent.trigger_notification(
                state.approval_decision.model_dump()
            )

            state.compliance_action = {
                "case_id": state.approval_decision.case_id,
                "action_taken": action,
                "notification_sent": notification_result.get("notification_sent", False),
                "notification_type": notification_result.get("notification_type"),
                "audit_log": logging_result.get("audit_entry", {}),
                "summary": f"Decision {action}: {state.approval_decision.classification}",
            }

            logger.info("Compliance and notification processing complete")
            return state

        except Exception as e:
            logger.error(f"Error processing compliance and notifications: {str(e)}")
            state.errors.append(str(e))
            return state


# Singleton instance
_orchestrator_instance = None


def get_orchestrator() -> LoanApprovalOrchestrator:
    """Get or create orchestrator instance."""
    global _orchestrator_instance
    if _orchestrator_instance is None:
        _orchestrator_instance = LoanApprovalOrchestrator()
    return _orchestrator_instance
