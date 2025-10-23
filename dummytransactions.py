"""
Generate synthetic transaction histories for all users in `DUMMY_CREDIT_DATA`.

Creates a `DUMMY_TRANSACTIONS` dict mapping user_id -> list[transactions].
Run as a script to print a sample for `user_1001`.
"""

import random
from datetime import datetime, timedelta

from dummydata import DUMMY_CREDIT_DATA


def generate_transactions(user_id, profile, n=80):
    categories = {
        "low": ["Groceries", "Utilities", "Fuel", "Dining", "Salary", "Investments"],
        "medium": ["Dining", "Shopping", "Fuel", "Bills", "Salary", "EMI Payment"],
        "high": ["Entertainment", "Online Shopping", "Loan EMI", "Gambling", "Cash Withdrawal"]
    }
    merchants = {
        "Groceries": ["BigBasket", "Reliance Fresh", "D-Mart"],
        "Utilities": ["BESCOM", "ACT Fibernet", "Airtel"],
        "Fuel": ["Indian Oil", "HP", "Shell"],
        "Dining": ["Zomato", "Swiggy", "McDonald's", "Dominos"],
        "Entertainment": ["Netflix", "BookMyShow", "Spotify"],
        "Shopping": ["Amazon", "Flipkart", "Myntra"],
        "EMI Payment": ["HDFC Bank", "ICICI Bank"],
        "Investments": ["Groww", "Zerodha"],
        "Cash Withdrawal": ["ATM", "UPI Transfer"],
        "Gambling": ["Dream11", "Betway"],
        "Salary": ["Company Payroll"]
    }

    # Determine risk level from spending_patterns string
    risk = profile.get("financial_behavior", {}).get("spending_patterns", "").lower()
    if "low" in risk:
        risk_level = "low"
    elif "moderate" in risk or "medium" in risk:
        risk_level = "medium"
    else:
        risk_level = "high"

    base_date = datetime(2023, 8, 1)
    balance = random.randint(50000, 200000)
    txns = []

    for i in range(n):
        date = base_date + timedelta(days=random.randint(0, 90))
        cat = random.choice(categories[risk_level])
        merch = random.choice(merchants.get(cat, ["Merchant"]))
        txn_type = "credit" if cat in ["Salary", "Investments"] else "debit"
        amt = random.randint(500, 5000) if txn_type == "debit" else random.randint(50000, 120000)
        balance += amt if txn_type == "credit" else -amt

        # safe account_id lookup (some profiles might be empty)
        account_id = None
        ch = profile.get("credit_history") or []
        if ch and isinstance(ch, list) and ch:
            account_id = ch[0].get("account_id")

        txns.append({
            "txn_id": f"TXN_{user_id}_{i+1}",
            "date": date.strftime("%Y-%m-%d"),
            "amount": round(float(amt), 2),
            "type": txn_type,
            "merchant": merch,
            "category": cat,
            "mode": random.choice(["UPI", "Card", "NEFT", "Cash"]),
            "account_id": account_id,
            "balance_after": round(float(balance), 2)
        })
    # Sort by date for readability
    return sorted(txns, key=lambda x: x["date"]) 


# Generate transactions for every user in DUMMY_CREDIT_DATA
DUMMY_TRANSACTIONS = {
    user_id: generate_transactions(user_id, profile)
    for user_id, profile in DUMMY_CREDIT_DATA.items()
}


if __name__ == "__main__":
    import json
    sample_user = "user_1001"
    if sample_user not in DUMMY_TRANSACTIONS:
        sample_user = next(iter(DUMMY_TRANSACTIONS.keys()))
    print(json.dumps(DUMMY_TRANSACTIONS[sample_user][:5], indent=2))
