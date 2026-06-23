# API Documentation - Loan Approval System

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, no authentication is required. In production, add API key authentication.

## Response Format

All responses are JSON with the following standard structure:

**Success**:
```json
{
  "data": { ... },
  "status": "success",
  "timestamp": "2024-06-23T12:05:30.123456"
}
```

**Error**:
```json
{
  "detail": "Error message",
  "status_code": 400
}
```

## Endpoints

### 1. Submit Loan Application

**Endpoint**: `POST /api/loan-application`

**Description**: Submit a new loan application for evaluation

**Request Body**:
```json
{
  "applicant_info": {
    "applicant_id": "string (required)",
    "age": "integer (18-100, required)",
    "income": "number (> 0, required)",
    "employment_type": "string (required)",
    "years_employed": "integer (≥ 0, required)",
    "location": "string (required)"
  },
  "credit_history": {
    "credit_score": "integer (300-850, required)",
    "credit_history_length_years": "integer (≥ 0, required)",
    "payment_history_summary": "string (required)",
    "delinquencies_count": "integer (≥ 0, required)"
  },
  "loan_request": {
    "loan_amount": "number (> 0, required)",
    "loan_tenure_months": "integer (1-360, required)",
    "loan_purpose": "string (required)"
  },
  "existing_liabilities": "number (≥ 0, required)"
}
```

**Loan Purpose Enum**:
- `home`
- `auto`
- `education`
- `debt_consolidation`
- `personal`

**Employment Type Enum**:
- `employed`
- `self-employed`
- `retired`
- `student`
- `unemployed`

**Response**: `200 OK`
```json
{
  "case_id": "CASE-20240623120530-ABC123D",
  "classification": "Approved",
  "risk_score": 35.2,
  "confidence_level": 0.95,
  "key_decision_factors": [
    "Low risk profile",
    "Good credit history",
    "Stable income"
  ],
  "explanation": "Application approved based on strong financial profile...",
  "decision_timestamp": "2024-06-23T12:05:35.123456",
  "applicant_analysis": {
    "income_stability_score": 85.0,
    "employment_risk": "low",
    "credit_history_summary": "Excellent credit score of 720",
    "application_completeness_flags": []
  },
  "risk_analysis": {
    "dti_ratio": 25.0,
    "credit_score_risk_level": "low",
    "loan_amount_risk": "low",
    "anomalies_detected": [],
    "risk_reasoning": "Low risk across all dimensions",
    "compliance_hard_stop": false,
    "compliance_reason": null
  }
}
```

**Error Response**: `400 Bad Request`
```json
{
  "detail": "Application processing failed: Age below minimum requirement (18)"
}
```

**Example cURL**:
```bash
curl -X POST http://localhost:8000/api/loan-application \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_info": {
      "applicant_id": "APP001",
      "age": 35,
      "income": 75000,
      "employment_type": "employed",
      "years_employed": 5,
      "location": "California"
    },
    "credit_history": {
      "credit_score": 720,
      "credit_history_length_years": 10,
      "payment_history_summary": "good",
      "delinquencies_count": 0
    },
    "loan_request": {
      "loan_amount": 250000,
      "loan_tenure_months": 360,
      "loan_purpose": "home"
    },
    "existing_liabilities": 50000
  }'
```

### 2. Get Application Status

**Endpoint**: `GET /api/application-status/{case_id}`

**Description**: Retrieve the decision and details for a previously submitted application

**Parameters**:
- `case_id` (path, required): The case ID returned from application submission

**Response**: `200 OK`
```json
{
  "case_id": "CASE-20240623120530-ABC123D",
  "classification": "Approved",
  "risk_score": 35.2,
  "confidence_level": 0.95,
  "key_decision_factors": [...],
  "explanation": "...",
  "decision_timestamp": "2024-06-23T12:05:35.123456"
}
```

**Error Response**: `404 Not Found`
```json
{
  "detail": "Case CASE-INVALID-ID not found"
}
```

**Example cURL**:
```bash
curl -X GET http://localhost:8000/api/application-status/CASE-20240623120530-ABC123D
```

### 3. Get Application Statistics

**Endpoint**: `GET /api/applications/statistics`

**Description**: Get aggregate statistics on processed applications

**Response**: `200 OK`
```json
{
  "total_applications": 100,
  "approved": 70,
  "rejected": 15,
  "manual_review": 15,
  "approval_rate": 70.0,
  "rejection_rate": 15.0,
  "manual_review_rate": 15.0
}
```

