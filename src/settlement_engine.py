import pandas as pd
import logging

logger= logging.getLogger(__name__)

def calculate_settlement(transactions: pd.DataFrame, merchants: pd.DataFrame)-> pd.DataFrame:
    
    if transactions.empty:
        logger.warning("No transactions available for settlement.")
        return pd.DataFrame(columns=[
            "merchant_id", "merchant_name", "total_transactions",
            "valid_transactions", "fraud_transactions", "settlement_amount"
        ])

    merchant_name_map = merchants.set_index("merchant_id")["merchant_name"].to_dict()

    # Group and aggregate
    grouped = transactions.groupby("merchant_id")

    settlement_rows = []
    for merchant_id, group in grouped:
        total = len(group)
        valid_mask = group["transaction_status"] == "VALID"
        valid = valid_mask.sum()
        fraud = total - valid
        settlement_amount = group.loc[valid_mask, "transaction_amount"].astype(float).sum()

        settlement_rows.append({
            "merchant_id": merchant_id,
            "merchant_name": merchant_name_map.get(merchant_id, "UNKNOWN"),
            "total_transactions": total,
            "valid_transactions": int(valid),
            "fraud_transactions": int(fraud),
            "settlement_amount": round(settlement_amount, 2),
        })

    result_df = pd.DataFrame(settlement_rows)
    logger.info(f"Settlement calculated for {len(result_df)} merchants.")
    return result_df