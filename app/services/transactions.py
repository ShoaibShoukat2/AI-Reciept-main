import pandas as pd
import csv
import os
import datetime
from collections import defaultdict
from app.utils.query_transactions import query_transactions, get_category_map


def list_transactions(instance_id):
    transactions = query_transactions(instance_id)
    return transactions


def add_manual_transaction(instance_id, transaction_data):
    """Add a manual transaction to the instance CSV and ledger"""
    csv_path = f"storage/instances/{instance_id}.csv"
    
    # Validate required fields
    required_fields = ['text', 'amount', 'category_id']
    for field in required_fields:
        if field not in transaction_data:
            return {"error": f"Missing required field: {field}"}, 400
    
    try:
        # Validate amount is numeric
        amount = float(transaction_data['amount'])
        if amount <= 0:
            return {"error": "Amount must be greater than 0"}, 400
    except (ValueError, TypeError):
        return {"error": "Amount must be a valid number"}, 400
    
    try:
        # Validate category_id is numeric
        category_id = int(transaction_data['category_id'])
    except (ValueError, TypeError):
        return {"error": "Category ID must be a valid integer"}, 400
    
    # Use provided date or current date
    transaction_date = transaction_data.get('date')
    if not transaction_date:
        transaction_date = datetime.datetime.now().strftime('%Y-%m-%d')
    else:
        # Validate date format
        try:
            datetime.datetime.strptime(transaction_date, '%Y-%m-%d')
        except ValueError:
            return {"error": "Date must be in YYYY-MM-DD format"}, 400
    
    # Create transaction row
    new_transaction = {
        "date": transaction_date,
        "text": transaction_data['text'].strip(),
        "amount": amount,
        "category_id": category_id,
        "receipt_id": transaction_data.get('receipt_id', 'manual_entry')
    }
    
    try:
        # Ensure storage directory exists
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        
        # Check if CSV exists
        file_exists = os.path.exists(csv_path)
        
        # Append to CSV
        df = pd.DataFrame([new_transaction])
        df.to_csv(csv_path, mode='a', header=not file_exists, index=False)
        
        # Add to ledger as expense
        from app.services.ledger import add_ledger_entry
        ledger_data = {
            'description': new_transaction['text'],
            'amount': amount,
            'type': 'expense',
            'category_id': category_id,
            'date': transaction_date,
            'source': 'manual',
            'reference_id': new_transaction['receipt_id']
        }
        add_ledger_entry(instance_id, ledger_data)
        
        # Get category name for response
        categories = get_category_map(instance_id)
        category_name = categories.get(category_id, "Unknown")
        
        return {
            "message": "Transaction added successfully",
            "transaction": {
                "date": transaction_date,
                "text": new_transaction['text'],
                "amount": amount,
                "category": category_name,
                "category_id": category_id,
                "receipt_id": new_transaction['receipt_id']
            }
        }, 201
        
    except Exception as e:
        return {"error": f"Failed to add transaction: {str(e)}"}, 500


def delete_transaction(instance_id, transaction_index):
    """Delete a specific transaction by its row index in the CSV and from ledger"""
    csv_path = f"storage/instances/{instance_id}.csv"
    
    if not os.path.exists(csv_path):
        return {"error": f"No transactions found for instance {instance_id}"}, 404
    
    try:
        # Read the CSV
        df = pd.read_csv(csv_path)
        
        # Check if transaction_index is valid
        if transaction_index < 0 or transaction_index >= len(df):
            return {"error": f"Transaction index {transaction_index} is out of range (0-{len(df)-1})"}, 400
        
        # Get transaction details before deletion
        deleted_transaction = df.iloc[transaction_index].to_dict()
        
        # Remove the row
        df = df.drop(df.index[transaction_index])
        
        # Save back to CSV
        df.to_csv(csv_path, index=False)
        
        # Remove from ledger if it exists
        from app.services.ledger import delete_ledger_entry_by_reference
        delete_ledger_entry_by_reference(instance_id, deleted_transaction.get("receipt_id"), deleted_transaction.get("text"), deleted_transaction.get("amount"))
        
        return {
            "message": "Transaction deleted successfully",
            "deleted_transaction": {
                "index": transaction_index,
                "text": deleted_transaction.get("text"),
                "amount": deleted_transaction.get("amount"),
                "date": deleted_transaction.get("date"),
                "receipt_id": deleted_transaction.get("receipt_id")
            },
            "remaining_count": len(df)
        }, 200
        
    except Exception as e:
        return {"error": f"Failed to delete transaction: {str(e)}"}, 500


