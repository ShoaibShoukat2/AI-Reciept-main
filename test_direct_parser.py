#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.utils.reciept_parser import reciept_parser

def test_direct_parser():
    """Test the receipt parser directly to check for rounding issues"""
    
    # Test with the test.jpg file
    img_id = "test-new-receipt.jpg"
    instance_id = "test_instance"
    
    print("Testing receipt parser directly...")
    print(f"Image: {img_id}")
    print(f"Instance ID: {instance_id}")
    
    try:
        result = reciept_parser(img_id, instance_id)
        
        if "error" in result:
            print(f"Error: {result['error']}")
            return
        
        print("\n=== PARSED RECEIPT ===")
        print(f"Vendor: {result.get('vendor', 'Unknown')}")
        print(f"Date: {result.get('date', 'Unknown')}")
        print(f"Total: {result.get('total', 'Unknown')}")
        
        if "items" in result:
            print("\n=== ITEMS ===")
            total_calculated = 0
            for i, item in enumerate(result["items"], 1):
                price = item.get("price", 0)
                total_calculated += price
                category = item.get("category_id", item.get("category_name", "Unknown"))
                print(f"{i}. {item.get('text', 'Unknown')} - ${price:.2f} - {category}")
            
            print(f"\n=== PRICE ANALYSIS ===")
            print(f"Calculated Total: ${total_calculated:.2f}")
            print(f"Reported Total: ${result.get('total', 0):.2f}")
            
            if "total" in result:
                difference = abs(total_calculated - result["total"])
                print(f"Difference: ${difference:.2f}")
                
                if difference > 0.01:  # More than 1 cent difference
                    print(f"⚠️  WARNING: Large price discrepancy detected!")
                    print(f"   Items sum to ${total_calculated:.2f} but receipt shows ${result['total']:.2f}")
                    print(f"   This suggests the AI is misreading the total amount on the receipt.")
                else:
                    print("✅ Prices match correctly")
            
            if "total_warning" in result:
                print(f"\n⚠️  {result['total_warning']}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_direct_parser()
