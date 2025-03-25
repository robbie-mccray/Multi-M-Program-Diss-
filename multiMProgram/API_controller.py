from flask import Blueprint, request, jsonify
from .API_serviceImpl import APIServiceImpl

# Blueprint for API routes
api_bp = Blueprint('api', __name__)

api_service = APIServiceImpl()

@api_bp.route('/get_tab_data', methods=['POST'])
def get_tab_data():
    try:
        data = request.json
        selected_conditions = data.get('conditions', [])

        if not selected_conditions:
            return jsonify({"error": "No conditions provided"}), 400

        # Fetch data for each tab based on selected conditions
        text = api_service.get_text(selected_conditions)
        text_extraction = api_service.get_text_extraction(selected_conditions)
        chemicals = api_service.get_chemicals_mentioned(selected_conditions)
        matcher = api_service.get_matcher(selected_conditions)
        contraindications = api_service.get_contraindications(selected_conditions)

        response_data = {
            "text": text,
            "text_extraction": text_extraction,
            "chemicals": chemicals,
            "matcher": matcher,
            "contraindications": contraindications
        }

        return jsonify(response_data), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@api_bp.route('/GET_guidelines', methods=['GET'])
def GET_guidelines():
    try:
        result = api_service.get_guidelines()
        return jsonify({"status": "success", "data": result}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500