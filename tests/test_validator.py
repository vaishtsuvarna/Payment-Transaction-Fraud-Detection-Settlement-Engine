import pytest
import pandas as pd
from src.validator import validate_transactions


def make_merchants(overrides=None):
    base = {
        "merchant_id": ["M001"],
        "merchant_name": ["Shop A"],
        "merchant_category": ["Retail"],
        "country": ["US"],
        "status": ["ACTIVE"],
    }
    if overrides:
        base.update(overrides)
    return pd.DataFrame(base)


def make_transactions(overrides=None):
    base = {
        "transaction_id": ["T001"],
        "merchant_id": ["M001"],
        "customer_id": ["C001"],
        "transaction_amount": [500.0],
        "transaction_time": ["2024-01-01 10:00:00"],
        "payment_method": ["CARD"],
        "country": ["US"],
    }
    if overrides:
        base.update(overrides)
    return pd.DataFrame(base)


#tests
def test_invalid_merchant_rejected():
    merchants = make_merchants()
    txns = make_transactions({"merchant_id": ["M999"]})  # Unknown merchant
    valid, invalid = validate_transactions(txns, merchants)
    assert len(valid) == 0
    assert len(invalid) == 1
    assert invalid.iloc[0]["rejection_reason"] == "UNKNOWN_MERCHANT"


def test_blocked_merchant_rejected():
    merchants = make_merchants({"status": ["BLOCKED"]})
    txns = make_transactions()
    valid, invalid = validate_transactions(txns, merchants)
    assert len(valid) == 0
    assert len(invalid) == 1
    assert invalid.iloc[0]["rejection_reason"] == "BLOCKED_MERCHANT"


def test_negative_amount_rejected():
    merchants = make_merchants()
    txns = make_transactions({"transaction_amount": [-100.0]})
    valid, invalid = validate_transactions(txns, merchants)
    assert len(valid) == 0
    assert len(invalid) == 1
    assert invalid.iloc[0]["rejection_reason"] == "NON_POSITIVE_AMOUNT"


def test_invalid_timestamp_handling():
    merchants = make_merchants()
    txns = make_transactions({"transaction_time": ["NOT-A-DATE"]})
    valid, invalid = validate_transactions(txns, merchants)
    assert len(valid) == 0
    assert len(invalid) == 1
    assert invalid.iloc[0]["rejection_reason"] == "INVALID_TIMESTAMP"