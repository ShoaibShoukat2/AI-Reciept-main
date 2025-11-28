#!/usr/bin/env python3
"""
Test script for ledger deletion functionality
"""

import requests
import json
import uuid

# Configuration
BASE_URL = "http://localhost:5015"
TEST_INSTANCE_ID = str(uuid.uuid4())

def test_ledger_deletion():
    print("🧪 Testing Ledger Deletion Functionality")
    print("=" * 50)
    
    # First, add some test data
    print("\n1. Adding test income...")
    income_data = {
        "description": "Test income",
        "amount": 1000.00,
        "category_id": 1,
        "date": "2024-01-15"
    }
    
    response = requests.post(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/income",
        json=income_data
    )
    print(f"Status: {response.status_code}")
    
    # Add test expense
    print("\n2. Adding test expense...")
    expense_data = {
        "description": "Test expense",
        "amount": 50.00,
        "category_id": 2,
        "date": "2024-01-16"
    }
    
    response = requests.post(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/expense",
        json=expense_data
    )
    print(f"Status: {response.status_code}")
    
    # Check initial balance
    print("\n3. Checking initial balance...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/balance")
    print(f"Status: {response.status_code}")
    print(f"Balance: {response.json()}")
    
    # Get all transactions to see indices
    print("\n4. Getting all transactions...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/transactions")
    print(f"Status: {response.status_code}")
    transactions = response.json()
    print(f"Total transactions: {transactions['total_count']}")
    
    # Delete the first entry (index 0)
    print("\n5. Deleting first entry (index 0)...")
    response = requests.delete(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/transactions/0")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Check balance after deletion
    print("\n6. Checking balance after deletion...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/balance")
    print(f"Status: {response.status_code}")
    print(f"Balance: {response.json()}")
    
    # Get remaining transactions
    print("\n7. Getting remaining transactions...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/transactions")
    print(f"Status: {response.status_code}")
    transactions = response.json()
    print(f"Remaining transactions: {transactions['total_count']}")
    
    print("\n✅ Ledger deletion test completed!")

if __name__ == "__main__":
    test_ledger_deletion()
