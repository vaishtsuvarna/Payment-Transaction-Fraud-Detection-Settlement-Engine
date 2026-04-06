import pytest
import pandas as pd
from src.fraud_engine import apply_fraud_rules

def make_merchants(country="US"):
    return pd.DataFrame({
        "merchant_id": ["M001"],
        "merchant_name": ["Shop A"],
        "merchant_category": ["Retail"],
        "country": [country],
        "status": ["ACTIVE"],
    })


def make_txn(
    tid="T001", amount=500.0, method="CARD",
    cid="C001", country="US", time="2024-01-01 10:00:00"
):
    return pd.DataFrame({
        "transaction_id": [tid],
        "merchant_id": ["M001"],
        "customer_id": [cid],
        "transaction_amount": [amount],
        "transaction_time": pd.to_datetime([time]),
        "payment_method": [method],
        "country": [country],
    })


#tests

def test_high_value_transaction_flag():
    merchants = make_merchants()
    txns = make_txn(amount=150_000)
    result = apply_fraud_rules(txns, merchants)
    assert result.iloc[0]["transaction_status"] == "SUSPICIOUS"
    assert "HIGH_VALUE_TRANSACTION" in result.iloc[0]["fraud_reason"]


def test_cross_border_transaction_flag():
    merchants = make_merchants(country="US")
    txns = make_txn(country="IN")   # Transaction country ≠ merchant country
    result = apply_fraud_rules(txns, merchants)
    assert result.iloc[0]["transaction_status"] == "SUSPICIOUS"
    assert "CROSS_BORDER_TRANSACTION" in result.iloc[0]["fraud_reason"]


def test_crypto_high_value_flag():
    merchants = make_merchants()
    txns = make_txn(method="CRYPTO", amount=60_000)
    result = apply_fraud_rules(txns, merchants)
    assert result.iloc[0]["transaction_status"] == "SUSPICIOUS"
    assert "CRYPTO_HIGH_VALUE" in result.iloc[0]["fraud_reason"]


def test_multiple_fraud_rules_trigger():
    """A single transaction can trigger multiple rules simultaneously."""
    merchants = make_merchants(country="US")
    txns = make_txn(amount=200_000, method="CRYPTO", country="IN")
    result = apply_fraud_rules(txns, merchants)
    reason = result.iloc[0]["fraud_reason"]
    assert "HIGH_VALUE_TRANSACTION" in reason
    assert "CROSS_BORDER_TRANSACTION" in reason
    assert "CRYPTO_HIGH_VALUE" in reason


def test_rapid_transactions_flagged():
    """5 transactions within 2 minutes → all should be flagged."""
    merchants = make_merchants()
    txns = pd.DataFrame({
        "transaction_id": [f"T{i}" for i in range(5)],
        "merchant_id": ["M001"] * 5,
        "customer_id": ["C001"] * 5,          # Same customer
        "transaction_amount": [100.0] * 5,
        "transaction_time": pd.to_datetime([
            "2024-01-01 10:00:00",
            "2024-01-01 10:00:30",
            "2024-01-01 10:01:00",
            "2024-01-01 10:01:30",
            "2024-01-01 10:02:00",
        ]),
        "payment_method": ["CARD"] * 5,
        "country": ["US"] * 5,
    })
    result = apply_fraud_rules(txns, merchants)
    flagged = result[result["fraud_reason"].str.contains("RAPID_TRANSACTIONS", na=False)]
    assert len(flagged) > 0


def test_transactions_outside_window_not_flagged():
    """3 transactions spread far apart → should NOT trigger rapid flag."""
    merchants = make_merchants()
    txns = pd.DataFrame({
        "transaction_id": ["T1", "T2", "T3"],
        "merchant_id": ["M001"] * 3,
        "customer_id": ["C001"] * 3,
        "transaction_amount": [100.0] * 3,
        "transaction_time": pd.to_datetime([
            "2024-01-01 09:00:00",
            "2024-01-01 10:00:00",
            "2024-01-01 11:00:00",
        ]),
        "payment_method": ["CARD"] * 3,
        "country": ["US"] * 3,
    })
    result = apply_fraud_rules(txns, merchants)
    rapid_flagged = result[result["fraud_reason"].str.contains("RAPID_TRANSACTIONS", na=False)]
    assert len(rapid_flagged) == 0