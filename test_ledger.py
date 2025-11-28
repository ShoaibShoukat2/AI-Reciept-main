#!/usr/bin/env python3
"""
Test script for the new ledger functionality
"""

import requests
import json
import uuid

# Configuration
BASE_URL = "http://localhost:5015"
TEST_INSTANCE_ID = str(uuid.uuid4())

def test_ledger_functionality():
    print("🧪 Testing Ledger Functionality")
    print("=" * 50)
    
    # Test 1: Add income
    print("\n1. Testing Add Income...")
    income_data = {
        "description": "Salary payment",
        "amount": 5000.00,
        "category_id": 1,
        "date": "2024-01-15"
    }
    
    response = requests.post(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/income",
        json=income_data
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response Text: {response.text}")
    try:
        print(f"Response JSON: {response.json()}")
    except:
        print("Response is not JSON")
    
    # Test 2: Add manual expense
    print("\n2. Testing Add Manual Expense...")
    expense_data = {
        "description": "Grocery shopping",
        "amount": 150.75,
        "category_id": 2,
        "date": "2024-01-16"
    }
    
    response = requests.post(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/expense",
        json=expense_data
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response Text: {response.text}")
    try:
        print(f"Response JSON: {response.json()}")
    except:
        print("Response is not JSON")
    
    # Test 3: Add manual transaction (should also add to ledger)
    print("\n3. Testing Add Manual Transaction...")
    transaction_data = {
        "text": "Gas station",
        "amount": 45.50,
        "category_id": 3,
        "date": "2024-01-17"
    }
    
    response = requests.post(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/transactions",
        json=transaction_data
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response Text: {response.text}")
    try:
        print(f"Response JSON: {response.json()}")
    except:
        print("Response is not JSON")
    
    # Test 4: Get ledger balance
    print("\n4. Testing Get Ledger Balance...")
    response = requests.get(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/balance"
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response Text: {response.text}")
    try:
        print(f"Response JSON: {response.json()}")
    except:
        print("Response is not JSON")
    
    # Test 5: Get ledger transactions
    print("\n5. Testing Get Ledger Transactions...")
    response = requests.get(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/transactions"
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response Text: {response.text}")
    try:
        print(f"Response JSON: {response.json()}")
    except:
        print("Response is not JSON")
    
    # Test 6: Get only income transactions
    print("\n6. Testing Get Income Transactions Only...")
    response = requests.get(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/transactions?type=income"
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response Text: {response.text}")
    try:
        print(f"Response JSON: {response.json()}")
    except:
        print("Response is not JSON")
    
    # Test 7: Get only expense transactions
    print("\n7. Testing Get Expense Transactions Only...")
    response = requests.get(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/transactions?type=expense"
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response Text: {response.text}")
    try:
        print(f"Response JSON: {response.json()}")
    except:
        print("Response is not JSON")
    
    print("\n✅ Ledger functionality test completed!")

if __name__ == "__main__":
    test_ledger_functionality()
