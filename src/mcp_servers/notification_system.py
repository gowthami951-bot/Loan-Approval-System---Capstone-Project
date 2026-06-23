"""NotificationSystem MCP Server - Compliance, notifications, and case tracking."""

import json
from typing import Any, Dict
from datetime import datetime
from src.utils import setup_logging

logger = setup_logging(__name__)


class NotificationSystemAgent:
    """Agent for compliance verification, notifications, and case tracking."""

    def __init__(self):
        self.name = "NotificationSystem"
        logger.info("NotificationSystem Agent initialized")
        self.case_registry = {}

    def verify_compliance(self, approval_decision: Dict[str, Any]) -> Dict[str, Any]:
        """Final compliance verification."""
        try:
            classification = approval_decision.get("classification")
            case_id = approval_decision.get("case_id")

            compliance_checks = []
            all_passed = True

            # Check for hard stops
            if approval_decision.get("risk_analysis", {}).get("compliance_hard_stop"):
                compliance_checks.append({
                    "check": "Compliance Hard Stop",
                    "status": "FAILED",
                    "reason": approval_decision.get("risk_analysis", {}).get(
                        "compliance_reason", "Compliance violation detected"
                    ),
                })
                all_passed = False
            else:
                compliance_checks.append({
                    "check": "Compliance Hard Stop",
                    "status": "PASSED",
                })

            # Check classification alignment
            if classification == "Rejected" and approval_decision.get("risk_score", 0) < 70:
                compliance_checks.append({
                    "check": "Decision Consistency",
                    "status": "WARNING",
                    "reason": "Rejection classification with low risk score",
                })
            else:
                compliance_checks.append({
                    "check": "Decision Consistency",
                    "status": "PASSED",
                })

            # Check required fields
            required_fields = ["case_id", "classification", "risk_score", "confidence_level"]
            missing_fields = [f for f in required_fields if f not in approval_decision]

            if missing_fields:
                compliance_checks.append({
                    "check": "Required Fields",
                    "status": "FAILED",
                    "reason": f"Missing fields: {', '.join(missing_fields)}",
                })
                all_passed = False
            else:
                compliance_checks.append({
                    "check": "Required Fields",
                    "status": "PASSED",
                })

            return {
                "case_id": case_id,
                "is_compliant": all_passed,
                "compliance_checks": compliance_checks,
                "verification_timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error verifying compliance: {str(e)}")
            raise

    def log_decision(
        self, approval_decision: Dict[str, Any], action: str
    ) -> Dict[str, Any]:
        """Create audit trail for decision."""
        try:
            case_id = approval_decision.get("case_id")

            audit_entry = {
                "case_id": case_id,
                "classification": approval_decision.get("classification"),
                "risk_score": approval_decision.get("risk_score"),
                "confidence_level": approval_decision.get("confidence_level"),
                "action_taken": action,
                "timestamp": datetime.utcnow().isoformat(),
                "applicant_id": approval_decision.get("applicant_info", {}).get(
                    "applicant_id"
                ),
            }

            # Store in registry
            if case_id not in self.case_registry:
                self.case_registry[case_id] = {
                    "case_id": case_id,
                    "created_at": datetime.utcnow().isoformat(),
                    "audit_trail": [],
                }

            self.case_registry[case_id]["audit_trail"].append(audit_entry)

            logger.info(f"Decision logged for case {case_id}: {action}")
            return {
                "case_id": case_id,
                "audit_entry": audit_entry,
                "logging_timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error logging decision: {str(e)}")
            raise

    def trigger_notification(
        self, approval_decision: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Send notification based on decision."""
        try:
            classification = approval_decision.get("classification")
            case_id = approval_decision.get("case_id")

            notification_type = ""
            notification_message = ""
            recipient = "applicant"

            if classification == "Approved":
                notification_type = "SUCCESS"
                notification_message = (
                    f"Congratulations! Your loan application (Case: {case_id}) "
                    "has been APPROVED. You will receive additional details shortly."
                )
            elif classification == "Requires Manual Review":
                notification_type = "PENDING"
                notification_message = (
                    f"Your loan application (Case: {case_id}) requires manual review. "
                    "Our loan officer will contact you within 2-3 business days."
                )
                recipient = ["applicant", "loan_officer"]
            else:  # Rejected
                notification_type = "REJECTION"
                notification_message = (
                    f"We regret to inform you that your loan application (Case: {case_id}) "
                    "has been REJECTED. Please contact our support team for more information."
                )

            return {
                "case_id": case_id,
                "notification_sent": True,
                "notification_type": notification_type,
                "message": notification_message,
                "recipient": recipient,
                "sent_at": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error triggering notification: {str(e)}")
            return {
                "case_id": approval_decision.get("case_id"),
                "notification_sent": False,
                "error": str(e),
            }

    def get_case_status(self, case_id: str) -> Dict[str, Any]:
        """Retrieve case status and history."""
        try:
            if case_id in self.case_registry:
                case = self.case_registry[case_id]
                return {
                    "case_id": case_id,
                    "found": True,
                    "created_at": case.get("created_at"),
                    "audit_trail_count": len(case.get("audit_trail", [])),
                    "latest_action": (
                        case.get("audit_trail", [{}])[-1].get("action_taken")
                        if case.get("audit_trail")
                        else None
                    ),
                    "full_audit_trail": case.get("audit_trail", []),
                    "retrieved_at": datetime.utcnow().isoformat(),
                }
            else:
                return {
                    "case_id": case_id,
                    "found": False,
                    "message": f"Case {case_id} not found in registry",
                    "retrieved_at": datetime.utcnow().isoformat(),
                }
        except Exception as e:
            logger.error(f"Error retrieving case status: {str(e)}")
            raise


# Tool definitions for MCP exposure
async def verify_compliance_tool(approval_decision: str) -> str:
    """MCP Tool: Verify compliance"""
    try:
        agent = NotificationSystemAgent()
        result = agent.verify_compliance(json.loads(approval_decision))
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


async def log_decision_tool(approval_decision: str, action: str) -> str:
    """MCP Tool: Log decision"""
    try:
        agent = NotificationSystemAgent()
        result = agent.log_decision(json.loads(approval_decision), action)
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


async def trigger_notification_tool(approval_decision: str) -> str:
    """MCP Tool: Trigger notification"""
    try:
        agent = NotificationSystemAgent()
        result = agent.trigger_notification(json.loads(approval_decision))
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


async def get_case_status_tool(case_id: str) -> str:
    """MCP Tool: Get case status"""
    try:
        agent = NotificationSystemAgent()
        result = agent.get_case_status(case_id)
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})
