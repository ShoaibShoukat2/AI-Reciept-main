import pandas as pd
import os
import json
from datetime import datetime, timedelta

def get_vendor_analytics_data(instance_id, timeframe='all', chart_type='spending'):
    """
    Generate vendor-based analytics data for charts and graphs
    
    Args:
        instance_id: The workspace/instance ID
        timeframe: 'all', 'monthly', 'weekly', 'custom'
        chart_type: 'spending', 'frequency', 'trends', 'comparison'
    
    Returns:
        Dictionary with analytics data suitable for frontend charts
    """
    
    # Load instance transaction data
    instance_csv_path = f'storage/instances/{instance_id}.csv'
    receipts_json_path = 'storage/receipts/receipts.json'
    
    if not os.path.exists(instance_csv_path):
        return {"error": f"No data found for workspace {instance_id}"}, 404
    
    # Load transaction data
    df = pd.read_csv(instance_csv_path)
    
    if df.empty:
        return {"error": "No transaction data found"}, 404
    
    # Load receipts data for vendor information
    receipts_data = []
    if os.path.exists(receipts_json_path):
        try:
            with open(receipts_json_path, 'r') as f:
                receipts_data = json.load(f)
        except json.JSONDecodeError:
            receipts_data = []
    
    # Create vendor mapping from receipts
    vendor_mapping = {}
    for receipt in receipts_data:
        if receipt.get('instance_id') == instance_id and receipt.get('receipt_id'):
            vendor_mapping[receipt['receipt_id']] = receipt.get('vendor', 'Unknown Vendor')
    
    # Add vendor information to transaction data
    df['vendor'] = df['receipt_id'].map(vendor_mapping).fillna('Unknown Vendor')
    
    # Filter by timeframe
    if timeframe != 'all':
        df = filter_by_timeframe(df, timeframe)
    
    # Generate analytics based on chart type
    if chart_type == 'spending':
        return generate_spending_analytics(df)
    elif chart_type == 'frequency':
        return generate_frequency_analytics(df)
    elif chart_type == 'trends':
        return generate_trends_analytics(df)
    elif chart_type == 'comparison':
        return generate_comparison_analytics(df)
    else:
        return generate_comprehensive_analytics(df)

def filter_by_timeframe(df, timeframe):
    """Filter data by specified timeframe"""
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df = df.dropna(subset=['date'])
    
    if timeframe == 'monthly':
        start_date = datetime.now() - timedelta(days=30)
        return df[df['date'] >= start_date]
    elif timeframe == 'weekly':
        start_date = datetime.now() - timedelta(days=7)
        return df[df['date'] >= start_date]
    elif timeframe == 'quarterly':
        start_date = datetime.now() - timedelta(days=90)
        return df[df['date'] >= start_date]
    else:
        return df

def generate_spending_analytics(df):
    """Generate spending analytics by vendor"""
    
    # Total spending by vendor
    vendor_spending = df.groupby('vendor')['amount'].agg(['sum', 'count']).reset_index()
    vendor_spending.columns = ['vendor', 'total_spent', 'transaction_count']
    vendor_spending = vendor_spending.sort_values('total_spent', ascending=False)
    
    # Prepare data for charts
    chart_data = {
        "pie_chart": {
            "labels": vendor_spending['vendor'].tolist(),
            "data": vendor_spending['total_spent'].tolist(),
            "type": "pie"
        },
        "bar_chart": {
            "labels": vendor_spending['vendor'].head(10).tolist(),
            "data": vendor_spending['total_spent'].head(10).tolist(),
            "type": "bar"
        },
        "summary": {
            "total_vendors": len(vendor_spending),
            "top_vendor": vendor_spending.iloc[0]['vendor'] if not vendor_spending.empty else "None",
            "top_vendor_spending": float(vendor_spending.iloc[0]['total_spent']) if not vendor_spending.empty else 0,
            "total_spent": float(vendor_spending['total_spent'].sum())
        },
        "detailed_data": vendor_spending.to_dict('records')
    }
    
    return chart_data

