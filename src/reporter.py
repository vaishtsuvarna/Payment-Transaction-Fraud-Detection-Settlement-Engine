import pandas as pd
import logging
import os
import json

logger= logging.getLogger(__name__)

def write_processed_transactions(df: pd.DataFrame, output_path:str)-> None:
    required_cols = [
        "transaction_id", "merchant_id", "customer_id",
        "transaction_amount", "transaction_time",
        "fraud_flag", "fraud_reason", "transaction_status"
    ]
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df[required_cols].to_csv(output_path, index=False)
    logger.info(f"Processed transactions written to {output_path}") 

def write_settlement_report(df:pd.DataFrame, output_path:str)-> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    logger.info(f"Settlement report written to {output_path}")

def write_fraud_summary(df:pd.DataFrame, output_path:str)-> None:

    total = len(df)
    fraud_df = df[df["transaction_status"] == "SUSPICIOUS"]
    valid = len(df[df["transaction_status"] == "VALID"])
    fraud_count = len(fraud_df)

    def count_reason(keyword: str) -> int:
        return int(df["fraud_reason"].str.contains(keyword, na=False).sum())

    summary = {
        "total_transactions": total,
        "valid_transactions": valid,
        "fraud_transactions": fraud_count,
        "high_value_frauds": count_reason("HIGH_VALUE_TRANSACTION"),
        "cross_border_frauds": count_reason("CROSS_BORDER_TRANSACTION"),
        "rapid_transaction_frauds": count_reason("RAPID_TRANSACTIONS"),
        "crypto_high_value_frauds": count_reason("CRYPTO_HIGH_VALUE"),
    }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(summary, f, indent=4)

    logger.info(f"Fraud summary written to {output_path}")
    logger.info(f"Summary: {summary}")