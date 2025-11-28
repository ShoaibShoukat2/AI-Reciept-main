# Ledger System Guide

## Overview

The ledger system provides a unified view of all cash flow (income and expenses) for each workspace instance. It integrates seamlessly with the existing receipt scanner and transaction management system.

## Features

- **Cash In (Income)**: Track money received
- **Cash Out (Expenses)**: Track money spent (both from receipts and manual entries)
- **Running Balance**: Real-time calculation of income minus expenses
- **Integrated Tracking**: All existing receipt scans and manual transactions automatically appear in the ledger
- **Categorization**: Support for categorizing both income and expenses

## API Endpoints

### 1. Add Income Entry
```
POST /v1/instances/{instance_id}/ledger/income
```

**Request Body:**
```json
{
    "description": "Salary payment",
    "amount": 5000.00,
    "category_id": 1,
    "date": "2024-01-15"
}
```

**Note:** No authentication required - security is handled via instance_id isolation.

### 2. Add Manual Expense Entry
```
POST /v1/instances/{instance_id}/ledger/expense
```

**Request Body:**
```json
{
    "description": "Grocery shopping",
    "amount": 150.75,
    "category_id": 2,
    "date": "2024-01-16"
}
```

### 3. Get Ledger Balance
```
GET /v1/instances/{instance_id}/ledger/balance
```

**Response:**
```json
{
    "total_income": 5000.00,
    "total_expenses": 196.25,
    "balance": 4803.75,
    "entries_count": 3
}
```

### 4. Get Ledger Transactions
```
GET /v1/instances/{instance_id}/ledger/transactions
```

**Query Parameters:**
- `limit` (optional): Number of entries to return (default: 50)
- `offset` (optional): Number of entries to skip (default: 0)
- `type` (optional): Filter by "income" or "expense"

**Response:**
```json
{
    "entries": [
        {
            "date": "2024-01-15",
            "description": "Salary payment",
            "amount": 5000.00,
            "type": "income",
            "category": "Salary",
            "category_id": 1,
            "source": "manual",
            "reference_id": ""
        },
        {
            "date": "2024-01-16",
            "description": "Grocery shopping",
            "amount": 150.75,
            "type": "expense",
            "category": "Food",
            "category_id": 2,
            "source": "manual",
            "reference_id": ""
        }
    ],
    "total_count": 2,
    "offset": 0,
    "limit": 50
}
```

### 5. Delete Ledger Entry
```
DELETE /v1/instances/{instance_id}/ledger/transactions/{entry_index}
```

## Integration with Existing System

### Receipt Scanning
When you scan a receipt:
1. Items are added to the transactions CSV (existing behavior)
2. **NEW**: Items are automatically added to the ledger as expenses with `source: "receipt"`

### Manual Transactions
When you add a manual transaction:
1. Transaction is added to the transactions CSV (existing behavior)
2. **NEW**: Transaction is automatically added to the ledger as an expense with `source: "manual"`

### Deletion
When you delete a transaction or receipt:
1. Items are removed from the transactions CSV (existing behavior)
2. **NEW**: Corresponding entries are automatically removed from the ledger

## Data Structure

### Ledger CSV Format
Each instance has its own ledger file: `storage/ledger/{instance_id}.csv`

**Columns:**
- `date`: Transaction date (YYYY-MM-DD)
- `description`: Description of the transaction
- `amount`: Transaction amount (positive number)
- `type`: "income" or "expense"
- `category_id`: Category ID (optional)
- `source`: "manual" or "receipt"
- `reference_id`: Reference to original transaction/receipt ID

## Example Usage

### Complete Workflow

1. **Add Income:**
```bash
curl -X POST http://localhost:5015/v1/instances/your-instance-id/ledger/income \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Freelance payment",
    "amount": 2500.00,
    "category_id": 1
  }'
```

2. **Scan Receipt** (existing functionality - automatically adds to ledger)

3. **Add Manual Expense:**
```bash
curl -X POST http://localhost:5015/v1/instances/your-instance-id/ledger/expense \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Coffee shop",
    "amount": 4.50,
    "category_id": 3
  }'
```

4. **Check Balance:**
```bash
curl -X GET http://localhost:5015/v1/instances/your-instance-id/ledger/balance
```

5. **View All Transactions:**
```bash
curl -X GET http://localhost:5015/v1/instances/your-instance-id/ledger/transactions
```

## Testing

Run the test script to verify functionality:
```bash
python test_ledger.py
```

## Notes

- All existing functionality remains unchanged
- The ledger system is additive and doesn't affect current receipt scanning or transaction management
- Ledger entries are automatically synchronized with the main transaction system
- Categories work the same way as in the existing system
- The balance calculation is real-time and includes all income and expenses
