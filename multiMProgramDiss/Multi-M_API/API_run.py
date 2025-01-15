# Filename: API_main.py
# Creator: Robbie McCray
from multiMProgramDiss import api, app, Resource

class HelloWorld(Resource):
    def get(self):
        return {'hello': 'world'}

api.add_resource(HelloWorld, '/')

if __name__ == '__main__':
    app.run(debug=True)