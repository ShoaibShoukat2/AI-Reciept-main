import pandas as pd
import os
import datetime
from app.utils.query_transactions import get_category_map


def add_ledger_entry(instance_id, entry_data):
    """Add a ledger entry (income or expense)"""
    ledger_path = f"storage/ledger/{instance_id}.csv"
    
    # Validate required fields
    required_fields = ['description', 'amount', 'type']
    for field in required_fields:
        if field not in entry_data:
            return {"error": f"Missing required field: {field}"}, 400
    
    # Validate type
    if entry_data['type'] not in ['income', 'expense']:
        return {"error": "Type must be 'income' or 'expense'"}, 400
    
    try:
        # Validate amount is numeric and positive
        amount = float(entry_data['amount'])
        if amount <= 0:
            return {"error": "Amount must be greater than 0"}, 400
    except (ValueError, TypeError):
        return {"error": "Amount must be a valid number"}, 400
    
    # Validate category_id if provided
    category_id = entry_data.get('category_id')
    if category_id is not None:
        try:
            category_id = int(category_id)
        except (ValueError, TypeError):
            return {"error": "Category ID must be a valid integer"}, 400
    
    # Use provided date or current date
    entry_date = entry_data.get('date')
    if not entry_date:
        entry_date = datetime.datetime.now().strftime('%Y-%m-%d')
    else:
        # Validate date format
        try:
            datetime.datetime.strptime(entry_date, '%Y-%m-%d')
        except ValueError:
            return {"error": "Date must be in YYYY-MM-DD format"}, 400
    
    # Create ledger entry
    new_entry = {
        "date": entry_date,
        "description": entry_data['description'].strip(),
        "amount": amount,
        "type": entry_data['type'],
        "category_id": category_id,
        "source": entry_data.get('source', 'manual'),
        "reference_id": entry_data.get('reference_id', '')
    }
    
    try:
        # Ensure storage directory exists
        os.makedirs(os.path.dirname(ledger_path), exist_ok=True)
        
        # Check if CSV exists
        file_exists = os.path.exists(ledger_path)
        
        # Append to CSV
        df = pd.DataFrame([new_entry])
        df.to_csv(ledger_path, mode='a', header=not file_exists, index=False)
        
        # Get category name for response
        categories = get_category_map(instance_id)
        category_name = categories.get(category_id, "Uncategorized") if category_id else "Uncategorized"
        
        return {
            "message": f"Ledger entry added successfully",
            "entry": {
                "date": entry_date,
                "description": new_entry['description'],
                "amount": amount,
                "type": entry_data['type'],
                "category": category_name,
                "category_id": category_id,
                "source": new_entry['source'],
                "reference_id": new_entry['reference_id']
            }
        }, 201
        
    except Exception as e:
        return {"error": f"Failed to add ledger entry: {str(e)}"}, 500


def get_ledger_balance(instance_id):
    """Get current ledger balance and summary"""
    ledger_path = f"storage/ledger/{instance_id}.csv"
    
    if not os.path.exists(ledger_path):
        return {
            "total_income": 0.0,
            "total_expenses": 0.0,
            "balance": 0.0,
            "entries_count": 0
        }
    
    try:
        df = pd.read_csv(ledger_path)
        
        # Calculate totals
        income_df = df[df['type'] == 'income']
        expense_df = df[df['type'] == 'expense']
        
        total_income = float(income_df['amount'].sum()) if not income_df.empty else 0.0
        total_expenses = float(expense_df['amount'].sum()) if not expense_df.empty else 0.0
        balance = total_income - total_expenses
        
        return {
            "total_income": round(total_income, 2),
            "total_expenses": round(total_expenses, 2),
            "balance": round(balance, 2),
            "entries_count": len(df)
        }
        
    except Exception as e:
        return {"error": f"Failed to get ledger balance: {str(e)}"}, 500


def get_ledger_transactions(instance_id, limit=50, offset=0, entry_type=None):
    """Get ledger transactions with optional filtering"""
    ledger_path = f"storage/ledger/{instance_id}.csv"
    
    if not os.path.exists(ledger_path):
        return {"entries": [], "total_count": 0, "offset": offset, "limit": limit}, 200
    
    try:
        # Get category map
        categories = get_category_map(instance_id)
        
        # Read CSV
        df = pd.read_csv(ledger_path)
        
        # Apply type filter if specified
        if entry_type and entry_type in ['income', 'expense']:
            df = df[df['type'] == entry_type]
        
        # Apply pagination
        total_count = len(df)
        paginated_df = df.iloc[offset:offset + limit]
        
        # Format response
        entries = []
        for _, row in paginated_df.iterrows():
            category_name = categories.get(row['category_id'], "Uncategorized") if pd.notna(row['category_id']) else "Uncategorized"
            entries.append({
                "date": row["date"],
                "description": row["description"],
                "amount": float(row["amount"]),
                "type": row["type"],
                "category": category_name,
                "category_id": int(row["category_id"]) if pd.notna(row["category_id"]) else None,
                "source": row["source"],
                "reference_id": row["reference_id"] if pd.notna(row["reference_id"]) else ""
            })
        
        return {
            "entries": entries,
            "total_count": total_count,
            "offset": offset,
            "limit": limit
        }, 200
        
    except Exception as e:
        return {"error": f"Failed to get ledger transactions: {str(e)}"}, 500


