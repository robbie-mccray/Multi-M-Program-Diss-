# Filename: __init.py__
# Creator: Robbie McCray

from flask import Flask
from flask_restful import Api, Resource

app = Flask(__name__)
api = Api(app)