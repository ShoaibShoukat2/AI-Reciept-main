#!/usr/bin/env python3
"""
Test script to verify category system works for frontend dropdown
"""

import requests
import json
import uuid

# Configuration
BASE_URL = "http://localhost:5015"
# Use an existing workspace ID from the system
TEST_INSTANCE_ID = "179a46bf-b83e-418a-b1cc-32ae4c62a37b"

def test_frontend_categories():
    print("🏷️ Testing Frontend Category System")
    print("=" * 50)
    
    # Step 1: Check if categories exist initially
    print("\n1. Checking initial categories...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/categories")
    print(f"Status: {response.status_code}")
    categories = response.json()
    print(f"Initial categories: {categories}")
    
    # Step 2: Add a custom category (frontend could have "Add Category" button)
    print("\n2. Adding custom category...")
    new_category_data = {"name": "Education"}
    response = requests.post(
        f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/categories",
        json=new_category_data
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Added custom category: {result}")
    
    # Step 3: Get updated categories for dropdown
    print("\n3. Getting updated categories for dropdown...")
    response = requests.get(f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/categories")
    print(f"Status: {response.status_code}")
    categories = response.json()
    print(f"Updated categories: {categories}")
    
    # Step 4: Test adding ledger entry with category from dropdown
    print("\n4. Testing ledger entry with category from dropdown...")
    if categories.get('categories'):
        first_category = categories['categories'][0]
        category_id = first_category['id']
        category_name = first_category['name']
        
        income_data = {
            "description": "Salary payment",
            "amount": 5000.00,
            "category_id": category_id,
            "date": "2024-01-15"
        }
        
        response = requests.post(
            f"{BASE_URL}/v1/instances/{TEST_INSTANCE_ID}/ledger/income",
            json=income_data
        )
        print(f"Status: {response.status_code}")
        if response.status_code == 201:
            print(f"✅ Successfully added income with category: {category_name}")
    
    # Step 5: Show how frontend would use this data
    print("\n5. Frontend Usage Example:")
    print("   Frontend would:")
    print("   1. Call GET /v1/instances/{id}/categories to get dropdown options")
    print("   2. Populate dropdown with categories")
    print("   3. When user selects category, use category.id for API calls")
    print("   4. Optionally allow adding new categories")
    
    print("\n✅ Frontend category system test completed!")

if __name__ == "__main__":
    test_frontend_categories()
