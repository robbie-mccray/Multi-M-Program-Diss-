# Filename: __init.py__
# Creator: Robbie McCray

from flask import Flask, Blueprint
from flask_cors import CORS
from .API_controller import api_bp

def create_app():
    app = Flask(__name__)
    CORS(app, supports_credentials=True)

    # Load configuration settings from config.py
    app.config.from_object('multiMProgram.API_config.Config')

    # Import and register blueprints/controllers
    app.register_blueprint(api_bp)

    return app