**Example cURL**:
```bash
curl -X GET http://localhost:8000/api/applications/statistics
```

### 4. Health Check

**Endpoint**: `GET /api/health`

**Description**: Check API availability and status

**Response**: `200 OK`
```json
{
  "status": "healthy",
  "service": "Loan Approval System",
  "timestamp": "2024-06-23T12:05:30.123456"
}
```

**Example cURL**:
```bash
curl -X GET http://localhost:8000/api/health
```

### 5. API Information

**Endpoint**: `GET /api/docs-info`

**Description**: Get API metadata and endpoint information

**Response**: `200 OK`
```json
{
  "title": "Loan Approval System API",
  "description": "Multi-Agent Agentic AI System for Automated Loan Approval",
  "version": "1.0.0",
  "endpoints": {
    "health": "/api/health",
    "submit_application": "POST /api/loan-application",
    "get_status": "GET /api/application-status/{case_id}",
    "statistics": "GET /api/applications/statistics",
    "swagger_ui": "/docs",
    "redoc": "/redoc"
  }
}
```

## Decision Classifications

### Approved
- **Risk Score**: 0-50
- **Meaning**: Application meets all approval criteria
- **Action**: Loan can be processed immediately
- **Terms**: 
  - Score 0-35: Standard terms
  - Score 35-50: Enhanced monitoring recommended

### Requires Manual Review
- **Risk Score**: 50-70
- **Meaning**: Application needs expert evaluation
- **Action**: Escalated to loan officer
- **Timeframe**: 2-3 business days

### Rejected
- **Risk Score**: 70-100
- **Meaning**: Application does not meet approval criteria
- **Action**: Applicant notified with reasons
- **Reasons**: High risk, compliance violation, or insufficient income

## Error Codes

| Status | Description | Cause |
|--------|-------------|-------|
| 200 | OK | Request successful |
| 400 | Bad Request | Invalid input data or validation failed |
| 404 | Not Found | Case ID not found |
| 500 | Internal Error | Server error during processing |

## Rate Limiting

No rate limiting currently implemented. In production, add:
- 100 requests per minute per IP
- 1000 requests per hour per API key

## Caching

Responses are not cached. In production, implement:
- Cache application lookups by case_id
- Cache statistics for 5 minutes
- Cache health checks for 1 minute

## Testing with Postman

**Import Collection**:
```json
{
  "info": {
    "name": "Loan Approval API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Submit Application",
      "request": {
        "method": "POST",
        "header": [{"key": "Content-Type", "value": "application/json"}],
        "url": {"raw": "http://localhost:8000/api/loan-application"}
      }
    },
    {
      "name": "Get Status",
      "request": {
        "method": "GET",
        "url": {"raw": "http://localhost:8000/api/application-status/CASE-ID"}
      }
    }
  ]
}
```

## Python Client Example

```python
import requests
import json

BASE_URL = "http://localhost:8000/api"

# Submit application
application = {
    "applicant_info": {...},
    "credit_history": {...},
    "loan_request": {...},
    "existing_liabilities": 50000
}

response = requests.post(
    f"{BASE_URL}/loan-application",
    json=application
)

if response.status_code == 200:
    decision = response.json()
    case_id = decision["case_id"]
    print(f"Decision: {decision['classification']}")
    
    # Check status later
    status = requests.get(f"{BASE_URL}/application-status/{case_id}")
    print(status.json())
```

## JavaScript/Node.js Client Example

```javascript
const baseUrl = "http://localhost:8000/api";

// Submit application
async function submitApplication(application) {
  const response = await fetch(`${baseUrl}/loan-application`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(application)
  });
  
  if (response.ok) {
    return await response.json();
  }
  throw new Error(`Error: ${response.status}`);
}

// Get status
async function getStatus(caseId) {
  const response = await fetch(`${baseUrl}/application-status/${caseId}`);
  if (response.ok) {
    return await response.json();
  }
  throw new Error(`Case not found: ${caseId}`);
}
```

## Swagger UI

Interactive API documentation available at:
```
http://localhost:8000/docs
```

ReDoc documentation available at:
```
http://localhost:8000/redoc
```

## Best Practices

1. **Always validate input** before submitting
2. **Store case_id** for future reference
3. **Handle timeouts** (set timeout to 10+ seconds)
4. **Implement retry logic** for failed requests
5. **Log all responses** for audit trail
6. **Use HTTPS** in production
7. **Implement API key authentication** in production
8. **Set up rate limiting** in production
