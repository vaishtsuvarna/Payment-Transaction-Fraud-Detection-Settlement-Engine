import sys
import os

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.chdir(PROJECT_ROOT)
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd

from loader import load_merchants
from validator import validate_transactions
from fraud_engine import apply_fraud_rules

#initialise app
app = FastAPI(title="Fraud Detection API")

# Load merchants once 
MERCHANTS = load_merchants("data/merchants.csv")


#Request Model 
class TransactionRequest(BaseModel):
    transaction_id: str
    merchant_id: str
    customer_id: str
    transaction_amount: float
    transaction_time: str   
    payment_method: str     
    country: str


#endpoints
@app.get("/health")
def health():
    return {"status": "running"}


@app.post("/check-transaction")
def check_transaction(txn: TransactionRequest):

    df = pd.DataFrame([txn.model_dump()])

    #validate
    valid_df, invalid_df = validate_transactions(df, MERCHANTS)

    if not invalid_df.empty:
        reason = invalid_df.iloc[0]["rejection_reason"]
        raise HTTPException(status_code=400, detail=f"Invalid transaction: {reason}")

    # Fraud check
    result = apply_fraud_rules(valid_df, MERCHANTS)
    row = result.iloc[0]

    return {
        "transaction_id": row["transaction_id"],
        "status": row["transaction_status"],
        "fraud_flag": bool(row["fraud_flag"]),
        "fraud_reasons": row["fraud_reason"].split(", ") if row["fraud_reason"] else [],
    }


@app.get("/merchant/{merchant_id}")
def merchant_summary(merchant_id: str):
    try:
        df = pd.read_csv("outputs/processed_transactions.csv")
        settlement = pd.read_csv("outputs/merchant_settlement_report.csv")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Run main.py first to generate outputs.")

    merchant_txns = df[df["merchant_id"] == merchant_id]

    if merchant_txns.empty:
        raise HTTPException(status_code=404, detail=f"Merchant {merchant_id} not found.")

    merchant_row = settlement[settlement["merchant_id"] == merchant_id]
    settlement_amount = float(merchant_row["settlement_amount"].values[0]) if not merchant_row.empty else 0.0

    return {
        "merchant_id": merchant_id,
        "total_transactions": len(merchant_txns),
        "valid": int((merchant_txns["transaction_status"] == "VALID").sum()),
        "suspicious": int((merchant_txns["transaction_status"] == "SUSPICIOUS").sum()),
        "settlement_amount": settlement_amount,
    }


@app.get("/fraud-summary")
def fraud_summary():
    try:
        df = pd.read_csv("outputs/processed_transactions.csv")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Run main.py first to generate outputs.")

    total = len(df)
    suspicious = df[df["transaction_status"] == "SUSPICIOUS"]

    return {
        "total_transactions": total,
        "valid": int((df["transaction_status"] == "VALID").sum()),
        "suspicious": len(suspicious),
        "high_value": int(df["fraud_reason"].str.contains("HIGH_VALUE", na=False).sum()),
        "cross_border": int(df["fraud_reason"].str.contains("CROSS_BORDER", na=False).sum()),
        "rapid": int(df["fraud_reason"].str.contains("RAPID", na=False).sum()),
        "crypto": int(df["fraud_reason"].str.contains("CRYPTO", na=False).sum()),
    }