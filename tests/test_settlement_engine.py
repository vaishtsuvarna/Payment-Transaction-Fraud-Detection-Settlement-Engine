import pytest
import pandas as pd
from src.settlement_engine import calculate_settlement


def make_merchants():
    return pd.DataFrame({
        "merchant_id": ["M001", "M002"],
        "merchant_name": ["Shop A", "Shop B"],
        "merchant_category": ["Retail", "Food"],
        "country": ["US", "US"],
        "status": ["ACTIVE", "ACTIVE"],
    })


def test_settlement_only_valid_transactions():
    """Suspicious transactions must NOT contribute to settlement_amount."""
    merchants = make_merchants()
    txns = pd.DataFrame({
        "transaction_id": ["T1", "T2", "T3"],
        "merchant_id": ["M001", "M001", "M001"],
        "customer_id": ["C1", "C2", "C3"],
        "transaction_amount": [1000.0, 2000.0, 500.0],
        "transaction_time": pd.to_datetime(["2024-01-01"] * 3),
        "payment_method": ["CARD"] * 3,
        "country": ["US"] * 3,
        "fraud_flag": [False, True, False],
        "fraud_reason": ["", "HIGH_VALUE_TRANSACTION", ""],
        "transaction_status": ["VALID", "SUSPICIOUS", "VALID"],
    })
    result = calculate_settlement(txns, merchants)
    m001 = result[result["merchant_id"] == "M001"].iloc[0]
    # Only T1 and T3 count → 1000 + 500 = 1500
    assert m001["settlement_amount"] == 1500.0
    assert m001["fraud_transactions"] == 1


def test_settlement_amount_calculation():
    """All valid → settlement = sum of all amounts."""
    merchants = make_merchants()
    txns = pd.DataFrame({
        "transaction_id": ["T1", "T2"],
        "merchant_id": ["M001", "M002"],
        "customer_id": ["C1", "C2"],
        "transaction_amount": [300.0, 700.0],
        "transaction_time": pd.to_datetime(["2024-01-01"] * 2),
        "payment_method": ["CARD"] * 2,
        "country": ["US"] * 2,
        "fraud_flag": [False, False],
        "fraud_reason": ["", ""],
        "transaction_status": ["VALID", "VALID"],
    })
    result = calculate_settlement(txns, merchants)
    assert result[result["merchant_id"] == "M001"].iloc[0]["settlement_amount"] == 300.0
    assert result[result["merchant_id"] == "M002"].iloc[0]["settlement_amount"] == 700.0