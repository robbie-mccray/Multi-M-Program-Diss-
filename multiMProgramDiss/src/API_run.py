# Filename: API_run.py
# Creator: Robbie McCray

from multiMProgramDiss import create_app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