def generate_frequency_analytics(df):
    """Generate transaction frequency analytics by vendor"""
    
    # Transaction frequency by vendor
    vendor_frequency = df.groupby('vendor').size().reset_index(name='transaction_count')
    vendor_frequency = vendor_frequency.sort_values('transaction_count', ascending=False)
    
    chart_data = {
        "bar_chart": {
            "labels": vendor_frequency['vendor'].head(10).tolist(),
            "data": vendor_frequency['transaction_count'].head(10).tolist(),
            "type": "bar"
        },
        "summary": {
            "total_vendors": len(vendor_frequency),
            "most_frequent_vendor": vendor_frequency.iloc[0]['vendor'] if not vendor_frequency.empty else "None",
            "most_frequent_count": int(vendor_frequency.iloc[0]['transaction_count']) if not vendor_frequency.empty else 0,
            "total_transactions": int(vendor_frequency['transaction_count'].sum())
        },
        "detailed_data": vendor_frequency.to_dict('records')
    }
    
    return chart_data

def generate_trends_analytics(df):
    """Generate spending trends over time by vendor"""
    
    # Convert date and group by vendor and date
    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.to_period('M')
    
    vendor_trends = df.groupby(['vendor', 'month'])['amount'].sum().reset_index()
    vendor_trends['month'] = vendor_trends['month'].astype(str)
    
    # Get top 5 vendors for trend analysis
    top_vendors = df.groupby('vendor')['amount'].sum().nlargest(5).index.tolist()
    
    # Prepare trend data for each top vendor
    trend_data = {}
    for vendor in top_vendors:
        vendor_data = vendor_trends[vendor_trends['vendor'] == vendor]
        trend_data[vendor] = {
            "months": vendor_data['month'].tolist(),
            "amounts": vendor_data['amount'].tolist()
        }
    
    chart_data = {
        "line_chart": {
            "labels": sorted(vendor_trends['month'].unique().tolist()),
            "datasets": [
                {
                    "label": vendor,
                    "data": trend_data[vendor]["amounts"],
                    "borderColor": f"hsl({i * 60}, 70%, 50%)",
                    "backgroundColor": f"hsla({i * 60}, 70%, 50%, 0.1)"
                }
                for i, vendor in enumerate(top_vendors)
            ],
            "type": "line"
        },
        "summary": {
            "top_vendors": top_vendors,
            "trend_periods": len(vendor_trends['month'].unique())
        },
        "detailed_data": vendor_trends.to_dict('records')
    }
    
    return chart_data

def generate_comparison_analytics(df):
    """Generate comparison analytics between vendors"""
    
    # Calculate various metrics for each vendor
    vendor_metrics = df.groupby('vendor').agg({
        'amount': ['sum', 'mean', 'count', 'std'],
        'date': ['min', 'max']
    }).reset_index()
    
    vendor_metrics.columns = ['vendor', 'total_spent', 'avg_transaction', 'transaction_count', 'std_amount', 'first_transaction', 'last_transaction']
    
    # Calculate additional metrics
    vendor_metrics['avg_transaction'] = vendor_metrics['avg_transaction'].round(2)
    vendor_metrics['std_amount'] = vendor_metrics['std_amount'].round(2)
    vendor_metrics['total_spent'] = vendor_metrics['total_spent'].round(2)
    
    chart_data = {
        "radar_chart": {
            "labels": ["Total Spent", "Avg Transaction", "Transaction Count"],
            "datasets": [
                {
                    "label": vendor,
                    "data": [
                        float(vendor_metrics[vendor_metrics['vendor'] == vendor]['total_spent'].iloc[0]),
                        float(vendor_metrics[vendor_metrics['vendor'] == vendor]['avg_transaction'].iloc[0]),
                        float(vendor_metrics[vendor_metrics['vendor'] == vendor]['transaction_count'].iloc[0])
                    ]
                }
                for vendor in vendor_metrics['vendor'].head(5).tolist()
            ],
            "type": "radar"
        },
        "summary": {
            "total_vendors": len(vendor_metrics),
            "highest_avg_transaction": vendor_metrics.loc[vendor_metrics['avg_transaction'].idxmax(), 'vendor'],
            "most_transactions": vendor_metrics.loc[vendor_metrics['transaction_count'].idxmax(), 'vendor']
        },
        "detailed_data": vendor_metrics.to_dict('records')
    }
    
    return chart_data

