from flask import Blueprint, request, jsonify
from .API_serviceImpl import APIServiceImpl

# Blueprint for API routes
api_bp = Blueprint('api', __name__)

api_service = APIServiceImpl()

@api_bp.route('/get_tab_data', methods=['POST'])
def get_tab_data():
    # Entry point for frontend to fetch all condition-related content
    # Collects data for every tab via APIServiceImpl
    # The model and guideline data load in the background, so check they're ready first
    if not api_service.ready.is_set():
        return jsonify({"error": "Server is still loading, please try again shortly."}), 503
    if api_service.load_error:
        return jsonify({"error": api_service.load_error}), 500

    try:
        data = request.json
        selected_conditions = data.get('conditions', [])

        if not selected_conditions:
            return jsonify({"error": "No conditions provided"}), 400

        # Fetch data for each tab based on selected conditions
        try:
            text = api_service.get_text(selected_conditions)
            text_extraction = api_service.get_text_extraction(selected_conditions)
            chemicals = api_service.get_chemicals_mentioned(selected_conditions)
            matcher = api_service.get_matcher(selected_conditions)
            contraindications = api_service.get_contraindications(selected_conditions)
            
            # If variable has content use it if not pass "Not text/data available"
            response_data = {
                "text": text if text else "No text available",
                "text_extraction": text_extraction if text_extraction else "No data available",
                "chemicals": chemicals if chemicals else "No data available",
                "matcher": matcher if matcher else "No data available",
                "contraindications": contraindications if contraindications else "No data available"
            }

            # print("Response data:", response_data)  # Debugging statement

            return jsonify(response_data), 200

        except Exception as inner_e:
            print(f"Error during data fetching: {inner_e}")
            return jsonify({"error": str(inner_e)}), 500

    except Exception as e:
        print(f"Error in API endpoint: {e}")
        return jsonify({"error": str(e)}), 500