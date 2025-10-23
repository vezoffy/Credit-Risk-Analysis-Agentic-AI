# dummy_data.py

DUMMY_CREDIT_DATA = {
  "user_1001": { # Good Credit
    "cibil_score": 780,
    "credit_history": [
      {"account_id": "CC001", "type": "Credit Card", "status": "Paid On Time", "months_open": 120, "limit": 200000, "balance": 50000, "utilization": 0.25, "last_payment_date": "2023-10-25"},
      {"account_id": "PL002", "type": "Personal Loan", "status": "Paid On Time", "months_open": 48, "original_amount": 500000, "outstanding_amount": 100000, "emi_due_date": "2023-11-05"},
      {"account_id": "HL003", "type": "Home Loan", "status": "Paid On Time", "months_open": 180, "original_amount": 5000000, "outstanding_amount": 3500000, "emi_due_date": "2023-11-01"}
    ],
    "financial_behavior": {
      "income_stability": "High",
      "spending_patterns": "Consistent, Low Risk",
      "savings_ratio": 0.3
    }
  },
  "user_1002": { # Poor Credit
    "cibil_score": 650, 
    "credit_history": [
      {"account_id": "CC004", "type": "Credit Card", "status": "Occasional Late Payment", "months_open": 36, "limit": 100000, "balance": 95000, "utilization": 0.95, "last_payment_date": "2023-09-15"},
      {"account_id": "PL005", "type": "Personal Loan", "status": "Defaulted", "months_open": 24, "original_amount": 300000, "outstanding_amount": 280000, "emi_due_date": "2023-08-01"}
    ],
    "financial_behavior": {
      "income_stability": "Medium",
      "spending_patterns": "Erratic, High Risk",
      "savings_ratio": 0.05
    }
  },
  "user_1003": { # Average Credit
    "cibil_score": 720,
    "credit_history": [
      {"account_id": "CC006", "type": "Credit Card", "status": "Paid On Time", "months_open": 60, "limit": 150000, "balance": 10000, "utilization": 0.07, "last_payment_date": "2023-10-20"},
      {"account_id": "EL007", "type": "Education Loan", "status": "Paid On Time", "months_open": 72, "original_amount": 800000, "outstanding_amount": 300000, "emi_due_date": "2023-11-10"}
    ],
    "financial_behavior": {
      "income_stability": "High",
      "spending_patterns": "Moderate Risk",
      "savings_ratio": 0.15
    }
  },
  "user_1004": { # Example for Anomaly Detection (New application from high-risk user profile)
      "cibil_score": 680,
      "credit_history": [
          {"account_id": "CC008", "type": "Credit Card", "status": "Paid On Time", "months_open": 12, "limit": 50000, "balance": 20000, "utilization": 0.4},
          {"account_id": "PL009", "type": "Personal Loan", "status": "Current", "months_open": 6, "original_amount": 100000, "outstanding_amount": 90000}
      ],
      "financial_behavior": {
          "income_stability": "Medium",
          "spending_patterns": "Aggressive, Frequent Loan Inquiries",
          "savings_ratio": 0.1
      }
  }
}

DUMMY_FINANCIAL_TIPS = [
    "Always pay your bills on time to maintain a good credit score.",
    "Keep your credit utilization below 30% for a healthy credit profile.",
    "Avoid opening too many credit accounts in a short period.",
    "Regularly check your credit report for errors.",
    "Consider consolidating high-interest debts if you have multiple.",
    "Build a diversified credit portfolio (credit cards, loans) and manage them responsibly."
]

DUMMY_STRESS_SCENARIOS = {
    "economic_recession": {
        "description": "Simulated 10% unemployment rate increase, 2% interest rate hike, and 15% decrease in disposable income.",
        "impact_multiplier": {"cibil_score": 0.9, "loan_default_prob": 1.5, "utilization_increase": 0.1} # e.g. CIBIL score drops by 10%
    },
    "interest_rate_hike": {
        "description": "Simulated 3% increase in all floating interest rates.",
        "impact_multiplier": {"cibil_score": 0.95, "loan_default_prob": 1.2, "utilization_increase": 0.05}
    },
    "personal_income_loss": {
        "description": "Simulated 50% reduction in personal income for 6 months.",
        "impact_multiplier": {"cibil_score": 0.8, "loan_default_prob": 2.0, "utilization_increase": 0.2}
    }
}