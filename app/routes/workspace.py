from flask import Blueprint, jsonify, request
from app.services.workspace import create_workspace,list_workspaces,get_workspace,update_workspace,delete_workspace, initialize_categories,add_category

workspace_bp = Blueprint("workspace_bp",__name__)


@workspace_bp.route("/v1/instances",methods=['POST'])
def create_workspace_route():
    # get auth token dummy for now
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"error": "Unauthorized"}), 401
    
    # extract from bearer
    token = auth_header.split(" ")[1]

    # get json input
    request_data = request.get_json()
    if not request_data:
        return jsonify({"error": "No JSON data provided"}), 400
    
    if 'name' not in request_data:
        return jsonify({"error": "Missing 'name' field in request data", "received_data": request_data}), 400
    
    # extract name
    name = request_data['name']
    
    # Additional debugging - log what we received
    print(f"DEBUG: Received name: '{name}' (type: {type(name)}, length: {len(str(name)) if name else 'N/A'})")
    
    # 3. Call service
    try:
        result = create_workspace(name=name, token=token)
        return jsonify(result), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error", "details": str(e)}), 500
    

@workspace_bp.route("/v1/instances",methods=['GET'])
def listWorkspaces():
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith('Bearer'):
        return jsonify({"error":"Not authorized"}),401
    
    # extract from bearer
    token = auth_header.split(" ")[1]

    result = list_workspaces(token)
    
    return jsonify(result)


@workspace_bp.route("/v1/instances/<id>", methods=['GET'])
def get_workspace_route(id):
    # Step 1: Auth check
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"error": "Unauthorized"}), 401

    token = auth_header.split(" ")[1]  # Extract the token

    # Step 2: Call internal function
    resp, code = get_workspace(id, token)
    return jsonify(resp), code


@workspace_bp.route("/v1/instances/<id>", methods=['PUT'])
def update_workspace_route(id):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer'):
        return jsonify({"error": "Unauthorized"}), 401

    token = auth_header.split(" ")[1]
    data = request.get_json()

    resp, code = update_workspace(id, token, data)
    return jsonify(resp), code


@workspace_bp.route("/v1/instances/<id>",methods=['DELETE'])
def delete_workspace_route(id):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer'):
        return jsonify({"error": "Unauthorized"}), 401

    token = auth_header.split(" ")[1]
    resp,code = delete_workspace(token,id)

    return jsonify(resp),code


@workspace_bp.route("/v1/instances/<id>/initialize",methods=['POST'])
def initialize_categories_route(id):
    # Remove authentication for consistency with ledger system
    # auth_header = request.headers.get('Authorization')
    # if not auth_header or not auth_header.startswith('Bearer'):
    #     return {"error":"Forbidden"},403
    
    # token = auth_header.split(' ')[1]
    token = "default_token"  # Use default token for no-auth system
    body = request.get_json()
    
    resp,code = initialize_categories(token,id,body)
    return jsonify(resp),code



@workspace_bp.route("/v1/instances/<id>/categories",methods=['POST'])
def add_category_route(id):
    # Remove authentication for consistency with ledger system
    # auth_header = request.headers.get('Authorization')
    # if not auth_header or not auth_header.startswith('Bearer'):
    #     return {"error":"Forbidden"},403
    
    # token = auth_header.split(' ')[1]
    token = "default_token"  # Use default token for no-auth system
    body = request.get_json()
    
    resp,code = add_category(token,id,body)
    return jsonify(resp),code


@workspace_bp.route("/v1/instances/<id>/categories",methods=['GET'])
def get_categories_route(id):
    # Remove authentication for consistency with ledger system
    # auth_header = request.headers.get('Authorization')
    # if not auth_header or not auth_header.startswith('Bearer'):
    #     return {"error":"Forbidden"},403
    
    # token = auth_header.split(' ')[1]
    token = "default_token"  # Use default token for no-auth system
    
    from app.services.workspace import get_instance_categories
    resp,code = get_instance_categories(token,id)
    return jsonify(resp),code