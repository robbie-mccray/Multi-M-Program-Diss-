Programming languges used:
HTML
CSS
JavaScript
Python

includes library use of:
spaCy
sciSpacy
Flask
Flask_CORS

REQUIREMENTS:
Probably has to be 3.12.9 python
visual studio build tools
pip install flask
pip install flask_cors
pip install -U pip setuptools wheel
python -m pip install numpy
pip install Cython
pip install murmurhash cymem preshed blis
pip install scispacy
pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.4/en_ner_bc5cdr_md-0.5.4.tar.gz
pip install spacy-layout

or 

pip install -r requirements.txt

How to run:
Run the API backend from the API_run file in either the cmd line or software of your choice.
python API_run.py


Then whilst it boots up you can launch the frontend side of the program which I used the VSCode extension "Live Server" for.
Make sure that the backend is running on the correct port which is set at http://127.0.0.1:5000.