def delete_receipt_transactions(instance_id, receipt_id):
    """Delete all transactions associated with a specific receipt"""
    csv_path = f"storage/instances/{instance_id}.csv"
    
    if not os.path.exists(csv_path):
        return {"error": f"No transactions found for instance {instance_id}"}, 404
    
    try:
        # Read the CSV
        df = pd.read_csv(csv_path)
        
        # Find transactions for this receipt
        receipt_mask = df["receipt_id"] == receipt_id
        receipt_transactions = df[receipt_mask]
        
        if receipt_transactions.empty:
            return {"error": f"No transactions found for receipt {receipt_id}"}, 404
        
        deleted_count = len(receipt_transactions)
        deleted_items = receipt_transactions[["text", "amount", "date"]].to_dict('records')
        
        # Remove all transactions for this receipt
        df = df[~receipt_mask]
        
        # Save back to CSV
        df.to_csv(csv_path, index=False)
        
        # Remove from ledger
        from app.services.ledger import delete_ledger_entries_by_reference
        delete_ledger_entries_by_reference(instance_id, receipt_id)
        
        return {
            "message": f"All transactions for receipt {receipt_id} deleted successfully",
            "receipt_id": receipt_id,
            "deleted_count": deleted_count,
            "deleted_items": deleted_items,
            "remaining_count": len(df)
        }, 200
        
    except Exception as e:
        return {"error": f"Failed to delete receipt transactions: {str(e)}"}, 500


def get_transactions_with_indices(instance_id, limit=50, offset=0):
    """Get transactions with their CSV row indices for easier deletion"""
    csv_path = f"storage/instances/{instance_id}.csv"
    
    if not os.path.exists(csv_path):
        return {"error": f"No transactions found for instance {instance_id}"}, 404
    
    try:
        # Get category map
        categories = get_category_map(instance_id)
        
        # Read CSV
        df = pd.read_csv(csv_path)
        
        # Apply pagination
        total_count = len(df)
        paginated_df = df.iloc[offset:offset + limit]
        
        # Format response with row indices
        transactions = []
        for actual_index, (_, row) in enumerate(paginated_df.iterrows(), start=offset):
            category_name = categories.get(row['category_id'], "Unknown")
            transactions.append({
                "index": actual_index,  # This is the CSV row index for deletion
                "date": row["date"],
                "text": row["text"],
                "amount": row["amount"],
                "category": category_name,
                "category_id": row["category_id"],
                "receipt_id": row["receipt_id"]
            })
        
        return {
            "transactions": transactions,
            "total_count": total_count,
            "offset": offset,
            "limit": limit
        }, 200
        
    except Exception as e:
        return {"error": f"Failed to get transactions: {str(e)}"}, 500


def create_or_update_budget(instance_id, category_id, limit):
    file_path = "storage/budgets.csv"
    
    # Ensure storage directory exists
    os.makedirs("storage", exist_ok=True)

    # If file doesn't exist, create it
    if not os.path.exists(file_path):
        df = pd.DataFrame(columns=["instance_id", "category_id", "limit"])
    else:
        df = pd.read_csv(file_path)

    # Check if the category already exists for this instance
    match = (df["instance_id"] == instance_id) & (df["category_id"] == category_id)

    if match.any():
        df.loc[match, "limit"] = limit
    else:
        df = pd.concat([
            df,
            pd.DataFrame([{
                "instance_id": instance_id,
                "category_id": category_id,
                "limit": limit
            }])
        ], ignore_index=True)

    df.to_csv(file_path, index=False)


def get_budget_utilisation(instance_id, budgets_csv_path="storage/budgets.csv"):
    # Step 1: Load budgets and filter for this instance
    budgets = []
    
    # Check if budgets file exists
    if not os.path.exists(budgets_csv_path):
        return []  # Return empty list if no budgets exist yet
    
    try:
        with open(budgets_csv_path, mode="r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if str(row["instance_id"]) == str(instance_id):
                    budgets.append({
                        "category_id": int(row["category_id"]),
                        "limit": float(row["limit"])
                    })
    except (FileNotFoundError, ValueError, KeyError) as e:
        print(f"Warning: Error reading budgets file: {e}")
        return []

    # Step 2: Get category names for this instance
    category_map = get_category_map(instance_id)

    # Step 3: Get all transactions for this instance
    tx_response = query_transactions(instance_id, limit=1000000)  # get all
    
    # Handle error case (check if error field exists)
    if "error" in tx_response:
        print(f"Warning: Error getting transactions: {tx_response['error']}")
        return []  # Return empty list if no transactions found
    
    transactions = tx_response["rows"]

    # Step 4: Calculate total spent per category name
    spent_by_category = defaultdict(float)
    for tx in transactions:
        category = tx["category"]
        spent_by_category[category] += float(tx["amount"])

    # Step 5: Combine budgets + spend
    result = []
    for entry in budgets:
        cat_id = entry["category_id"]
        cat_name = category_map.get(cat_id, "Unknown")
        limit = entry["limit"]
        spent = spent_by_category.get(cat_name, 0.0)
        remaining = limit - spent

        result.append({
            "category": cat_name,
            "limit": limit,
            "spent": round(spent, 2),
            "remaining": round(remaining, 2)
        })

    return result
