#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.analytics import get_vendor_analytics_data
import json

def test_vendor_analytics():
    """Test the vendor analytics functionality"""
    
    instance_id = "test_instance"
    
    print("Testing Vendor Analytics...")
    print(f"Instance ID: {instance_id}")
    
    # Test different chart types
    chart_types = ['spending', 'frequency', 'trends', 'comparison']
    
    for chart_type in chart_types:
        print(f"\n=== Testing {chart_type.upper()} Analytics ===")
        
        try:
            result = get_vendor_analytics_data(instance_id, 'all', chart_type)
            
            if isinstance(result, tuple):
                error_msg, status_code = result
                print(f"Error: {error_msg} (Status: {status_code})")
                continue
            
            print(f"✅ {chart_type} analytics generated successfully")
            print(f"Summary: {result.get('summary', 'No summary available')}")
            
            # Show chart data structure
            if 'pie_chart' in result:
                print(f"Pie Chart: {len(result['pie_chart']['labels'])} vendors")
            if 'bar_chart' in result:
                print(f"Bar Chart: {len(result['bar_chart']['labels'])} vendors")
            if 'line_chart' in result:
                print(f"Line Chart: {len(result['line_chart']['datasets'])} vendors")
            if 'radar_chart' in result:
                print(f"Radar Chart: {len(result['radar_chart']['datasets'])} vendors")
                
        except Exception as e:
            print(f"❌ Error testing {chart_type}: {e}")
    
    # Test comprehensive analytics
    print(f"\n=== Testing COMPREHENSIVE Analytics ===")
    try:
        result = get_vendor_analytics_data(instance_id, 'all', 'comprehensive')
        
        if isinstance(result, tuple):
            error_msg, status_code = result
            print(f"Error: {error_msg} (Status: {status_code})")
        else:
            print("✅ Comprehensive analytics generated successfully")
            print(f"Summary: {result.get('summary', 'No summary available')}")
            print(f"Available sections: {list(result.keys())}")
            
    except Exception as e:
        print(f"❌ Error testing comprehensive analytics: {e}")

if __name__ == "__main__":
    test_vendor_analytics()
