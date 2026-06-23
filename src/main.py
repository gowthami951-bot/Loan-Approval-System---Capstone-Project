"""FastAPI microservice for loan approval system."""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import logging

from src.models import LoanApplication, OrchestratorState, ApprovalDecision
from src.orchestrator import get_orchestrator
from src.utils import setup_logging

logger = setup_logging(__name__)

app = FastAPI(
    title="Loan Approval System API",
    description="Multi-Agent Agentic AI System for Automated Loan Approval",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global case storage (in production, use database)
case_storage = {}


@app.on_event("startup")
async def startup_event():
    """Startup event handler."""
    logger.info("Loan Approval API starting up...")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler."""
    logger.info("Loan Approval API shutting down...")


@app.get("/api/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Loan Approval System",
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.post(
    "/api/loan-application",
    response_model=ApprovalDecision,
    tags=["Applications"],
    status_code=status.HTTP_200_OK,
)
async def submit_loan_application(application: LoanApplication):
    """
    Submit a loan application for evaluation.

    This endpoint receives loan application data and processes it through
    the multi-agent orchestration system to produce an approval decision.

    Returns:
        ApprovalDecision: The decision with classification, risk score, and explanation
    """
    try:
        logger.info(
            f"Received loan application from {application.applicant_info.applicant_id}"
        )

        orchestrator = get_orchestrator()
        state = orchestrator.execute(application)

        if state.errors:
            logger.error(f"Workflow completed with errors: {state.errors}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Application processing failed: {'; '.join(state.errors)}",
            )

        if state.approval_decision is None:
            logger.error("No decision generated")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate decision",
            )

        # Store case for future retrieval
        case_storage[state.approval_decision.case_id] = state

        logger.info(
            f"Application processed. Decision: {state.approval_decision.classification} "
            f"(Case ID: {state.approval_decision.case_id})"
        )

        return state.approval_decision

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing application: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@app.get(
    "/api/application-status/{case_id}",
    response_model=ApprovalDecision,
    tags=["Applications"],
)
async def get_application_status(case_id: str):
    """
    Retrieve the status and decision for a previously submitted application.

    Args:
        case_id: The unique case identifier returned from application submission

    Returns:
        ApprovalDecision: The stored decision with all details
    """
    try:
        if case_id not in case_storage:
            logger.warning(f"Case {case_id} not found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Case {case_id} not found",
            )

        state = case_storage[case_id]
        logger.info(f"Retrieved status for case {case_id}")
        return state.approval_decision

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving case status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving case status",
        )


@app.get(
    "/api/applications/statistics",
    tags=["Analytics"],
)
async def get_statistics():
    """
    Get statistics on processed applications.

    Returns:
        Dictionary with statistics on approvals, rejections, and manual reviews
    """
    try:
        if not case_storage:
            return {
                "total_applications": 0,
                "approved": 0,
                "rejected": 0,
                "manual_review": 0,
                "approval_rate": 0.0,
            }

        total = len(case_storage)
        approved = sum(
            1
            for state in case_storage.values()
            if state.approval_decision.classification == "Approved"
        )
        rejected = sum(
            1
            for state in case_storage.values()
            if state.approval_decision.classification == "Rejected"
        )
        manual_review = total - approved - rejected

        return {
            "total_applications": total,
            "approved": approved,
            "rejected": rejected,
            "manual_review": manual_review,
            "approval_rate": (approved / total * 100) if total > 0 else 0.0,
            "rejection_rate": (rejected / total * 100) if total > 0 else 0.0,
            "manual_review_rate": (manual_review / total * 100) if total > 0 else 0.0,
        }

    except Exception as e:
        logger.error(f"Error calculating statistics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error calculating statistics",
        )


@app.get("/api/docs-info", tags=["Documentation"])
async def get_api_info():
    """Get API information and usage details."""
    return {
        "title": app.title,
        "description": app.description,
        "version": app.version,
        "endpoints": {
            "health": "/api/health",
            "submit_application": "POST /api/loan-application",
            "get_status": "GET /api/application-status/{case_id}",
            "statistics": "GET /api/applications/statistics",
            "swagger_ui": "/docs",
            "redoc": "/redoc",
        },
    }


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return {
        "detail": "Internal server error",
        "timestamp": datetime.utcnow().isoformat(),
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
