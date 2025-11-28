import openai
import os
import base64
import pandas as pd
from dotenv import load_dotenv
import json

load_dotenv()
openai.api_key = os.getenv('OPENAI_API_KEY')


def image_to_base64(image_path):
    mime = image_path.split('.')[-1].lower()
    with open(image_path, "rb") as img_file:
        encoded_bytes = base64.b64encode(img_file.read())
        encoded_str = encoded_bytes.decode("utf-8")
        return f"data:image/{mime};base64,{encoded_str}"


def get_categories(instance_id):
    path = "storage/categories.csv"
    if not os.path.exists(path):
        return []

    df = pd.read_csv(path)
    df = df.dropna(subset=['id', 'name'])

    # Filter categories by instance_id
    df = df[df['instance_id'] == instance_id]
    return df.to_dict(orient='records')


def reciept_parser(img_id, instance_id):
    try:
        categories = get_categories(instance_id)
        category_list = "\n".join([f"- {cat['id']}: {cat['name']}" for cat in categories])

        path = f"storage/receipts/uploads/{img_id}"
        
        # Check if image file exists
        if not os.path.exists(path):
            print(f"Error: Image file not found at {path}")
            return {"error": f"Image file not found: {img_id}"}
        
        base64_url = image_to_base64(path)
        
    except Exception as e:
        print(f"Error in image processing: {str(e)}")
        return {"error": f"Image processing failed: {str(e)}"}

    prompt = f"""
    Extract the following information from the image of a receipt:
    - A COMPLETE list of ALL items with their text description, price, and either a matched category_id OR a new category_name if no match is found.
    - Vendor name (store/brand name).
    - Purchase date if available.
    - Total amount.

    Here is the list of available categories (with IDs) specific to this workspace:
    {category_list}

    Match each item to the best possible category from this list using the most relevant name.
    If a match is not found, suggest a new category by returning a "category_name" instead of "category_id".
    
    IMPORTANT: 
    - Extract ALL items from the receipt - do not miss any items
    - Look for items in the main body of the receipt, not just the first few lines
    - Extract exact prices as they appear on the receipt (do not round)
    - Look for the printed 'Total' field and use that exact amount
    - Ensure all prices are decimal numbers (e.g., 2.49, 15.99, 0.99)
    - Do not round any amounts
    - Double-check the total by adding up all item prices
    - If the printed total doesn't match the sum of items, use the printed total but note any discrepancy
    - Pay special attention to the TOTAL field - look for words like "TOTAL", "TOTAL AMOUNT", "GRAND TOTAL"
    - Make sure you're reading the final total, not subtotal, tax, or other amounts
    - If the total seems unusually high compared to the items, double-check your reading

    Return ONLY a valid JSON object with this exact structure (no markdown, no backticks, no extra text):
    {{
      "items": [
        {{ "text": "Item description", "price": 2.49, "category_id": 1 }},
        {{ "text": "Another item", "price": 15.99, "category_name": "New Category" }}
      ],
      "vendor": "Store Name",
      "date": "YYYY-MM-DD",
      "total": 18.48
    }}
    
    CRITICAL: Before returning the JSON, verify that the total makes sense:
    1. Make sure you've extracted ALL items from the receipt
    2. Add up all item prices
    3. Compare with the printed total on the receipt
    4. If they don't match, re-read the receipt to find missing items
    5. The total should be close to the sum of all items (within a few dollars for tax/small items)
    6. If the total is much higher than the items you found, you're missing items - look more carefully
    """

    try:
        response = openai.chat.completions.create(
            model='gpt-4o',
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": base64_url}}
                    ]
                }
            ]
        )

        response_text = response.choices[0].message.content
        print(f"OpenAI Response: {response_text[:200]}...")  # Debug log
        
        # Clean up response text - remove markdown code blocks if present
        cleaned_response = response_text.strip()
        
        # Remove markdown code blocks
        if cleaned_response.startswith('```json'):
            cleaned_response = cleaned_response[7:]  # Remove ```json
        elif cleaned_response.startswith('```'):
            cleaned_response = cleaned_response[3:]   # Remove ```
            
        if cleaned_response.endswith('```'):
            cleaned_response = cleaned_response[:-3]  # Remove trailing ```
            
        cleaned_response = cleaned_response.strip()
        
        # Additional debugging
        print(f"Original response length: {len(response_text)}")
        print(f"Cleaned response length: {len(cleaned_response)}")
        print(f"Cleaned response starts with: '{cleaned_response[:50]}'")
        print(f"Cleaned Response: {cleaned_response[:200]}...")  # Debug log
        
        try:
            parsed = json.loads(cleaned_response)
            
            # Validate the response structure
            if "items" not in parsed:
                print("Warning: OpenAI response missing 'items' field")
                return {"error": "AI response missing required 'items' field"}
            
            if not isinstance(parsed["items"], list):
                print("Warning: OpenAI response 'items' is not a list")
                return {"error": "AI response 'items' field is not a list"}
            
            if len(parsed["items"]) == 0:
                print("Warning: OpenAI response contains no items")
                return {"error": "No items found in receipt"}
            
            # Validate total amount
            if "total" in parsed and "items" in parsed:
                items_total = sum(item.get("price", 0) for item in parsed["items"])
                reported_total = parsed["total"]
                
                print(f"Items total: {items_total}")
                print(f"Reported total: {reported_total}")
                
                # Check for significant discrepancy (more than 10% difference)
                if abs(items_total - reported_total) > max(items_total, reported_total) * 0.1:
                    print(f"WARNING: Large discrepancy between items total ({items_total}) and reported total ({reported_total})")
                    # Add a warning to the response
                    parsed["total_warning"] = f"Items sum to {items_total} but receipt shows {reported_total}"
            
            return parsed
            
        except json.JSONDecodeError as e:
            print(f"Failed to parse JSON from model response: {e}")
            print(f"Raw response: {response_text}")
            print(f"Cleaned response: {cleaned_response}")
            return {"error": f"Invalid JSON response from AI model: {str(e)}"}
            
    except Exception as e:
        print(f"OpenAI API error: {str(e)}")
        return {"error": f"AI processing failed: {str(e)}"}