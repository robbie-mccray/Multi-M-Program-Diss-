# Filename: __init.py__
# Creator: Robbie McCray

from flask import Flask
from flask_cors import CORS
from multiMProgram.controller import api_bp

def create_app():
    app = Flask(__name__)
    CORS(app)

    # Load configuration settings from config.py
    app.config.from_object('multiMProgramDiss.src.API_config.Config')

    # Import and register blueprints/controllers
    app.register_blueprint(api_bp)

    return app