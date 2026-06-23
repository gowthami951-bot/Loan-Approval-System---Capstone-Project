# System Architecture - Multi-Agent Loan Approval System

## Executive Summary

A distributed microservices-based multi-agent AI system that automates loan approval decisions through specialized, collaborating agents orchestrated by LangGraph and powered by Claude Sonnet 4.6.

## Core Architecture Principles

1. **Separation of Concerns** - Each agent has a single, well-defined responsibility
2. **Modularity** - Agents operate independently and can be scaled separately
3. **Explainability** - Every decision includes detailed reasoning
4. **Compliance-First** - Hard regulatory stops before any approval
5. **Auditability** - Complete decision trail for regulatory compliance

## Detailed Architecture

### Layer 1: Presentation Layer

**Component**: Streamlit Chatbot UI (`ui/streamlit_app.py`)

**Responsibilities**:
- Collect loan application data from users
- Display decision results with visual indicators
- Provide case status lookup
- Show system statistics and health

**Key Features**:
- Form validation on client-side
- Real-time processing status indicators
- Responsive design with tabs
- API error handling with user-friendly messages

### Layer 2: Microservice Layer

**Component**: FastAPI Application (`src/main.py`)

**Endpoints**:
- `POST /api/loan-application` - Submit new application
- `GET /api/application-status/{case_id}` - Check status
- `GET /api/applications/statistics` - View statistics
- `GET /api/health` - Health check
- `GET /docs` - Interactive API documentation

**Features**:
- Request/response validation via Pydantic
- CORS middleware for cross-origin requests
- Comprehensive error handling
- Logging for all operations
- Case storage for status retrieval

### Layer 3: Orchestration Layer

**Component**: LangGraph Orchestrator (`src/orchestrator.py`)

**Workflow**:
```
1. Validate Input Data
   ↓
2. Parallel Execution:
   ├─ Applicant Profile Analysis
   └─ Risk Analysis
   ↓
3. Compliance Check
   ↓
4. Decision Synthesis
   ↓
5. Notification & Logging
   ↓
6. Return Result
```

**State Machine**:
```
OrchestratorState
├── loan_application (input)
├── applicant_analysis (step 2a)
├── risk_analysis (step 2b)
├── approval_decision (step 4)
├── compliance_action (step 5)
├── errors (accumulated)
└── timestamps (tracking)
```

### Layer 4: Agent Layer

#### Agent 1: ApplicantDB (src/mcp_servers/applicant_db.py)

**Responsibility**: Analyze applicant profile and creditworthiness

**Inputs**:
```json
{
  "applicant_info": {
    "applicant_id": string,
    "age": int (18-100),
    "income": float (> 0),
    "employment_type": string,
    "years_employed": int,
    "location": string
  },
  "credit_history": {
    "credit_score": int (300-850),
    "credit_history_length_years": int,
    "payment_history_summary": string,
    "delinquencies_count": int
  }
}
```

**Tools/Functions**:
1. `get_applicant_profile()`
   - Calculates income stability score (0-100)
   - Assesses employment risk (low/medium/high)
   - Generates credit history summary
   - Identifies data completeness issues

2. `validate_applicant_data()`
   - Validates input format and ranges
   - Returns validation status and errors

3. `analyze_employment_stability()`
   - Scores based on employment type and tenure
   - Determines risk level

**Scoring Algorithm**:
```
Base Score (by tenure):
  ≥5 years: 85
  2-4 years: 60
  <2 years: 30

Employment Factor:
  employed: 1.0x
  self-employed: 0.9x
  retired: 0.85x
  student: 0.3x
  unemployed: 0.0x

Final = Base × Factor (clamped 0-100)
```

#### Agent 2: RiskRulesDB (src/mcp_servers/risk_rules.py)

**Responsibility**: Financial risk assessment and compliance verification

**Tools/Functions**:

1. `calculate_dti_ratio()`
   - Monthly income = annual_income / 12
   - Monthly new payment = loan payment
   - Monthly existing = liabilities / 12
   - DTI = (monthly_new + existing) / income × 100