def delete_ledger_entry(instance_id, entry_index):
    """Delete a specific ledger entry by its index"""
    ledger_path = f"storage/ledger/{instance_id}.csv"
    
    if not os.path.exists(ledger_path):
        return {"error": f"No ledger entries found for instance {instance_id}"}, 404
    
    try:
        # Read the CSV
        df = pd.read_csv(ledger_path)
        
        # Check if entry_index is valid
        if entry_index < 0 or entry_index >= len(df):
            return {"error": f"Entry index {entry_index} is out of range (0-{len(df)-1})"}, 400
        
        # Get entry details before deletion
        deleted_entry = df.iloc[entry_index].to_dict()
        
        # Remove the row
        df = df.drop(df.index[entry_index])
        
        # Save back to CSV
        df.to_csv(ledger_path, index=False)
        
        return {
            "message": "Ledger entry deleted successfully",
            "deleted_entry": {
                "index": entry_index,
                "description": deleted_entry.get("description"),
                "amount": deleted_entry.get("amount"),
                "type": deleted_entry.get("type"),
                "date": deleted_entry.get("date"),
                "source": deleted_entry.get("source")
            },
            "remaining_count": len(df)
        }, 200
        
    except Exception as e:
        return {"error": f"Failed to delete ledger entry: {str(e)}"}, 500


def delete_ledger_entry_by_reference(instance_id, reference_id, description, amount):
    """Delete a ledger entry by matching reference_id, description, and amount"""
    ledger_path = f"storage/ledger/{instance_id}.csv"
    
    if not os.path.exists(ledger_path):
        return  # No ledger to delete from
    
    try:
        # Read the CSV
        df = pd.read_csv(ledger_path)
        
        # Find matching entry
        mask = (
            (df['reference_id'] == reference_id) & 
            (df['description'] == description) & 
            (df['amount'] == float(amount)) &
            (df['type'] == 'expense')
        )
        
        if mask.any():
            # Remove the matching row
            df = df[~mask]
            df.to_csv(ledger_path, index=False)
            
    except Exception as e:
        print(f"Warning: Failed to delete ledger entry by reference: {str(e)}")
        # Don't fail the main operation if ledger deletion fails


def delete_ledger_entries_by_reference(instance_id, reference_id):
    """Delete all ledger entries with a specific reference_id"""
    ledger_path = f"storage/ledger/{instance_id}.csv"
    
    if not os.path.exists(ledger_path):
        return  # No ledger to delete from
    
    try:
        # Read the CSV
        df = pd.read_csv(ledger_path)
        
        # Find matching entries
        mask = (df['reference_id'] == reference_id) & (df['type'] == 'expense')
        
        if mask.any():
            # Remove the matching rows
            df = df[~mask]
            df.to_csv(ledger_path, index=False)
            
    except Exception as e:
        print(f"Warning: Failed to delete ledger entries by reference: {str(e)}")
        # Don't fail the main operation if ledger deletion fails


def add_receipt_to_ledger(instance_id, receipt_data):
    """Add receipt items to ledger as expenses"""
    ledger_path = f"storage/ledger/{instance_id}.csv"
    
    try:
        # Ensure storage directory exists
        os.makedirs(os.path.dirname(ledger_path), exist_ok=True)
        
        # Check if CSV exists
        file_exists = os.path.exists(ledger_path)
        
        # Prepare ledger entries for each item
        ledger_entries = []
        receipt_date = receipt_data.get("date")
        if not receipt_date:
            receipt_date = datetime.datetime.now().strftime('%Y-%m-%d')
        
        for item in receipt_data.get("items", []):
            ledger_entries.append({
                "date": receipt_date,
                "description": item.get("text", "Unknown item"),
                "amount": float(item.get("price", 0)),
                "type": "expense",
                "category_id": item.get("category_id"),
                "source": "receipt",
                "reference_id": receipt_data.get("receipt_id", "")
            })
        
        if ledger_entries:
            # Append to CSV
            df = pd.DataFrame(ledger_entries)
            df.to_csv(ledger_path, mode='a', header=not file_exists, index=False)
        
        return {"message": f"Added {len(ledger_entries)} items to ledger"}, 200
        
    except Exception as e:
        return {"error": f"Failed to add receipt to ledger: {str(e)}"}, 500
