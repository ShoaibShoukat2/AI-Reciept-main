#!/usr/bin/env python3
"""
Test script to demonstrate the category system
"""

import requests
import json
import uuid

# Configuration
BASE_URL = "http://localhost:5015"
TEST_INSTANCE_ID = str(uuid.uuid4())

def test_category_system():
    print("🏷️ Testing Category System")
    print("=" * 50)
    
    # Step 1: Check if categories exist initially
    print("\n1. Checking initial categories...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/categories")
    print(f"Status: {response.status_code}")
    try:
        categories = response.json()
        print(f"Initial categories: {categories}")
    except:
        print("No categories found initially")
    
    # Step 2: Initialize categories (bulk add)
    print("\n2. Initializing categories (bulk add)...")
    init_data = {
        "categories": "Food, Transportation, Entertainment, Shopping, Utilities, Healthcare"
    }
    response = requests.post(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/initialize",
        json=init_data
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Added categories: {result}")
    
    # Step 3: Get categories after initialization
    print("\n3. Getting categories after initialization...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/categories")
    print(f"Status: {response.status_code}")
    categories = response.json()
    print(f"Available categories: {categories}")
    
    # Step 4: Add a single category
    print("\n4. Adding a single category...")
    new_category_data = {"name": "Education"}
    response = requests.post(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/categories",
        json=new_category_data
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Added category: {result}")
        education_id = result.get("id")
    
    # Step 5: Test adding ledger entries with categories
    print("\n5. Testing ledger entries with categories...")
    
    # Add income with category
    income_data = {
        "description": "Freelance payment",
        "amount": 1000.00,
        "category_id": 1,  # Using category ID 1 (Food)
        "date": "2024-01-15"
    }
    response = requests.post(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/income",
        json=income_data
    )
    print(f"Income with category Status: {response.status_code}")
    
    # Add expense with category
    expense_data = {
        "description": "Grocery shopping",
        "amount": 150.75,
        "category_id": 1,  # Using category ID 1 (Food)
        "date": "2024-01-16"
    }
    response = requests.post(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/expense",
        json=expense_data
    )
    print(f"Expense with category Status: {response.status_code}")
    
    # Add expense without category (should work)
    expense_no_category = {
        "description": "Cash payment",
        "amount": 25.00,
        "date": "2024-01-17"
        # No category_id specified
    }
    response = requests.post(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/expense",
        json=expense_no_category
    )
    print(f"Expense without category Status: {response.status_code}")
    
    # Step 6: Check ledger transactions to see categories
    print("\n6. Checking ledger transactions with categories...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/transactions")
    print(f"Status: {response.status_code}")
    transactions = response.json()
    
    print("\nTransaction details:")
    for i, entry in enumerate(transactions['entries']):
        category_info = f"Category: {entry.get('category', 'None')} (ID: {entry.get('category_id', 'None')})"
        print(f"  {i+1}. {entry['description']} - ${entry['amount']} - {category_info}")
    
    # Step 7: Test category filtering
    print("\n7. Testing category filtering...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/transactions?type=expense")
    print(f"Status: {response.status_code}")
    expense_transactions = response.json()
    
    print(f"\nExpense transactions by category:")
    for entry in expense_transactions['entries']:
        category_name = entry.get('category', 'Uncategorized')
        print(f"  - {entry['description']}: {category_name}")
    
    print("\n✅ Category system test completed!")

if __name__ == "__main__":
    test_category_system()
