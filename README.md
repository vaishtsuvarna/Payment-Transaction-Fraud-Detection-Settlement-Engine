# Payment Transaction Fraud Detection & Settlement Engine

A Python-based engine that validates payment transactions, detects fraud using rule-based logic, and generates settlement reports.

---

## Project Structure

```
project/
├── data/
│   ├── merchants.csv
│   └── transactions.csv
├── src/
│   ├── loader.py
│   ├── validator.py
│   ├── fraud_engine.py
│   ├── settlement_engine.py
│   ├── reporter.py
│   ├── main.py
│   └── api.py
├── tests/
│   ├── test_validator.py
│   ├── test_fraud_engine.py
│   └── test_settlement_engine.py
├── logs/
│   └── fraud_engine.log
├── outputs/
│   ├── processed_transactions.csv
│   ├── merchant_settlement_report.csv
│   └── fraud_summary.json
├── conftest.py
└── README.md
```

---

## Business Rules

### Transaction Validation
Transactions are rejected if:
- Merchant ID does not exist in merchants.csv
- Merchant status is BLOCKED
- Transaction amount is zero or negative
- Transaction timestamp is invalid or missing

### Fraud Detection Rules

| Rule | Condition | Flag |
|------|-----------|------|
| High Value | amount > 100,000 | `HIGH_VALUE_TRANSACTION` |
| Cross Border | transaction country ≠ merchant country | `CROSS_BORDER_TRANSACTION` |
| Rapid Transactions | same customer makes more than 3 transactions within 2 minutes | `RAPID_TRANSACTIONS` |
| Crypto High Value | payment method is CRYPTO and amount > 50,000 | `CRYPTO_HIGH_VALUE` |

A transaction is marked `SUSPICIOUS` if any rule triggers. Multiple rules can trigger on the same transaction.

### Settlement
Only `VALID` transactions are included in settlement. Settlement amount = sum of all valid transaction amounts per merchant.

---

## Output Files

| File | Description |
|------|-------------|
| `processed_transactions.csv` | All valid transactions with fraud flags and status |
| `merchant_settlement_report.csv` | Per-merchant totals and settlement amounts |
| `fraud_summary.json` | Overall fraud metrics for the batch |

---

## How to Run

### Install dependencies
```bash
pip install pandas pytest pytest-cov fastapi uvicorn
```

### Run the batch engine
```bash
python src/main.py
```

### Run unit tests
```bash
pytest tests/ -v
```

### Run with coverage
```bash
pytest tests/ --cov=src --cov-report=term-missing
```

---

## FastAPI (Extra feature)

In addition to batch processing, the engine exposes a REST API so transactions can be checked in real time without running the full batch pipeline.

### Start the API server
```bash
uvicorn src.api:app --reload
```

### Available Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Check if server is running |
| POST | `/check-transaction` | Submit one transaction, get fraud decision instantly |
| GET | `/merchant/{merchant_id}` | Get fraud and settlement summary for a merchant |
| GET | `/fraud-summary` | Get overall fraud stats from last batch |

### Interactive API docs
Once the server is running, visit:
```
http://localhost:8000/docs
```
FastAPI auto-generates a UI where you can test all endpoints directly in the browser.

---

## Assumptions

- `transaction_time` is in a format parseable by pandas (e.g. `2024-01-01 10:00:00`)
- Country codes are compared case-insensitively
- A transaction can trigger multiple fraud rules at the same time
- The rapid transaction window is inclusive on both ends
- Only transactions in the current batch are considered for rapid transaction detection

## Edge Cases Handled

- Unknown merchant IDs — rejected and logged
- Blocked merchants — rejected and logged
- Zero or negative amounts — rejected and logged
- Unparseable timestamps — rejected and logged
- Empty transaction file — graceful exit with log message
- Multiple fraud reasons per transaction — stored as comma-separated values
- Application does not crash on bad data