def generate_comprehensive_analytics(df):
    """Generate comprehensive analytics including all chart types"""
    
    spending_data = generate_spending_analytics(df)
    frequency_data = generate_frequency_analytics(df)
    trends_data = generate_trends_analytics(df)
    comparison_data = generate_comparison_analytics(df)
    
    return {
        "spending": spending_data,
        "frequency": frequency_data,
        "trends": trends_data,
        "comparison": comparison_data,
        "summary": {
            "total_vendors": spending_data["summary"]["total_vendors"],
            "total_spent": spending_data["summary"]["total_spent"],
            "total_transactions": frequency_data["summary"]["total_transactions"]
        }
    }


def get_vendor_items_data(instance_id, vendor_name, timeframe='all', sort_by='date'):
    """
    Get all items from a specific vendor
    
    Args:
        instance_id: The workspace/instance ID
        vendor_name: Name of the vendor (URL encoded)
        timeframe: 'all', 'monthly', 'weekly', 'quarterly'
        sort_by: 'date', 'price', 'category'
    
    Returns:
        Dictionary with vendor items data
    """
    
    # URL decode vendor name
    import urllib.parse
    vendor_name = urllib.parse.unquote(vendor_name)
    
    # Load instance transaction data
    instance_csv_path = f'storage/instances/{instance_id}.csv'
    receipts_json_path = 'storage/receipts/receipts.json'
    
    if not os.path.exists(instance_csv_path):
        return {"error": f"No data found for workspace {instance_id}"}, 404
    
    # Load transaction data
    df = pd.read_csv(instance_csv_path)
    
    if df.empty:
        return {"error": "No transaction data found"}, 404
    
    # Load receipts data for vendor information
    receipts_data = []
    if os.path.exists(receipts_json_path):
        try:
            with open(receipts_json_path, 'r') as f:
                receipts_data = json.load(f)
        except json.JSONDecodeError:
            receipts_data = []
    
    # Create vendor mapping from receipts
    vendor_mapping = {}
    for receipt in receipts_data:
        if receipt.get('instance_id') == instance_id and receipt.get('receipt_id'):
            vendor_mapping[receipt['receipt_id']] = receipt.get('vendor', 'Unknown Vendor')
    
    # Add vendor information to transaction data
    df['vendor'] = df['receipt_id'].map(vendor_mapping).fillna('Unknown Vendor')
    
    # Filter by vendor
    vendor_df = df[df['vendor'] == vendor_name]
    
    if vendor_df.empty:
        return {"error": f"No data found for vendor: {vendor_name}"}, 404
    
    # Filter by timeframe
    if timeframe != 'all':
        vendor_df = filter_by_timeframe(vendor_df, timeframe)
    
    # Sort data
    if sort_by == 'price':
        vendor_df = vendor_df.sort_values('amount', ascending=False)
    elif sort_by == 'category':
        vendor_df = vendor_df.sort_values('category_id')
    else:  # date (default)
        vendor_df = vendor_df.sort_values('date', ascending=False)
    
    # Prepare response data
    items_data = {
        "vendor": vendor_name,
        "summary": {
            "total_items": len(vendor_df),
            "total_spent": float(vendor_df['amount'].sum()),
            "avg_item_price": float(vendor_df['amount'].mean()),
            "date_range": {
                "first_purchase": vendor_df['date'].min(),
                "last_purchase": vendor_df['date'].max()
            }
        },
        "items": vendor_df.to_dict('records'),
        "category_breakdown": vendor_df.groupby('category_id')['amount'].agg(['sum', 'count']).reset_index().to_dict('records'),
        "price_distribution": {
            "min_price": float(vendor_df['amount'].min()),
            "max_price": float(vendor_df['amount'].max()),
            "price_ranges": {
                "low": len(vendor_df[vendor_df['amount'] <= vendor_df['amount'].quantile(0.33)]),
                "medium": len(vendor_df[(vendor_df['amount'] > vendor_df['amount'].quantile(0.33)) & (vendor_df['amount'] <= vendor_df['amount'].quantile(0.66))]),
                "high": len(vendor_df[vendor_df['amount'] > vendor_df['amount'].quantile(0.66)])
            }
        }
    }
    
    return items_data
