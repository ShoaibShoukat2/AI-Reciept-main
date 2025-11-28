from flask import Flask, request,jsonify,render_template
from flask_cors import CORS
from app.routes.workspace import workspace_bp
from app.routes.categories import categories_dp
from app.routes.reciepts import reciepts_bp
from app.routes.transactions import transaction_bp
from app.routes.reports import report_bp
from app.routes.insights import insights_bp
from app.routes.ledger import ledger_bp
from app.utils.save_reciept_image import save_receipt_image
from app.utils.reciept_parser import reciept_parser
from datetime import datetime,timezone
import os

def initialize_storage():
    """Initialize all necessary storage directories and files"""
    import pandas as pd
    import json
    
    directories = [
        "storage",
        "storage/instances", 
        "storage/receipts",
        "storage/receipts/uploads",
        "storage/ledger"
    ]
    
    # Create directories
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    # Initialize empty files if they don't exist
    files_to_init = {
        "storage/meta.json": pd.DataFrame(columns=["user_id", "instance_id", "name", "created_at"]),
        "storage/categories.csv": pd.DataFrame(columns=["instance_id", "id", "name"]),
        "storage/budgets.csv": pd.DataFrame(columns=["instance_id", "category_id", "limit"]),
        "storage/receipts/receipts.json": []
    }
    
    for file_path, default_content in files_to_init.items():
        if not os.path.exists(file_path):
            if file_path.endswith('.json'):
                if isinstance(default_content, pd.DataFrame):
                    # For DataFrame, save as JSON in records format
                    default_content.to_json(file_path, orient="records", indent=2)
                else:
                    # For regular lists/dicts, use json.dump
                    with open(file_path, 'w') as f:
                        json.dump(default_content, f, indent=2)
            elif file_path.endswith('.csv'):
                default_content.to_csv(file_path, index=False)
    
    print("✅ Storage directories and files initialized")

app = Flask(__name__)
CORS(app, origins="*", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"], 
     allow_headers=["Content-Type", "Authorization", "Access-Control-Allow-Credentials"],
     supports_credentials=True)

# Initialize storage directories on startup
initialize_storage()

app.register_blueprint(workspace_bp)
app.register_blueprint(categories_dp)
app.register_blueprint(reciepts_bp)
app.register_blueprint(transaction_bp)
app.register_blueprint(report_bp)
app.register_blueprint(insights_bp)
app.register_blueprint(ledger_bp)

@app.route("/")
def runApp():
    return "APP running Successfully"

@app.route('/v1/health',methods=['GET'])
def check_health():
    return {
        "status": "ok",
        "time": datetime.now(timezone.utc).isoformat()
    }

@app.route('/v1/cors-test',methods=['GET', 'OPTIONS'])
def cors_test():
    return {
        "message": "CORS is working!",
        "origin": request.headers.get('Origin', 'No origin header'),
        "method": request.method
    }

@app.route('/v1/debug/request',methods=['POST'])
def debug_request():
    return {
        "headers": dict(request.headers),
        "json_data": request.get_json(),
        "form_data": dict(request.form),
        "method": request.method,
        "content_type": request.content_type
    }



# testing image upload
@app.route("/upload", methods=["GET", "POST"])
def upload_receipt():
    if request.method == "POST":
        file = request.files.get("reciept")
        if not file:
            return "No file uploaded", 400
        receipt_id, path = save_receipt_image(file)
        img_url = path.split('\\')[1]
        extracted =reciept_parser(img_url)
        return jsonify({"receipt_id": receipt_id, "path": path,"json":extracted})
    
    return render_template("upload.html")


app.run(host='0.0.0.0',port=5015,debug=True)
