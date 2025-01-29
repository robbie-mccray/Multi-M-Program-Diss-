# Filename: API_controller.py
# Creator: Robbie McCray
from flask import Blueprint, request, jsonify

# Blueprint for API routes
api_bp = Blueprint('api', __name__)

@api_bp.route('/suggest_treatment', methods=['POST'])
def suggest_treatment():
    try:
        # Retrieves the selected conditions from the frontend
        data = request.json
        selected_conditions = data.get('conditions', [])
        
        # Example logic for generating treatment suggestions
        if not selected_conditions:
            return jsonify({"error": "No conditions provided"}), 400
        
        # Example responses
        treatments = {
            "Diabetes": "Insulin therapy",
            "Asthma": "Inhaled corticosteroids",
            "Heart failure": "ACE inhibitors",
            "COPD": "Bronchodilators",
            "Eczema": "Topical steroids"
        }

        suggested_treatments = {cond: treatments.get(cond, "Consult a specialist") for cond in selected_conditions}
        alerts = []

        # example alert
        if "Diabetes" in selected_conditions and "Asthma" in selected_conditions:
            alerts.append("Warning: Drug conflict between Diabetes and Asthma treatments!")
        
        return jsonify({
            "treatments": suggested_treatments,
            "alerts": alerts
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500