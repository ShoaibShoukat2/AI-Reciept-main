from flask import request, jsonify
import openai
import os
from dotenv import load_dotenv
from app.services.reports import instance_report
import json

# Load env vars
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

# In-memory memory store
chat_memory = {}
MEMORY_WINDOW = 5

# Helper to format initial system message
def build_system_message(report_data):
    if report_data.get("transaction_count", 0) == 0:
        return {
            "role": "system",
            "content": (
                "You are a concise financial assistant. User has no transaction data yet. "
                "Give short, helpful advice about starting with receipt scanning, categories, or budgets. "
                "Keep responses under 3 sentences. Be encouraging but brief."
            )
        }
    else:
        return {
            "role": "system",
            "content": (
                "You are a concise financial assistant. User's spending data:\n\n"
                f"{json.dumps(report_data, indent=2)}\n\n"
                "Provide brief, specific insights based on this data. Keep responses under 3 sentences. "
                "Focus on actionable advice about their actual spending patterns."
            )
        }

# Helper to format user messages from chat history
def build_message_log(instance_id, user_message):
    history = chat_memory.get(instance_id, [])
    return history[-MEMORY_WINDOW:] + [{"role": "user", "content": user_message}]

# Endpoint
def handle_chat(id,message):

    # Get instance report for context (but don't fail if no data)
    report_data = {}
    try:
        report_result = instance_report(id)
        # Handle tuple response from instance_report
        if isinstance(report_result, tuple):
            error_dict, status_code = report_result
            # If no data found, use empty report instead of failing
            if "No data found" in error_dict.get("error", ""):
                report_data = {
                    "message": "No transaction data available yet. User is just getting started.",
                    "total_spent": 0,
                    "transaction_count": 0,
                    "categories": []
                }
            else:
                return {"error": "Failed to load instance report", "details": error_dict.get("error", "Unknown error")}
        else:
            report_data = report_result
    except Exception as e:
        # If report fails completely, use minimal data
        report_data = {
            "message": "No transaction data available yet. User is just getting started.",
            "total_spent": 0,
            "transaction_count": 0,
            "categories": []
        }

    # Build conversation log
    messages = [build_system_message(report_data)] + build_message_log(id, message)

    try:
        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=messages
        )
        assistant_reply = response.choices[0].message.content.strip()
    except Exception as e:
        return {"error": "LLM request failed", "details": str(e)}

    # Update memory
    history = chat_memory.get(id, [])
    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": assistant_reply})
    chat_memory[id] = history[-MEMORY_WINDOW:]  # Limit to last 5 messages

    # Add metadata about what data the chatbot can see
    data_status = {
        "has_transaction_data": report_data.get("transaction_count", 0) > 0,
        "total_transactions": report_data.get("transaction_count", 0),
        "total_spent": report_data.get("total_spent", 0),
        "categories_count": len(report_data.get("categories", [])),
        "data_source": "transactions" if report_data.get("transaction_count", 0) > 0 else "no_data"
    }

    return {
        "response": assistant_reply,
        "data_status": data_status,
        "context_info": {
            "using_live_data": report_data.get("transaction_count", 0) > 0,
            "message": "Chatbot has access to your transaction data" if report_data.get("transaction_count", 0) > 0 else "Chatbot is in general advice mode (no transaction data available)"
        }
    }
