#!/usr/bin/env python3
import requests
import json
import os

def test_receipt_parser():
    """Test the receipt parser API to check for rounding issues"""
    
    # Test the API endpoint
    url = "http://192.168.100.186:5015/v1/reciepts"
    
    # Check if test.jpg exists
    if not os.path.exists("test.jpg"):
        print("Error: test.jpg not found")
        return
    
    try:
        with open("test.jpg", "rb") as f:
            files = {"reciept": f}
            data = {"instance_id": "test_instance"}
            headers = {"Authorization": "Bearer test_token"}
            
            print("Testing receipt parser API...")
            response = requests.post(url, files=files, data=data, headers=headers)
            
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            
            if response.status_code == 200:
                result = response.json()
                print("\n=== PARSED RECEIPT ===")
                print(json.dumps(result, indent=2))
                
                # Check for potential rounding issues
                if "items" in result:
                    print("\n=== PRICE ANALYSIS ===")
                    total_calculated = 0
                    for item in result["items"]:
                        price = item.get("price", 0)
                        total_calculated += price
                        print(f"Item: {item.get('text', 'Unknown')} - Price: {price}")
                    
                    print(f"Calculated Total: {total_calculated}")
                    print(f"Reported Total: {result.get('total', 'N/A')}")
                    
                    if "total" in result:
                        difference = abs(total_calculated - result["total"])
                        if difference > 0.01:  # More than 1 cent difference
                            print(f"⚠️  WARNING: Price mismatch detected! Difference: {difference}")
                        else:
                            print("✅ Prices match correctly")
                
    except Exception as e:
        print(f"Error testing API: {e}")

if __name__ == "__main__":
    test_receipt_parser()
