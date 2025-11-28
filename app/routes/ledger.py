from flask import request, jsonify, Blueprint
from app.services.ledger import (
    add_ledger_entry, 
    get_ledger_balance, 
    get_ledger_transactions, 
    delete_ledger_entry
)

ledger_bp = Blueprint('ledger_bp', __name__)


@ledger_bp.route('/v1/instances/<instance_id>/ledger/income', methods=['POST'])
def add_income_route(instance_id):
    """Add cash in (income) entry to ledger"""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON data provided"}), 400
    
    # Set type to income
    data['type'] = 'income'
    data['source'] = 'manual'
    
    result, status_code = add_ledger_entry(instance_id, data)
    return jsonify(result), status_code


@ledger_bp.route('/v1/instances/<instance_id>/ledger/expense', methods=['POST'])
def add_expense_route(instance_id):
    """Add cash out (expense) entry to ledger manually"""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON data provided"}), 400
    
    # Set type to expense
    data['type'] = 'expense'
    data['source'] = 'manual'
    
    result, status_code = add_ledger_entry(instance_id, data)
    return jsonify(result), status_code


@ledger_bp.route('/v1/instances/<instance_id>/ledger/balance', methods=['GET'])
def get_balance_route(instance_id):
    """Get current ledger balance and summary"""
    result = get_ledger_balance(instance_id)
    return jsonify(result), 200


@ledger_bp.route('/v1/instances/<instance_id>/ledger/transactions', methods=['GET'])
def get_ledger_transactions_route(instance_id):
    """Get ledger transactions with optional filtering"""
    # Get query parameters
    limit = request.args.get('limit', 50, type=int)
    offset = request.args.get('offset', 0, type=int)
    entry_type = request.args.get('type')  # 'income' or 'expense'
    
    result, status_code = get_ledger_transactions(instance_id, limit, offset, entry_type)
    return jsonify(result), status_code


@ledger_bp.route('/v1/instances/<instance_id>/ledger/transactions/<int:entry_index>', methods=['DELETE'])
def delete_ledger_entry_route(instance_id, entry_index):
    """Delete a specific ledger entry by its index"""
    result, status_code = delete_ledger_entry(instance_id, entry_index)
    return jsonify(result), status_code
