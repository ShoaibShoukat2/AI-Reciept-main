from flask import request, jsonify,Blueprint
from app.services.transactions import list_transactions,create_or_update_budget,get_budget_utilisation,delete_transaction,delete_receipt_transactions,get_transactions_with_indices,add_manual_transaction

transaction_bp = Blueprint('transaction_bp',__name__)

@transaction_bp.route('/v1/instances/<id>/transactions',methods=['GET'])
def list_transactions_route(id):
    transaction = list_transactions(id)
    
    # Check if there's an error in the response
    if isinstance(transaction, dict) and "error" in transaction:
        return jsonify({"error": transaction["error"]}), 404
    
    return jsonify(transaction), 200


@transaction_bp.route('/v1/instances/<instance_id>/transactions',methods=['POST'])
def add_manual_transaction_route(instance_id):
    """Add a manual transaction"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer'):
        return {"error":"Forbidden"},403
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON data provided"}), 400
    
    result, status_code = add_manual_transaction(instance_id, data)
    return jsonify(result), status_code


@transaction_bp.route('/v1/instances/<instance_id>/transactions/detailed',methods=['GET'])
def list_transactions_with_indices_route(instance_id):
    """Get transactions with indices for easier deletion"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer'):
        return {"error":"Forbidden"},403
    
    # Get query parameters
    limit = request.args.get('limit', 50, type=int)
    offset = request.args.get('offset', 0, type=int)
    
    result, status_code = get_transactions_with_indices(instance_id, limit, offset)
    return jsonify(result), status_code


@transaction_bp.route('/v1/instances/<instance_id>/transactions/<int:transaction_index>',methods=['DELETE'])
def delete_transaction_route(instance_id, transaction_index):
    """Delete a specific transaction by its index"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer'):
        return {"error":"Forbidden"},403
    
    result, status_code = delete_transaction(instance_id, transaction_index)
    return jsonify(result), status_code


@transaction_bp.route('/v1/instances/<instance_id>/receipts/<receipt_id>/transactions',methods=['DELETE'])
def delete_receipt_transactions_route(instance_id, receipt_id):
    """Delete all transactions associated with a specific receipt"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer'):
        return {"error":"Forbidden"},403
    
    result, status_code = delete_receipt_transactions(instance_id, receipt_id)
    return jsonify(result), status_code


@transaction_bp.route('/v1/instances/<instance_id>/budgets', methods=['POST'])
def create_or_update_budget_route(instance_id):
    data = request.get_json()
    category_id = data.get("category_id")
    limit = data.get("limit")

    if category_id is None or limit is None:
        return {"error": "Missing 'category_id' or 'limit'"}, 400

    create_or_update_budget(instance_id, category_id, limit)

    return {"message": "Budget upserted successfully"}, 200


@transaction_bp.route('/v1/instances/<instance_id>/budgets', methods=['GET'])
def get_utilised_budget_route(instance_id):
    resp = get_budget_utilisation(instance_id)
    return jsonify({'details': resp}), 200