# Filename: API_controller.py
# Creator: Robbie McCray
from flask import Blueprint, request, jsonify
from .API_serviceImpl import APIServiceImpl

# Blueprint for API routes
api_bp = Blueprint('api', __name__)

api_service = APIServiceImpl()

@api_bp.route('/suggest_treatment', methods=['POST'])
def suggest_treatment():
    try:
        # Retrieves the selected conditions from the frontend
        data = request.json
        selected_conditions = data.get('conditions', [])
        
        # no condition error handling
        if not selected_conditions:
            return jsonify({"error": "No conditions provided"}), 400
           
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
@api_bp.route('/GET_guidelines', methods=['GET'])
def GET_guidelines():
    try:
        result = api_service.extract_guideline_data(self, pdf_folder, layout)
        return jsonify({"status": "success", "data": result}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500