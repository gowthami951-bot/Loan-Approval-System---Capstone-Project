"""Streamlit chatbot UI for loan approval system."""

import streamlit as st
import requests
import json
from datetime import datetime
from typing import Dict, Any

# Page configuration
st.set_page_config(
    page_title="Loan Approval System",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# API Configuration
API_URL = "http://localhost:8000/api"
HEALTH_CHECK_URL = f"{API_URL}/health"

# Custom CSS
st.markdown(
    """
    <style>
    .stMetric { background-color: #f0f2f6; padding: 10px; border-radius: 5px; }
    .approval { color: #2ecc71; font-weight: bold; }
    .rejection { color: #e74c3c; font-weight: bold; }
    .review { color: #f39c12; font-weight: bold; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Title
st.title("💰 Loan Approval System")
st.markdown("### Multi-Agent AI-Powered Loan Application Evaluation")

# Sidebar - Application History & Info
with st.sidebar:
    st.header("📋 System Info")

    # Check API health
    try:
        health_response = requests.get(HEALTH_CHECK_URL, timeout=2)
        if health_response.status_code == 200:
            st.success("✅ API Status: Online")
        else:
            st.error("❌ API Status: Offline")
    except:
        st.error("❌ API Status: Connection Failed")

    st.markdown("---")
    st.markdown("#### How It Works")
    st.info(
        """
        1. **Fill Application**: Enter your loan application details
        2. **AI Analysis**: Multi-agent system analyzes your profile
        3. **Decision**: Get instant decision or manual review flag
        4. **Result**: View detailed explanation and next steps
        """
    )

    st.markdown("---")
    if st.button("📊 View Statistics"):
        try:
            stats_response = requests.get(f"{API_URL}/applications/statistics")
            if stats_response.status_code == 200:
                stats = stats_response.json()
                st.metric("Total Applications", stats["total_applications"])
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Approved", stats["approved"])
                with col2:
                    st.metric("Rejected", stats["rejected"])
                with col3:
                    st.metric("Manual Review", stats["manual_review"])

                if stats["total_applications"] > 0:
                    st.markdown("#### Approval Rates")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric(
                            "Approval %",
                            f"{stats['approval_rate']:.1f}%"
                        )
                    with col2:
                        st.metric(
                            "Rejection %",
                            f"{stats['rejection_rate']:.1f}%"
                        )
                    with col3:
                        st.metric(
                            "Manual Review %",
                            f"{stats['manual_review_rate']:.1f}%"
                        )
        except Exception as e:
            st.error(f"Error loading statistics: {str(e)}")


# Main content area
tab1, tab2 = st.tabs(["📝 New Application", "🔍 Check Status"])

# TAB 1: New Application
with tab1:
    st.header("Submit New Loan Application")

    with st.form("loan_application_form"):
        col1, col2 = st.columns(2)

        # Applicant Information Section
        with col1:
            st.subheader("👤 Applicant Information")
            applicant_id = st.text_input(
                "Applicant ID",
                placeholder="e.g., APP001",
                help="Unique identifier for tracking",
            )
            age = st.number_input(
                "Age", min_value=18, max_value=100, value=35, step=1
            )
            income = st.number_input(
                "Annual Income ($)", min_value=20000, value=75000, step=1000
            )
            employment_type = st.selectbox(
                "Employment Type",
                ["employed", "self-employed", "retired", "student", "unemployed"],
                help="Current employment status",
            )
            years_employed = st.number_input(
                "Years in Current Employment", min_value=0, value=5, step=1
            )
            location = st.text_input(
                "Location", placeholder="e.g., California", help="State or city"
            )

        # Credit Information Section
        with col2:
            st.subheader("📊 Credit Information")
            credit_score = st.number_input(
                "Credit Score",
                min_value=300,
                max_value=850,
                value=720,
                step=10,
                help="FICO credit score",
            )
            credit_history_years = st.number_input(
                "Years of Credit History", min_value=0, value=10, step=1
            )
            payment_history = st.selectbox(
                "Payment History", ["excellent", "good", "fair", "poor"]
            )
            delinquencies = st.number_input(
                "Number of Delinquencies", min_value=0, value=0, step=1
            )

        # Loan Request Section
        st.subheader("🏦 Loan Request")
        col1, col2, col3 = st.columns(3)
        with col1:
            loan_amount = st.number_input(
                "Loan Amount ($)",
                min_value=1000,
                value=250000,
                step=1000,
                help="Total loan amount requested",
            )
        with col2:
            loan_tenure = st.number_input(
                "Loan Tenure (months)",
                min_value=1,
                max_value=360,
                value=360,
                step=1,
            )
        with col3:
            loan_purpose = st.selectbox(
                "Loan Purpose",
                ["home", "auto", "education", "debt_consolidation", "personal"],
            )

        # Additional Information
        st.subheader("💳 Additional Information")
        col1, col2 = st.columns(2)
        with col1:
            existing_liabilities = st.number_input(
                "Existing Liabilities ($)",
                min_value=0,
                value=50000,
                step=1000,
                help="Total existing debts",
            )

        submitted = st.form_submit_button("🚀 Submit Application", use_container_width=True)

    # Process form submission
    if submitted:
        if not applicant_id:
            st.error("❌ Please enter an Applicant ID")
        else:
            with st.spinner("⏳ Processing your application..."):
                try:
                    # Prepare request payload
                    application_data = {
                        "applicant_info": {
                            "applicant_id": applicant_id,
                            "age": age,
                            "income": income,
                            "employment_type": employment_type,
                            "years_employed": years_employed,
                            "location": location,
                        },
                        "credit_history": {
                            "credit_score": credit_score,
                            "credit_history_length_years": credit_history_years,
                            "payment_history_summary": payment_history,
                            "delinquencies_count": delinquencies,
                        },
                        "loan_request": {
                            "loan_amount": loan_amount,
                            "loan_tenure_months": loan_tenure,
                            "loan_purpose": loan_purpose,
                        },
                        "existing_liabilities": existing_liabilities,
                    }

                    # Submit to API
                    response = requests.post(
                        f"{API_URL}/loan-application",
                        json=application_data,
                        timeout=10,
                    )

                    if response.status_code == 200:
                        decision = response.json()
                        st.success("✅ Application Processed Successfully!")

                        # Display decision
                        col1, col2, col3 = st.columns(3)

                        # Classification badge
                        with col1:
                            if decision["classification"] == "Approved":
                                st.markdown(
                                    '<p style="font-size: 18px; color: #2ecc71; font-weight: bold;">✅ APPROVED</p>',
                                    unsafe_allow_html=True,
                                )
                            elif decision["classification"] == "Rejected":
                                st.markdown(
                                    '<p style="font-size: 18px; color: #e74c3c; font-weight: bold;">❌ REJECTED</p>',
                                    unsafe_allow_html=True,
                                )
                            else:
                                st.markdown(
                                    '<p style="font-size: 18px; color: #f39c12; font-weight: bold;">⚠️ MANUAL REVIEW</p>',
                                    unsafe_allow_html=True,
                                )

                        # Risk Score
                        with col2:
                            risk_score = decision["risk_score"]
                            st.metric("Risk Score", f"{risk_score:.1f}/100")

                        # Confidence
                        with col3:
                            confidence = decision["confidence_level"]
                            st.metric("Confidence", f"{confidence:.0%}")

                        # Case ID
                        st.info(f"**Case ID:** `{decision['case_id']}`")

                        # Key Decision Factors
                        st.subheader("📌 Key Decision Factors")
                        for factor in decision["key_decision_factors"]:
                            st.write(f"• {factor}")

                        # Detailed Explanation
                        st.subheader("📋 Detailed Explanation")
                        st.text(decision["explanation"])

                        # JSON Response Display
                        st.subheader("📊 Full JSON Response")
                        st.json(decision)

                        # JSON Raw Text (copyable)
                        with st.expander("📋 Copy JSON (Raw Text)"):
                            json_text = json.dumps(decision, indent=2, default=str)
                            st.code(json_text, language="json")

                        # Save to session state for reference
                        st.session_state.last_case_id = decision["case_id"]

                    else:
                        error_msg = response.json().get("detail", "Unknown error")
                        st.error(f"❌ Application Processing Failed: {error_msg}")

                except requests.exceptions.ConnectionError:
                    st.error(
                        "❌ Cannot connect to API. Please ensure the FastAPI server is running."
                    )
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")


# TAB 2: Check Status
with tab2:
    st.header("Check Application Status")

    col1, col2 = st.columns([3, 1])
    with col1:
        case_id = st.text_input(
            "Enter Case ID",
            placeholder="e.g., CASE-20240623120530-ABC123D",
            value=st.session_state.get("last_case_id", ""),
        )

    with col2:
        check_status = st.button("🔍 Check Status", use_container_width=True)

    if check_status and case_id:
        with st.spinner("🔄 Retrieving status..."):
            try:
                response = requests.get(
                    f"{API_URL}/application-status/{case_id}",
                    timeout=5,
                )

                if response.status_code == 200:
                    decision = response.json()
                    st.success("✅ Case Found!")

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if decision["classification"] == "Approved":
                            st.markdown(
                                '<p style="font-size: 18px; color: #2ecc71; font-weight: bold;">✅ APPROVED</p>',
                                unsafe_allow_html=True,
                            )
                        elif decision["classification"] == "Rejected":
                            st.markdown(
                                '<p style="font-size: 18px; color: #e74c3c; font-weight: bold;">❌ REJECTED</p>',
                                unsafe_allow_html=True,
                            )
                        else:
                            st.markdown(
                                '<p style="font-size: 18px; color: #f39c12; font-weight: bold;">⚠️ MANUAL REVIEW</p>',
                                unsafe_allow_html=True,
                            )

                    with col2:
                        st.metric("Risk Score", f"{decision['risk_score']:.1f}/100")

                    with col3:
                        st.metric("Confidence", f"{decision['confidence_level']:.0%}")

                    st.subheader("📌 Decision Factors")
                    for factor in decision["key_decision_factors"]:
                        st.write(f"• {factor}")

                    st.subheader("📋 Explanation")
                    st.text(decision["explanation"])

                    # JSON Response Display
                    st.subheader("📊 Full JSON Response")
                    st.json(decision)

                    # JSON Raw Text (copyable)
                    with st.expander("📋 Copy JSON (Raw Text)"):
                        json_text = json.dumps(decision, indent=2, default=str)
                        st.code(json_text, language="json")

                    st.markdown("---")
                    st.markdown(f"**Decision Made:** {decision['decision_timestamp']}")

                else:
                    st.error(f"❌ Case not found: {case_id}")

            except Exception as e:
                st.error(f"❌ Error: {str(e)}")


# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666;'>
    <p>Multi-Agent Loan Approval System v1.0 | Powered by Claude AI</p>
    <p>For support, contact: support@loansystem.com</p>
    </div>
    """,
    unsafe_allow_html=True,
)
