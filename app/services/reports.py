from flask import request,jsonify
import pandas as pd
from app.services.aggregators.items import top_items
from app.services.aggregators.category import category_totals,category_overages
from app.services.aggregators.summary import receipt_summary, daily_spend,weekly_spend,monthly_spend


def instance_report(id, period="monthly", start_str=None, end_str=None):
    import pandas as pd
    import os

    # Load CSV data with existence checks
    instance_csv_path = f'storage/instances/{id}.csv'
    budgets_csv_path = f'storage/budgets.csv'
    
    if not os.path.exists(instance_csv_path):
        return {"error": f"No data found for workspace {id}"}, 404
    
    df = pd.read_csv(instance_csv_path)
    
    # Handle budgets.csv - create empty DataFrame if it doesn't exist
    if os.path.exists(budgets_csv_path):
        bdf = pd.read_csv(budgets_csv_path)
    else:
        bdf = pd.DataFrame(columns=["instance_id", "category_id", "limit"])

    if df is None or df.empty:
        return {"error": "No data found"}, 404

    # Handle date parsing with error handling
    try:
        # Replace empty strings and 'Unknown' with today's date
        df["date"] = df["date"].replace(["", "Unknown", None], pd.Timestamp.now().strftime('%Y-%m-%d'))
        df["date"] = pd.to_datetime(df["date"], errors='coerce')
        
        # Drop rows with invalid dates if any
        df = df.dropna(subset=['date'])
        
        if df.empty:
            return {"error": "No valid data found after date parsing"}, 404
            
    except Exception as e:
        print(f"Warning: Date parsing error: {e}")
        # If date parsing fails completely, use current date for all records
        df["date"] = pd.Timestamp.now()
        print("Using current date for all records due to parsing error")

    # Filter data by period
    if period == "custom" and start_str and end_str:
        start = pd.to_datetime(start_str)
        end = pd.to_datetime(end_str)
        df = df[(df["date"] >= start) & (df["date"] <= end)]
    elif period == "weekly":
        start = df["date"].max() - pd.Timedelta(days=6)
        df = df[df["date"] >= start]
    elif period == "monthly":
        start = df["date"].max() - pd.DateOffset(months=1)
        df = df[df["date"] >= start]
    # else: use all data

    # Generate insights
    return {
        "total_spent": float(df["amount"].sum()),
        "transaction_count": len(df),
        "categories": category_totals(df, id),
        "top_items": top_items(df),
        "top_categories": category_totals(df, id),
        "category_overages": category_overages(df, bdf, id),
        "receipt_summary": receipt_summary(df, id),
        "daily_spend": daily_spend(df),
        "weekly_spend": weekly_spend(df),
        "monthly_spend": monthly_spend(df)
    }
