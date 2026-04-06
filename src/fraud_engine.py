# src/fraud_engine.py

import pandas as pd
import logging
from datetime import timedelta

logger = logging.getLogger(__name__)

# Thresholds
HIGH_VALUE_THRESHOLD = 100_000
CRYPTO_HIGH_VALUE_THRESHOLD = 50_000
RAPID_TX_WINDOW_MINUTES = 2
RAPID_TX_COUNT_LIMIT = 3


def apply_fraud_rules(transactions: pd.DataFrame, merchants: pd.DataFrame)-> pd.DataFrame:

    if transactions.empty:
        logger.warning("No transactions to process for fraud detection.")
        transactions["fraud_flag"] = False
        transactions["fraud_reason"] = ""
        transactions["transaction_status"] = "VALID"
        return transactions

    # Merge merchant country onto transactions for cross-border check
    merchant_country = merchants[["merchant_id", "country"]].rename(
        columns={"country": "merchant_country"}
    )
    df = transactions.merge(merchant_country, on="merchant_id", how="left")

    # Detect rapid transactions
    rapid_flagged_ids = _detect_rapid_transactions(df)

    results = []
    for _, row in df.iterrows():
        reasons = []

        #High value
        if float(row["transaction_amount"]) > HIGH_VALUE_THRESHOLD:
            reasons.append("HIGH_VALUE_TRANSACTION")

        # Cross-border
        if str(row["country"]).upper() != str(row["merchant_country"]).upper():
            reasons.append("CROSS_BORDER_TRANSACTION")

        # Rapid transactions
        if row["transaction_id"] in rapid_flagged_ids:
            reasons.append("RAPID_TRANSACTIONS")

        # Crypto high value
        if (
            str(row["payment_method"]).upper() == "CRYPTO"
            and float(row["transaction_amount"]) > CRYPTO_HIGH_VALUE_THRESHOLD
        ):
            reasons.append("CRYPTO_HIGH_VALUE")

        fraud_flag = len(reasons) > 0
        results.append({
            "transaction_id": row["transaction_id"],
            "fraud_flag": fraud_flag,
            "fraud_reason": ", ".join(reasons),
            "transaction_status": "SUSPICIOUS" if fraud_flag else "VALID",
        })

    result_df = pd.DataFrame(results)

    # Merge results back into original transactions 
    df = df.drop(columns=["merchant_country"])
    df = df.merge(result_df, on="transaction_id", how="left")

    logger.info(
        f"Fraud detection complete — "
        f"Suspicious: {df['fraud_flag'].sum()}, "
        f"Valid: {(~df['fraud_flag']).sum()}"
    )
    print(f"Fraud detection complete-\n Suspicious: {df['fraud_flag'].sum()}, Valid: {(~df['fraud_flag']).sum()}")
    return df


def _detect_rapid_transactions(df: pd.DataFrame)-> set:

    flagged_ids = set()

    # Sort by customer and time for window analysis
    sorted_df = df.sort_values(["customer_id", "transaction_time"]).copy()
    window = timedelta(minutes=RAPID_TX_WINDOW_MINUTES)

    for customer_id, group in sorted_df.groupby("customer_id"):
        times = group["transaction_time"].tolist()
        ids = group["transaction_id"].tolist()

        # for each transaction, count how many fall within 2 mins before it
        for i in range(len(times)):
            window_txns = [
                ids[j]
                for j in range(len(times))
                if times[i] - window <= times[j] <= times[i]
            ]
            if len(window_txns) > RAPID_TX_COUNT_LIMIT:
                flagged_ids.update(window_txns)

    logger.debug(f"Rapid transaction flagged IDs: {flagged_ids}")
    return flagged_ids