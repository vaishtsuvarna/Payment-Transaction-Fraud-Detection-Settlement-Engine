import sys
import os

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.chdir(PROJECT_ROOT)  # All relative paths now work from project root

# Add src/ to Python path so imports work
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

import logging

os.makedirs("logs", exist_ok=True)
os.makedirs("outputs", exist_ok=True)

# Remove any existing handlers (important if re-running in same session)
for handler in logging.root.handlers[:]:
    logging.root.removeHandler(handler)

#logs
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler("logs/fraud_engine.log", mode="w"),  
    ],
    force=True,  
)
logger = logging.getLogger("main")

print("main.py started", flush=True)
logger.info("Logging initialized successfully")

#import all modules
try:
    from loader import load_merchants, load_transactions
    from validator import validate_transactions
    from fraud_engine import apply_fraud_rules
    from settlement_engine import calculate_settlement
    from reporter import (write_processed_transactions, write_settlement_report, write_fraud_summary)
    logger.info("All modules imported successfully")
except Exception as e:
    logger.error(f">>> IMPORT ERROR: {e}", flush=True)
    sys.exit(1)

#paths
MERCHANTS_FILE  = os.path.join("data", "merchants.csv")
TRANSACTIONS_FILE = os.path.join("data", "transactions.csv")
OUTPUT_TRANSACTIONS  = os.path.join("outputs", "processed_transactions.csv")
OUTPUT_SETTLEMENT    = os.path.join("outputs", "merchant_settlement_report.csv")
OUTPUT_FRAUD_SUMMARY = os.path.join("outputs", "fraud_summary.json")


def run():
    print("=" * 60)
    logger.info("Payment Fraud Detection & Settlement Engine Started")
    print("Payment Fraud Detection & Settlement Engine Started")

    #load data
    logger.info("Step 1: Loading data")
    try:
        merchants    = load_merchants(MERCHANTS_FILE)
        transactions = load_transactions(TRANSACTIONS_FILE)
    except FileNotFoundError as e:
        logger.error(f"Could not find input file: {e}")
        print(f">>> ERROR: {e}", flush=True)
        print(f">>> Make sure you have data/merchants.csv and data/transactions.csv", flush=True)
        print(f">>> Current working directory: {os.getcwd()}", flush=True)
        sys.exit(1)
    print("Transactions and merchants data loaded successfully", flush=True)


    #validate
    logger.info("Step 2: Validating transactions")
    valid_transactions, invalid_transactions = validate_transactions(transactions, merchants)

    if not invalid_transactions.empty:
        logger.warning(f"{len(invalid_transactions)} invalid transactions skipped.")

    if valid_transactions.empty:
        logger.error("No valid transactions to process. Exiting.")
        print(">>> ERROR: No valid transactions found", flush=True)
        return
    print("Validated transactions")

    #fraud detection
    logger.info("Step 3: Applying fraud detection rules")
    processed = apply_fraud_rules(valid_transactions, merchants)
    print("Fraud detection applied to transactions", flush=True)

    #settlement
    logger.info("Step 4: Calculating settlement")
    settlement = calculate_settlement(processed, merchants)
    print("Settlement calculated")

    #write outputs
    logger.info("Step 5: Writing output files")
    write_processed_transactions(processed, OUTPUT_TRANSACTIONS)
    write_settlement_report(settlement, OUTPUT_SETTLEMENT)
    write_fraud_summary(processed, OUTPUT_FRAUD_SUMMARY)
    print("Output files written to outputs/ folder", flush=True)

    logger.info("Engine completed successfully.")
    print("Engine completed successfully.", flush=True)
    print("=" * 60)


if __name__ == "__main__":
    try:
        run()
    except Exception as e:
        logger.exception(f"Unhandled error: {e}")
        print(f">>> FATAL ERROR: {e}", flush=True)
        sys.exit(1)
