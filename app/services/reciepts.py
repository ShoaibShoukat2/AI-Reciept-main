import os
import pandas as pd
import uuid
import datetime
from app.utils.reciept_parser import reciept_parser
from app.utils.save_reciept_image import save_receipt_image
from app.services.workspace import add_category
import json


RECIEPTS_PATH = "storage/receipts"
RECIEPT_FILE = 'receipts.json'

def upload_and_parse_reciept(token,instance_id, file):
    try:
        # Step 1: Save uploaded image and generate receipt_id
        receipt_id, path = save_receipt_image(file)
        # Extract just the filename for parsing
        img_url = os.path.basename(path)
    except Exception as e:
        print(f"Error saving receipt image: {str(e)}")
        return {"error": f"Failed to save receipt image: {str(e)}"}

    # Step 2: Parse the receipt
    extracted_json = reciept_parser(img_url, instance_id)

    # Step 2.1: Handle parsing errors
    if not extracted_json or "error" in extracted_json:
        error_msg = extracted_json.get("error", "Receipt parsing failed") if extracted_json else "Receipt parsing returned no data"
        return {"error": f"Failed to parse receipt: {error_msg}"}

    # Step 2.2: Ensure required fields exist
    if "items" not in extracted_json:
        return {"error": "No items found in receipt"}
    
    if not extracted_json["items"]:
        return {"error": "Receipt contains no items"}

    # Ensure receipt_id and instance_id are added
    extracted_json["receipt_id"] = receipt_id
    extracted_json["instance_id"] = instance_id

    # Step 2.5: Handle missing category_ids (i.e., new categories)
    category_map = {}

    # Collect all unique category names to be added
    for item in extracted_json["items"]:
        if "category_name" in item and not item.get("category_id"):
            category_name = item["category_name"].strip()
            category_map[category_name] = None  # Placeholder for returned ID

    # Add categories via service and store their IDs
    for category_name in category_map.keys():
        category_resp, status = add_category(token,instance_id, {"name": category_name})
        if status == 200:
            category_map[category_name] = category_resp["id"]
        else:
            raise Exception(f"Failed to add category '{category_name}': {category_resp.get('error')}")

    # Replace category_name with category_id using the map
    for item in extracted_json["items"]:
        if "category_name" in item and not item.get("category_id"):
            category_name = item["category_name"].strip()
            item["category_id"] = category_map[category_name]
            item.pop("category_name", None)

    # Step 3: Append to receipts.json
    os.makedirs(RECIEPTS_PATH, exist_ok=True)
    receipts_json_path = os.path.join(RECIEPTS_PATH, RECIEPT_FILE)

    if os.path.exists(receipts_json_path):
        with open(receipts_json_path, 'r') as f:
            try:
                receipt_data = json.load(f)
            except json.JSONDecodeError:
                receipt_data = []
    else:
        receipt_data = []

    receipt_data.append(extracted_json)

    with open(receipts_json_path, 'w') as f:
        json.dump(receipt_data, f, indent=2)

    # Step 4: Append items to instance CSV
    instance_csv_path = f"storage/instances/{instance_id}.csv"
    os.makedirs(os.path.dirname(instance_csv_path), exist_ok=True)

    csv_rows = []
    # Use current date if no date extracted from receipt
    receipt_date = extracted_json.get("date")
    if not receipt_date or receipt_date == "":
        receipt_date = datetime.datetime.now().strftime('%Y-%m-%d')
    
    for item in extracted_json["items"]:
        csv_rows.append({
            "date": receipt_date,
            "text": item["text"],
            "amount": item["price"],
            "category_id": item["category_id"],
            "receipt_id": receipt_id
        })

    file_exists = os.path.exists(instance_csv_path)
    df = pd.DataFrame(csv_rows)
    df.to_csv(instance_csv_path, mode='a', header=not file_exists, index=False)

    # Add receipt items to ledger as expenses
    from app.services.ledger import add_receipt_to_ledger
    add_receipt_to_ledger(instance_id, extracted_json)

    # Return complete receipt data
    response_data = {
        "receipt_id": receipt_id,
        "items": extracted_json['items']
    }
    
    # Add optional fields if they exist
    if "vendor" in extracted_json:
        response_data["vendor"] = extracted_json["vendor"]
    if "date" in extracted_json:
        response_data["date"] = extracted_json["date"]
    if "total" in extracted_json:
        response_data["total"] = extracted_json["total"]
    if "total_warning" in extracted_json:
        response_data["total_warning"] = extracted_json["total_warning"]
    
    return response_data



def get_parsed_reciept(reciept_id):
    path = os.path.join(RECIEPTS_PATH, RECIEPT_FILE)
    
    # Check if receipts file exists
    if not os.path.exists(path):
        return {"error": "No receipts found"}
    
    try:
        with open(path, 'r') as file:
            data = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        return {"error": f"Error reading receipts: {str(e)}"}
    
    for reciept in data:
        if reciept.get('receipt_id') == reciept_id:
            return {"JSON":reciept,"url":f'storage/receipts/uploads/{reciept_id}.jpg'}

    return {"error": "Receipt not found"}  # If no match found



def correct_parse_reciept(token, reciept_id, fix_data):
    instance_id = fix_data.get("instance_id")
    if not instance_id:
        return {"error": "instance_id missing"}, 400

    receipt_path = os.path.join(RECIEPTS_PATH, RECIEPT_FILE)

    # Check if receipts file exists
    if not os.path.exists(receipt_path):
        return {"error": "No receipts found"}, 404

    # Load the existing JSON data
    try:
        with open(receipt_path, 'r') as file:
            all_receipts = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        return {"error": f"Error reading receipts: {str(e)}"}, 500

    updated = False
    receipt_found = None

    # Apply fixes to JSON receipt
    for receipt in all_receipts:
        if receipt.get('receipt_id') == reciept_id:
            for fix in fix_data.get("fixes", []):
                line = fix.get("line")
                if isinstance(line, int) and 0 <= line < len(receipt.get("items", [])):
                    for key, value in fix.items():
                        if key != "line":
                            receipt["items"][line][key] = value
            # Recalculate total
            receipt["total"] = round(sum(item.get("price", 0) for item in receipt.get("items", [])), 2)
            updated = True
            receipt_found = receipt
            break

    if not updated:
        return {"error": f"No receipt found with ID: {reciept_id}"}, 404

    # Save updated JSON back
    with open(receipt_path, 'w') as file:
        json.dump(all_receipts, file, indent=2)

    # Update instance CSV
    csv_path = os.path.join("storage", "instances", f"{instance_id}.csv")
    if not os.path.exists(csv_path):
        return {"error": f"CSV not found for instance_id: {instance_id}"}, 404

    try:
        df = pd.read_csv(csv_path)

        # Locate rows that belong to the current receipt_id
        mask = df["receipt_id"] == reciept_id
        receipt_rows = df[mask].copy()

        for fix in fix_data.get("fixes", []):
            line = fix.get("line")
            if isinstance(line, int) and 0 <= line < len(receipt_rows):
                index = receipt_rows.index[line]
                for key, value in fix.items():
                    if key == "text":
                        df.at[index, "text"] = value
                    elif key == "price":
                        df.at[index, "amount"] = value
                    elif key == "category_id":
                        df.at[index, "category_id"] = value

        # Save updated CSV
        df.to_csv(csv_path, index=False)

    except Exception as e:
        return {"error": f"Error processing CSV: {str(e)}"}, 500

    return {"message": "Receipt and CSV updated successfully."}, 200
