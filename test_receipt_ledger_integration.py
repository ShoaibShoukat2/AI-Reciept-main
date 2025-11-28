#!/usr/bin/env python3
"""
Test script to verify receipt scanning integration with ledger
"""

import requests
import json
import uuid
import os

# Configuration
BASE_URL = "http://localhost:5015"
TEST_INSTANCE_ID = str(uuid.uuid4())

def test_receipt_ledger_integration():
    print("🧪 Testing Receipt Scanning → Ledger Integration")
    print("=" * 60)
    
    # Step 1: Check initial ledger state
    print("\n1. Checking initial ledger state...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/balance")
    print(f"Status: {response.status_code}")
    initial_balance = response.json()
    print(f"Initial Balance: {initial_balance}")
    
    # Step 2: Simulate receipt scanning by creating a mock receipt
    print("\n2. Simulating receipt scanning...")
    
    # Create a mock receipt data structure similar to what the receipt parser would return
    mock_receipt_data = {
        "receipt_id": f"test_receipt_{uuid.uuid4()}",
        "date": "2024-01-15",
        "vendor": "Test Grocery Store",
        "total": 45.75,
        "items": [
            {
                "text": "Milk",
                "price": 3.99,
                "category_id": 1
            },
            {
                "text": "Bread",
                "price": 2.49,
                "category_id": 1
            },
            {
                "text": "Apples",
                "price": 5.99,
                "category_id": 2
            },
            {
                "text": "Chicken Breast",
                "price": 12.99,
                "category_id": 3
            },
            {
                "text": "Rice",
                "price": 4.29,
                "category_id": 1
            }
        ]
    }
    
    # Step 3: Call the add_receipt_to_ledger function directly
    print("\n3. Adding receipt items to ledger...")
    from app.services.ledger import add_receipt_to_ledger
    result = add_receipt_to_ledger(TEST_INSTANCE_ID, mock_receipt_data)
    print(f"Result: {result}")
    
    # Step 4: Check ledger balance after receipt scanning
    print("\n4. Checking ledger balance after receipt scanning...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/balance")
    print(f"Status: {response.status_code}")
    new_balance = response.json()
    print(f"New Balance: {new_balance}")
    
    # Step 5: Get all ledger transactions to see the receipt items
    print("\n5. Getting all ledger transactions...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/transactions")
    print(f"Status: {response.status_code}")
    transactions = response.json()
    print(f"Total transactions: {transactions['total_count']}")
    
    # Step 6: Show receipt items in ledger
    print("\n6. Receipt items in ledger:")
    for i, entry in enumerate(transactions['entries']):
        print(f"  {i+1}. {entry['description']} - ${entry['amount']} ({entry['type']}) - Source: {entry['source']}")
    
    # Step 7: Verify only expense transactions from receipt
    print("\n7. Getting only expense transactions...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/transactions?type=expense")
    print(f"Status: {response.status_code}")
    expense_transactions = response.json()
    print(f"Expense transactions: {expense_transactions['total_count']}")
    
    # Step 8: Verify calculations
    print("\n8. Verifying calculations...")
    expected_total = sum(item['price'] for item in mock_receipt_data['items'])
    actual_total = new_balance['total_expenses']
    print(f"Expected total from receipt: ${expected_total}")
    print(f"Actual total in ledger: ${actual_total}")
    print(f"Match: {'✅' if abs(expected_total - actual_total) < 0.01 else '❌'}")
    
    # Step 9: Check that items are marked as "receipt" source
    print("\n9. Verifying receipt source marking...")
    receipt_entries = [entry for entry in transactions['entries'] if entry['source'] == 'receipt']
    print(f"Entries marked as 'receipt' source: {len(receipt_entries)}")
    print(f"Expected: {len(mock_receipt_data['items'])}")
    print(f"Match: {'✅' if len(receipt_entries) == len(mock_receipt_data['items']) else '❌'}")
    
    print("\n✅ Receipt → Ledger integration test completed!")

if __name__ == "__main__":
    test_receipt_ledger_integration()
