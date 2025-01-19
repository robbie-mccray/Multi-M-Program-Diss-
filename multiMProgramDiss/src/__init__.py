# Filename: __init.py__
# Creator: Robbie McCray

from flask import Flask
from flask_cors import CORS
from flask_restful import Api, Resource

def create_app():
    app = Flask(__name__)

    # Load configuration settings from config.py
    app.config.from_object('multiMProgramDiss.config.Config')

    # Import and register blueprints/controllers
    from multiMProgramDiss.controller.API_controller import api_bp
    app.register_blueprint(api_bp)

    return app