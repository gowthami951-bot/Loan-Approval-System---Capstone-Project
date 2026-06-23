"""Decision thresholds and compliance rules for loan approval."""

DECISION_THRESHOLDS = {
    "auto_approve_favorable": (0, 35),
    "auto_approve_monitored": (35, 50),
    "manual_review": (50, 70),
    "reject": (70, 100),
}

COMPLIANCE_RULES = {
    "min_age": 18,
    "max_age": 100,
    "min_credit_score": 300,
    "max_credit_score": 850,
    "min_credit_history_years": 1,
    "max_dti_ratio": 43,
    "max_dti_ratio_if_excellent_credit": 50,
}

INCOME_STABILITY_RULES = {
    "high_stability": {"score": 85, "years_employed_min": 5, "employment_types": ["employed", "self-employed"]},
    "medium_stability": {"score": 60, "years_employed_min": 2, "employment_types": ["employed", "self-employed", "retired"]},
    "low_stability": {"score": 30, "years_employed_min": 0, "employment_types": ["student", "unemployed"]},
}

DTI_LIMITS = {
    "home": 43,
    "auto": 40,
    "education": 40,
    "debt_consolidation": 35,
    "personal": 35,
}

RISK_FACTORS = {
    "delinquencies": {"per_delinquency": 10, "max_impact": 30},
    "high_dti": {"threshold": 36, "impact": 15},
    "very_high_dti": {"threshold": 43, "impact": 25},
    "low_credit_score": {"threshold": 500, "impact": 20},
    "short_credit_history": {"years": 2, "impact": 15},
    "high_liabilities_ratio": {"ratio": 5, "impact": 20},
    "unemployed": {"impact": 40},
}

CREDIT_SCORE_RISK_MAPPING = {
    "excellent": {"range": (750, 850), "risk": "low", "score_contribution": 5},
    "very_good": {"range": (700, 749), "risk": "low", "score_contribution": 15},
    "good": {"range": (650, 699), "risk": "medium", "score_contribution": 35},
    "fair": {"range": (550, 649), "risk": "medium", "score_contribution": 55},
    "poor": {"range": (300, 549), "risk": "high", "score_contribution": 75},
}

EMPLOYMENT_RISK_MAPPING = {
    "employed": {"risk_score": 10, "stability": "high"},
    "self-employed": {"risk_score": 20, "stability": "medium"},
    "retired": {"risk_score": 25, "stability": "medium"},
    "student": {"risk_score": 50, "stability": "low"},
    "unemployed": {"risk_score": 100, "stability": "very_low"},
}

ANOMALY_DETECTION_RULES = {
    "extremely_high_loan_to_income": {"ratio": 10, "severity": "critical"},
    "recent_delinquency": {"days": 180, "severity": "high"},
    "frequent_inquiries": {"count": 5, "days": 90, "severity": "medium"},
    "max_debt_accounts": {"count": 15, "severity": "medium"},
}
