# Quick Start Guide

Get the Loan Approval System running in 5 minutes!

## 1. Install Dependencies (1 min)

```bash
cd "Capstone Project"
pip install -r requirements.txt
```

## 2. Configure Environment (30 seconds)

```bash
cp .env.example .env
```

Edit `.env` and add your Anthropic API key:
```bash
ANTHROPIC_API_KEY=your_key_here
```

## 3. Start FastAPI Backend (30 seconds)

```bash
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## 4. Start Streamlit UI (30 seconds, in another terminal)

```bash
cd "Capstone Project"
streamlit run ui/streamlit_app.py
```

Streamlit UI opens at: `http://localhost:8501`

## 5. Test the System (2 minutes)

### Via Streamlit UI
1. Go to `http://localhost:8501`
2. Fill in the form with:
   - **Applicant ID**: APP001
   - **Age**: 35
   - **Income**: $75,000
   - **Employment**: employed
   - **Years Employed**: 5
   - **Location**: California
   - **Credit Score**: 720
   - **Credit History**: 10 years
   - **Payment History**: good
   - **Delinquencies**: 0
   - **Loan Amount**: $250,000
   - **Loan Tenure**: 360 months
   - **Loan Purpose**: home
   - **Existing Liabilities**: $50,000
3. Click "Submit Application"
4. View instant decision!

### Via cURL (Terminal)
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

### Via Python Script
```python
from src.models import LoanApplication, ApplicantInfo, CreditHistory, LoanRequest
from src.orchestrator import get_orchestrator

app = LoanApplication(
    applicant_info=ApplicantInfo(
        applicant_id="APP001", age=35, income=75000,
        employment_type="employed", years_employed=5, location="California"
    ),
    credit_history=CreditHistory(
        credit_score=720, credit_history_length_years=10,
        payment_history_summary="good", delinquencies_count=0
    ),
    loan_request=LoanRequest(
        loan_amount=250000, loan_tenure_months=360, loan_purpose="home"
    ),
    existing_liabilities=50000
)

orchestrator = get_orchestrator()
state = orchestrator.execute(app)

print(f"Decision: {state.approval_decision.classification}")
print(f"Risk Score: {state.approval_decision.risk_score:.1f}")
print(f"Explanation:\n{state.approval_decision.explanation}")
```

## Test Different Scenarios

### Scenario 1: Low Risk (High Approval)
```json
{
  "applicant_info": {
    "applicant_id": "LOWRISK001",
    "age": 45,
    "income": 150000,
    "employment_type": "employed",
    "years_employed": 15,
    "location": "New York"
  },
  "credit_history": {
    "credit_score": 800,
    "credit_history_length_years": 20,
    "payment_history_summary": "excellent",
    "delinquencies_count": 0
  },
  "loan_request": {
    "loan_amount": 300000,
    "loan_tenure_months": 360,
    "loan_purpose": "home"
  },
  "existing_liabilities": 20000
}
```

### Scenario 2: High Risk (Likely Rejection)
```json
{
  "applicant_info": {
    "applicant_id": "HIGHRISK001",
    "age": 28,
    "income": 35000,
    "employment_type": "student",
    "years_employed": 0,
    "location": "Texas"
  },
  "credit_history": {
    "credit_score": 420,
    "credit_history_length_years": 2,
    "payment_history_summary": "poor",
    "delinquencies_count": 3
  },
  "loan_request": {
    "loan_amount": 500000,
    "loan_tenure_months": 360,
    "loan_purpose": "home"
  },
  "existing_liabilities": 100000
}
```

### Scenario 3: Manual Review (Mid-Range Risk)
```json
{
  "applicant_info": {
    "applicant_id": "REVIEW001",
    "age": 32,
    "income": 60000,
    "employment_type": "self-employed",
    "years_employed": 3,
    "location": "Florida"
  },
  "credit_history": {
    "credit_score": 650,
    "credit_history_length_years": 7,
    "payment_history_summary": "fair",
    "delinquencies_count": 1
  },
  "loan_request": {
    "loan_amount": 300000,
    "loan_tenure_months": 360,
    "loan_purpose": "home"
  },
  "existing_liabilities": 80000
}
```

## API Endpoints Quick Reference

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/loan-application` | Submit application |
| GET | `/api/application-status/{case_id}` | Check status |
| GET | `/api/applications/statistics` | View stats |
| GET | `/api/health` | Health check |
| GET | `/docs` | Swagger UI |
| GET | `/redoc` | ReDoc documentation |

## Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/test_models.py -v
```

## Project Structure

```
src/
├── models/schemas.py       ← Data models
├── config/thresholds.py    ← Decision rules
├── mcp_servers/            ← 4 Agent implementations
├── orchestrator.py         ← Workflow engine
└── main.py                 ← FastAPI app

ui/
└── streamlit_app.py        ← Chatbot UI

tests/
├── test_models.py
├── test_mcp_servers.py
└── test_orchestrator.py
```

## Troubleshooting

**"Connection refused" on Streamlit**
- Ensure FastAPI is running on port 8000
- Check `API_URL` in `ui/streamlit_app.py`

**"API key not found" error**
- Add `ANTHROPIC_API_KEY` to `.env`
- Verify key is valid at Anthropic console

**"Port already in use"**
- FastAPI: `python -m uvicorn src.main:app --port 8001`
- Streamlit: `streamlit run ui/streamlit_app.py --server.port 8502`

**Slow processing**
- First API call includes model loading (~2-3s)
- Subsequent calls should be faster
- Check internet connection for Claude API

## Next Steps

1. **Read Full Documentation**:
   - [README.md](README.md) - Complete overview
   - [ARCHITECTURE.md](ARCHITECTURE.md) - Technical details
   - [API_DOCS.md](API_DOCS.md) - API reference

2. **Customize**:
   - Edit `src/config/thresholds.py` for decision rules
   - Modify prompts in agent files
   - Adjust risk scoring algorithm

3. **Deploy**:
   - Use Docker for containerization
   - Deploy to cloud (AWS, GCP, Azure)
   - Set up database persistence
   - Add authentication/authorization

4. **Extend**:
   - Add more agents for additional analysis
   - Integrate with external data sources
   - Implement real-time monitoring
   - Add feedback loop for model improvement

## Key Features to Try

- ✅ **Instant Decisions**: Get approval/rejection in seconds
- ✅ **Detailed Explanations**: Understand why decision was made
- ✅ **Case Tracking**: Look up decisions by case ID
- ✅ **Statistics**: View approval rates and trends
- ✅ **Multi-Agent**: Watch independent agents collaborate
- ✅ **Compliance**: See hard stops in action

## Support

- Check logs for error details: `tail -f streamlit_logs.txt`
- Review test files for usage examples
- Check API documentation for endpoint details

---

**Ready?** Start FastAPI first, then Streamlit, and submit your first application! 🚀
