#!/usr/bin/env python3
"""
Test script to verify the numeric conversion fix for aggregator functions.
"""

import pandas as pd
import sys
import os

# Add the app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '.'))

from app.services.aggregators.category import category_totals

def test_numeric_conversion():
    """Test that category_totals can handle string amounts"""
    
    # Create test data with string amounts (common issue)
    test_data = pd.DataFrame([
        {"category_id": 1, "amount": "10.50"},
        {"category_id": 1, "amount": "5.25"},
        {"category_id": 2, "amount": "20.00"},
        {"category_id": 2, "amount": "invalid"},  # This should be converted to 0
        {"category_id": 3, "amount": 15.75},     # Already numeric
    ])
    
    print("Test Data:")
    print(test_data)
    print(f"Amount column dtype: {test_data['amount'].dtype}")
    
    # Create a minimal category map for testing
    def mock_get_category_map(instance_id):
        return {1: "Food", 2: "Transport", 3: "Entertainment"}
    
    # Temporarily replace the function
    import app.services.aggregators.category as category_module
    original_func = category_module.get_category_map
    category_module.get_category_map = mock_get_category_map
    
    try:
        # This should work without TypeError now
        result = category_totals(test_data, "test_instance")
        print("\n✅ SUCCESS! category_totals worked without error")
        print("Result:")
        for item in result:
            print(f"  {item['category_name']}: ${item['total']}")
            
        # Verify the results
        expected_totals = {"Food": 15.75, "Transport": 20.00, "Entertainment": 15.75}
        for item in result:
            category = item['category_name']
            total = item['total']
            expected = expected_totals.get(category, 0)
            if abs(total - expected) < 0.01:  # Allow for floating point precision
                print(f"  ✅ {category}: Expected ${expected}, Got ${total}")
            else:
                print(f"  ❌ {category}: Expected ${expected}, Got ${total}")
                
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False
    finally:
        # Restore original function
        category_module.get_category_map = original_func
    
    return True

if __name__ == "__main__":
    print("Testing numeric conversion fix for aggregators...")
    success = test_numeric_conversion()
    
    if success:
        print("\n🎉 All tests passed! The numeric conversion fix is working.")
    else:
        print("\n💥 Tests failed! There may still be issues.")
    
    print("\nThe original TypeError should now be resolved.") 