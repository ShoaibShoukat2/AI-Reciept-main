#!/usr/bin/env python3
"""
Simple test script for the new ledger functionality
"""

import requests
import json
import uuid

# Configuration
BASE_URL = "http://localhost:5015"
TEST_INSTANCE_ID = str(uuid.uuid4())

def test_ledger_basic():
    print("🧪 Testing Ledger Basic Functionality")
    print("=" * 50)
    
    # Test 1: Get ledger balance (should work without auth)
    print("\n1. Testing Get Ledger Balance (no auth)...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/balance")
    
    print(f"Status: {response.status_code}")
    print(f"Response Text: {response.text}")
    try:
        print(f"Response JSON: {response.json()}")
    except:
        print("Response is not JSON")
    
    # Test 2: Get ledger transactions (should work without auth)
    print("\n2. Testing Get Ledger Transactions (no auth)...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/transactions")
    
    print(f"Status: {response.status_code}")
    print(f"Response Text: {response.text}")
    try:
        print(f"Response JSON: {response.json()}")
    except:
        print("Response is not JSON")
    
    # Test 3: Try to add income without auth (should fail)
    print("\n3. Testing Add Income (no auth - should fail)...")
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
    
    print("\n✅ Basic ledger functionality test completed!")

if __name__ == "__main__":
    test_ledger_basic()
