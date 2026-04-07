import pandas as pd
import os 
import logging

logger= logging.getLogger(__name__)

def load_merchants(filepath:str)->pd.DataFrame:
    if not os.path.exists(filepath):
        logger.error(f"File {filepath} does not exist.")
        raise FileNotFoundError(f"File {filepath} does not exist.")
    
    df=pd.read_csv(filepath)

    required_cols= {"merchant_id", "merchant_name", "merchant_category", "country", "status"}
    missing=required_cols - set(df.columns)
    if missing:
        logger.error(f"Missing columns in merchants data: {missing}")
        raise ValueError(f"Missing columns in merchants data: {missing}")
    
    #normalise
    df['merchant_id']= df['merchant_id'].astype(str).str.strip()
    df['status']= df['status'].str.strip().str.upper()
    df['country']= df['country'].str.strip().str.upper()

    logger.info(f"Loaded {len(df)} merchants from {filepath}")
    return df

def load_transactions(filepath:str)->pd.DataFrame:
    if not os.path.exists(filepath):
        logger.error(f"File {filepath} does not exist.")
        raise FileNotFoundError(f"File {filepath} does not exist.")
    
    df=pd.read_csv(filepath)

    required_cols= {"transaction_id", "merchant_id", "customer_id", "transaction_amount", "transaction_time", "payment_method", "country"}
    missing=required_cols - set(df.columns)
    if missing:
        logger.error(f"Missing columns in transactions data: {missing}")
        raise ValueError(f"Missing columns in transactions data: {missing}")
    
    #normalise
    df['merchant_id']= df['merchant_id'].astype(str).str.strip()
    df['customer_id']= df['customer_id'].astype(str).str.strip()
    df['payment_method']= df["payment_method"].str.strip().str.upper()
    df['country']= df['country'].str.strip().str.upper()
    df['transaction_id']= df['transaction_id'].astype(str).str.strip()

    logger.info(f"Loaded {len(df)} transactions from {filepath}")
    return df