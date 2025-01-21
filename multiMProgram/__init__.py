# Filename: __init.py__
# Creator: Robbie McCray

from flask import Flask, Blueprint
from flask_cors import CORS


def create_app():
    app = Flask(__name__)
    CORS(app)

    # Load configuration settings from config.py
    app.config.from_object('multiMProgram.API_config.Config')

    # Creates a Blueprint for the API routes
    api_bp = Blueprint('api', __name__)

    # Import and register blueprints/controllers
    app.register_blueprint(api_bp)

    return app