2. `assess_credit_risk()`
   - Maps credit score to risk level:
     - 750-850: Excellent (low risk)
     - 700-749: Very Good (low risk)
     - 650-699: Good (medium risk)
     - 550-649: Fair (medium risk)
     - 300-549: Poor (high risk)

3. `analyze_loan_amount_risk()`
   - Loan-to-Income Ratio:
     - >10: Critical
     - >5: High
     - >3: Medium
     - ≤3: Low

4. `detect_anomalies()`
   - Extremely high loan-to-income
   - Payment delinquencies
   - Short credit history
   - High liabilities ratio

5. `apply_compliance_rules()`
   - Hard stops:
     - Age < 18 → Fail
     - Credit < 300 → Fail
     - Unemployed → Fail
     - DTI > limit → Review

#### Agent 3: DecisionSynthesis (src/mcp_servers/decision_synthesis.py)

**Responsibility**: Aggregate analyses and make final decision

**Risk Score Calculation**:
```
Base: 50
- Income Stability: -30 × (1 - score/100)
- Credit Risk: 5-25 (by level)
- DTI Impact: 5-20 (by ratio)
- Loan Risk: 0-15 (by level)
- Anomalies: +5 per item
- Clamped: 0-100
```

**Decision Logic**:
```
if risk_score < 35:
  → Approved (standard terms)
elif risk_score < 50:
  → Approved (enhanced monitoring)
elif risk_score < 70:
  → Requires Manual Review
else:
  → Rejected
```

**Output**:
- Case ID: Generated unique identifier
- Classification: Approved/Rejected/Review
- Risk Score: 0-100 numeric value
- Confidence Level: 0-1 probability
- Key Factors: List of decision drivers
- Explanation: Natural language reasoning

#### Agent 4: NotificationSystem (src/mcp_servers/notification_system.py)

**Responsibility**: Compliance verification, audit logging, notifications

**Tools/Functions**:

1. `verify_compliance()`
   - Checks for hard stops
   - Validates decision consistency
   - Verifies all required fields

2. `log_decision()`
   - Creates audit trail entry
   - Records decision details
   - Timestamps all actions

3. `trigger_notification()`
   - Generates appropriate message
   - Determines recipients
   - Logs notification attempt

4. `get_case_status()`
   - Retrieves case history
   - Returns audit trail
   - Shows decision timeline

### Layer 5: Communication Layer (MCP)

Each agent is implemented as an MCP server with standardized tool interfaces:

```
Agent → MCP Server → Tool Registry → JSON Responses
```

**Communication Pattern**:
1. Orchestrator calls MCP tool
2. Tool validates inputs
3. Agent processes request
4. Results returned as JSON
5. Orchestrator updates state

## Data Models

### Core Models (src/models/schemas.py)

```python
ApplicantInfo
├── applicant_id: string
├── age: int
├── income: float
├── employment_type: string
├── years_employed: int
└── location: string

CreditHistory
├── credit_score: int
├── credit_history_length_years: int
├── payment_history_summary: string
└── delinquencies_count: int

LoanRequest
├── loan_amount: float
├── loan_tenure_months: int
└── loan_purpose: string

LoanApplication
├── applicant_info: ApplicantInfo
├── credit_history: CreditHistory
├── loan_request: LoanRequest
├── existing_liabilities: float
└── application_timestamp: datetime

ApplicantAnalysis
├── income_stability_score: float (0-100)
├── employment_risk: string (low/medium/high)
├── credit_history_summary: string
└── application_completeness_flags: list[string]

RiskAnalysis
├── dti_ratio: float
├── credit_score_risk_level: string
├── loan_amount_risk: string
├── anomalies_detected: list[string]
├── risk_reasoning: string
├── compliance_hard_stop: bool
└── compliance_reason: string | null

ApprovalDecision
├── case_id: string
├── classification: string (Approved/Rejected/Review)
├── risk_score: float (0-100)
├── confidence_level: float (0-1)
├── key_decision_factors: list[string]
├── explanation: string
├── applicant_analysis: ApplicantAnalysis
└── risk_analysis: RiskAnalysis

ComplianceAction
├── case_id: string
├── action_taken: string
├── notification_sent: bool
├── notification_type: string
├── audit_log: dict
└── summary: string

OrchestratorState
├── loan_application: LoanApplication
├── applicant_analysis: ApplicantAnalysis | null
├── risk_analysis: RiskAnalysis | null
├── approval_decision: ApprovalDecision | null
├── compliance_action: ComplianceAction | null
├── errors: list[string]
├── started_at: datetime
└── completed_at: datetime | null
```

