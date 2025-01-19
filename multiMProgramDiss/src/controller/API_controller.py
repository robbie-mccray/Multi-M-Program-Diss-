# Filename: API_controller.py
# Creator: Robbie McCray

from flask import Blueprint, jsonify, request
from flask_cors import CORS

# Create a Blueprint for the API routes
api_bp = Blueprint('api', __name__)

@api_bp.route('/get_illnesses', methods=['GET'])
def get_illnesses():
    return

@api_bp.route('/suggest_treatment', methods=['POST'])
def suggest_treatment():
    return