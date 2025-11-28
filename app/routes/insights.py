from flask import request, jsonify, Blueprint
from app.utils.llm_advice import llm_advice
from app.services.insights import handle_chat

insights_bp = Blueprint('insights_bp',__name__)


@insights_bp.route('/v1/instances/<id>/advice',methods=['POST', 'OPTIONS'])
def get_advice(id):
    if request.method == 'OPTIONS':
        return jsonify({"message": "OK"}), 200
        
    body = request.get_json()
    if not body or 'focus' not in body:
        return jsonify({"error": "Missing 'focus' field in request body"}), 400
        
    suggestion = llm_advice(id, body['focus'])
    
    # Check if response contains an error
    if isinstance(suggestion, dict) and "error" in suggestion:
        return jsonify(suggestion), 500
        
    return jsonify(suggestion), 200


@insights_bp.route('/v1/instances/<id>/chat',methods=['POST', 'OPTIONS'])
def chat_with_bot(id):
    if request.method == 'OPTIONS':
        return jsonify({"message": "OK"}), 200

    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"error": "Missing 'message' in request body"}), 400

    message = data["message"]
    resp = handle_chat(id, message)
    
    # Check if response contains an error
    if isinstance(resp, dict) and "error" in resp:
        return jsonify(resp), 500

    return jsonify(resp), 200


@insights_bp.route('/v1/instances/<id>/insights',methods=['GET', 'OPTIONS'])
def get_insights(id):
    if request.method == 'OPTIONS':
        return jsonify({"message": "OK"}), 200
    
    # Get query parameters
    insight_type = request.args.get('insight_type', 'summary')
    timeframe = request.args.get('timeframe', 'current_month')
    
    try:
        from app.services.reports import instance_report
        
        # Get instance data for insights
        if timeframe == 'next_month':
            # For forecasting, use current data to predict
            report_data = instance_report(id, period="monthly")
        elif timeframe == 'current_month':
            report_data = instance_report(id, period="monthly")
        else:
            report_data = instance_report(id)
        
        if isinstance(report_data, tuple):
            error_msg, status_code = report_data
            return jsonify(error_msg), status_code
            
        # Generate insights based on type
        if insight_type == 'spending_forecast':
            insights = {
                "forecast_type": "spending_prediction",
                "timeframe": timeframe,
                "predicted_spending": report_data.get("total_spent", 0) * 1.1,  # Simple prediction
                "trend": "increasing" if report_data.get("total_spent", 0) > 0 else "stable",
                "confidence": 0.75,
                "recommendations": [
                    "Monitor your top spending categories",
                    "Consider setting stricter budgets",
                    "Review recurring expenses"
                ]
            }
        else:
            insights = {
                "insight_type": "summary",
                "total_spent": report_data.get("total_spent", 0),
                "top_categories": report_data.get("top_categories", [])[:3],
                "spending_trend": "stable",
                "anomalies_detected": []
            }
            
        return jsonify(insights), 200
        
    except Exception as e:
        return jsonify({"error": "Failed to generate insights", "details": str(e)}), 500


@insights_bp.route('/v1/instances/<id>/analytics/vendors',methods=['GET', 'OPTIONS'])
def get_vendor_analytics(id):
    if request.method == 'OPTIONS':
        return jsonify({"message": "OK"}), 200
    
    try:
        from app.services.analytics import get_vendor_analytics_data
        
        # Get query parameters
        timeframe = request.args.get('timeframe', 'all')
        chart_type = request.args.get('chart_type', 'spending')
        
        analytics_data = get_vendor_analytics_data(id, timeframe, chart_type)
        
        if isinstance(analytics_data, tuple):
            error_msg, status_code = analytics_data
            return jsonify(error_msg), status_code
            
        return jsonify(analytics_data), 200
        
    except Exception as e:
        return jsonify({"error": "Failed to generate vendor analytics", "details": str(e)}), 500


@insights_bp.route('/v1/instances/<id>/analytics/vendors/<vendor_name>/items',methods=['GET', 'OPTIONS'])
def get_vendor_items(id, vendor_name):
    if request.method == 'OPTIONS':
        return jsonify({"message": "OK"}), 200
    
    try:
        from app.services.analytics import get_vendor_items_data
        
        # Get query parameters
        timeframe = request.args.get('timeframe', 'all')
        sort_by = request.args.get('sort_by', 'date')  # date, price, category
        
        items_data = get_vendor_items_data(id, vendor_name, timeframe, sort_by)
        
        if isinstance(items_data, tuple):
            error_msg, status_code = items_data
            return jsonify(error_msg), status_code
            
        return jsonify(items_data), 200
        
    except Exception as e:
        return jsonify({"error": "Failed to get vendor items", "details": str(e)}), 500
