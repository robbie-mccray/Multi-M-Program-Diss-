# Filename: API_controller.py
# Creator: Robbie McCray
from multiMProgram import api_bp

@api_bp.route('/get_illnesses', methods=['GET'])
def get_illnesses():
    return

@api_bp.route('/suggest_treatment', methods=['POST'])
def suggest_treatment():
    return