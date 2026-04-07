import pandas as pd
import logging

logger= logging.getLogger(__name__)

def validate_transactions(transactions:pd.DataFrame, merchants:pd.DataFrame)->tuple[pd.DataFrame, pd.DataFrame]:
    merchant_lookup=merchants.set_index("merchant_id")
    known_merchant_ids= set(merchant_lookup.index)
    blocked_merchant_ids= set(merchant_lookup[merchant_lookup['status']=="BLOCKED"].index)

    invalid_records=[]
    valid_records= []

    for _, row in transactions.iterrows():
        reason= get_rejection_reason(row, known_merchant_ids, blocked_merchant_ids)
        if reason:
            logger.warning(f"Transaction {row['transaction_id']} rejected: {reason}")
            invalid_records.append({**row.to_dict(), "rejection_reason": reason})
        else:
            valid_records.append(row.to_dict())

    valid_df=pd.DataFrame(valid_records)
    invalid_df= pd.DataFrame(invalid_records)

    if not valid_df.empty:
        valid_df['transaction_time']= pd.to_datetime(valid_df['transaction_time'])

    logger.info(f"Validation complete: {len(valid_df)} valid, {len(invalid_df)} invalid transactions")
    return valid_df, invalid_df

def get_rejection_reason(row:pd.Series, known_ids:set, blocked_ids:set)->str | None:
    if row['merchant_id'] not in known_ids:
        return "UNKNOWN_MERCHANT"
    if row['merchant_id'] in blocked_ids:
        return "BLOCKED_MERCHANT"
    
    try:
        amount= float(row['transaction_amount'])
        if amount <= 0:
            return "NON_POSITIVE_AMOUNT"
        
    except(ValueError, TypeError):
        return "INVALID_AMOUNT"
    
    try:
        pd.to_datetime(row['transaction_time'])
    except Exception:
        return "INVALID_TIMESTAMP"
    
    return None