## Configuration

### Decision Thresholds (src/config/thresholds.py)

```python
DECISION_THRESHOLDS = {
    "auto_approve_favorable": (0, 35),
    "auto_approve_monitored": (35, 50),
    "manual_review": (50, 70),
    "reject": (70, 100),
}

COMPLIANCE_RULES = {
    "min_age": 18,
    "min_credit_score": 300,
    "max_dti_ratio": 43,
    ...
}

DTI_LIMITS = {
    "home": 43,
    "auto": 40,
    "education": 40,
    "debt_consolidation": 35,
    "personal": 35,
}
```

## Workflow Execution

### Parallel Execution

The orchestrator runs independent agents in parallel:

```
┌─────────────────────┐
│ Validate Input      │
└──────────┬──────────┘
           │
    ┌──────┴──────┐
    │             │
┌───▼────┐   ┌───▼────┐
│Applicant   Risk
│Analysis   Analysis
└───┬────┘   └───┬────┘
    │             │
    └──────┬──────┘
           │
    ┌──────▼──────┐
    │Compliance   │
    │Check        │
    └──────┬──────┘
           │
    ┌──────▼──────┐
    │Synthesize   │
    │Decision     │
    └──────┬──────┘
           │
    ┌──────▼──────┐
    │Notify &     │
    │Log          │
    └──────┬──────┘
           │
        Result
```

## Performance Characteristics

| Metric | Value | Notes |
|--------|-------|-------|
| Latency | 2-4s | Per application, parallel execution |
| Throughput | 15-25/min | Per instance, sequential processing |
| Cost | $0.05-0.15 | Per application (Claude Sonnet) |
| Accuracy | >95% | Rule consistency |
| Uptime | 99.9% | With proper deployment |

## Error Handling

```
Input Validation
  ↓ (error)
  → Add to state.errors → Return to user

MCP Agent Call
  ↓ (error)
  → Log error → Add to state.errors → Continue/Fail

Decision Synthesis
  ↓ (error)
  → Return to user with partial results

Notification
  ↓ (error)
  → Log but don't fail workflow
```

## Security Considerations

1. **Input Validation**: All external inputs validated with Pydantic
2. **Type Safety**: Strong typing prevents injection attacks
3. **Audit Trail**: All decisions logged for regulatory compliance
4. **No Sensitive Data**: No passwords or secrets in logs
5. **CORS Protection**: API restricted to configured origins
6. **Error Messages**: Generic messages to external users, detailed internal logs

## Deployment Considerations

### Horizontal Scaling

Each component can scale independently:
- FastAPI instances: Add load balancer
- Agents: Can run as separate services
- Database: For persistent case storage

### Monitoring

Required metrics:
- API response time
- Agent execution time
- Error rates
- Case throughput
- Decision distribution

### Database Integration

For production, replace in-memory storage with:
- PostgreSQL for case persistence
- Redis for caching results
- Elasticsearch for audit logs

## Future Enhancements

1. **Model Training**: Custom ML models for risk scoring
2. **Real-time Monitoring**: Dashboard for decision metrics
3. **A/B Testing**: Compare decision algorithms
4. **Feedback Loop**: Improve models with real outcomes
5. **Multi-language**: Support multiple loan products
6. **Integration**: Connect to external credit bureaus
