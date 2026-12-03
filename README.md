# Multi-M: Clinical Decision Support Dashboard

A web-based decision support tool for patients with **multiple long-term conditions** (multimorbidity). Pick two or more conditions, and the dashboard pulls together the relevant clinical guidance for each one. It uses natural language processing (NLP) to surface treatment sections, medications, cross-condition references and potential contraindications.

Built as a dissertation project with a Python/Flask backend, a biomedical NLP pipeline (spaCy + scispaCy) and a vanilla HTML/CSS/JavaScript frontend.

> **Disclaimer:** This is an academic prototype. It is **not** a medical device and must not be used to make clinical decisions.

---

## Features

The dashboard has five tabs, each built from the guidelines for the conditions you select:

| Tab | What it does |
|---|---|
| **Text** | Shows the full guideline text for each selected condition, grouped by section heading. |
| **Relevant Text Extraction** | Filters each guideline down to sections about management, treatment, therapies and specific patient groups, using keyword matching on section headers. |
| **Chemicals Mentioned** | Uses biomedical Named Entity Recognition (NER) to find chemicals and drugs, links each one to the **UMLS** medical knowledge base, and highlights those whose semantic types suggest they are pharmacologically relevant (for example, Pharmacologic Substance or Clinical Drug). |
| **Matcher** | Finds sections in one condition's guideline that mention the other selected conditions, to highlight where the guidance overlaps. |
| **Contraindications** | Lists known interactions between the selected conditions (drug–drug and drug–condition), with a severity rating, the agents involved and an explanation. |

Supported conditions: **Asthma, Chronic Heart Failure, Chronic Pain, Diabetes, Epilepsy and Schizophrenia.**

---

## How it works

```
 Browser (HTML/CSS/JS)                 Flask API (Python)
┌──────────────────────┐   POST    ┌──────────────────────────────────────┐
│ Select conditions    │ ────────► │ /get_tab_data                        │
│ Tabbed results view  │ ◄──────── │   API_controller → API_serviceImpl   │
└──────────────────────┘   JSON    │                                      │
                                   │ Startup:                             │
                                   │  PDFs ──► spacy-layout (sections)    │
                                   │       ──► en_ner_bc5cdr_md (NER)     │
                                   │       ──► scispaCy UMLS linker       │
                                   │       ──► cached to data/cache/      │
                                   └──────────────────────────────────────┘
```

1. **PDF parsing.** Each guideline PDF is converted into a structured spaCy document with `spacy-layout`. This keeps the section headers, paragraphs and list items.
2. **NLP enrichment.** The scispaCy `en_ner_bc5cdr_md` model tags chemicals and diseases. An abbreviation detector and the UMLS entity linker then attach medical concept IDs and semantic types.
3. **Caching.** Parsed documents and chemical lookups are saved to `multiMProgram/data/cache/`. Later launches load them in seconds instead of re-parsing every PDF. A PDF is only parsed again if it changes.
4. **API.** The frontend sends the selected conditions to a single endpoint. The service layer builds the data for all five tabs and returns it as JSON.

---

## Tech stack

- **Backend:** Python 3.12, Flask, Flask-CORS
- **NLP:** spaCy, scispaCy (`en_ner_bc5cdr_md` model, abbreviation detection, UMLS entity linking), spacy-layout
- **Frontend:** HTML5, CSS3, vanilla JavaScript (Fetch API)
- **Data:** SIGN quick reference guides (PDF), and a hand-built contraindications dataset (JSON)

---

## Skills demonstrated

- **Natural language processing:** building a spaCy pipeline with a domain-specific biomedical model; Named Entity Recognition; linking entities to the UMLS knowledge base; filtering results by semantic type.
- **Document processing:** turning unstructured clinical PDFs into structured, section-aware data that can be searched and filtered.
- **Backend development:** a REST API in Flask using blueprints, with the controller (routing and request validation) kept separate from the service layer (business logic); error handling and CORS configuration.
- **Frontend development:** a single-page dashboard in plain JavaScript, with dynamic DOM rendering, asynchronous `fetch` requests, tabbed navigation and responsive layout.
- **Data modelling:** designing a JSON schema for condition-to-condition contraindications (type, severity, agents and explanation).
- **Healthcare domain knowledge:** working with national clinical guidelines and the problems they raise for patients with multiple conditions, such as conflicting treatments and overlapping recommendations.
- **Software design:** a modular project structure with configuration, routing and processing kept separate, and a clear split between client and server.

---

## Getting started

### Prerequisites

- **Python 3.12.** The scispaCy model and its dependencies do not install on newer versions such as 3.14.
- **Microsoft Visual Studio Build Tools** (Windows), needed to compile some scispaCy dependencies.
- A way to serve the frontend, such as the VS Code **Live Server** extension.

### Installation

On Windows, `py -3.12` makes sure Python 3.12 is used even if a newer version is also installed. On macOS or Linux, use `python3.12` instead.

From the project root, run:

```bash
py -3.12 -m pip install -U pip setuptools wheel
py -3.12 -m pip install -r requirements.txt
```

`requirements.txt` pins the package versions the project was tested with, including the scispaCy `en_ner_bc5cdr_md` model.

### Running the app

**1. Start the backend** from the project root:

```bash
py -3.12 API_run.py
```

Flask starts within a few seconds, and the guideline data loads in the background:

- **First run:** about 3 minutes. Every PDF is parsed and the UMLS linker is loaded, then the results are cached.
- **Later runs:** about 15–20 seconds, using the cache.

If you press Apply before loading has finished, the page shows *"Server is still loading, please try again shortly."*

**2. Open the frontend.** Serve `multiMProgram/templates/Multi-M_Web/webpage.html` with Live Server: right-click the file, then choose **Open with Live Server**. Alternatively, run this from that folder:

```bash
py -3.12 -m http.server 5500
```

Then open `webpage.html` in your browser, at the local address the command prints.

**3. Use it.** Add two or more conditions, press **Apply**, and switch between the tabs.

---

## Project structure

```
├── API_run.py                     # Entry point: starts the Flask server
├── CHANGELOG.md                   # History of changes
├── requirements.txt               # Pinned Python dependencies
└── multiMProgram/
    ├── __init__.py                # Flask app factory (CORS, config, blueprints)
    ├── API_config.py              # App configuration
    ├── API_controller.py          # /get_tab_data endpoint and request validation
    ├── API_serviceImpl.py         # NLP pipeline, PDF parsing, caching and tab data
    ├── data/
    │   ├── *_QRG.pdf              # SIGN quick reference guides (one per condition)
    │   ├── contraindications.json # Contraindications between conditions
    │   └── cache/                 # Generated on first run (safe to delete)
    └── templates/Multi-M_Web/
        ├── webpage.html           # Dashboard page
        ├── styles.css             # Styling
        └── script.js              # Frontend logic and API calls
```

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `Can't find model 'en_ner_bc5cdr_md'` | The backend is running on a Python version where the model isn't installed. Run it with `py -3.12 API_run.py`, or select Python 3.12 as the interpreter in VS Code. |
| The page says "Unable to fetch data" | Make sure the backend (`API_run.py`) is running. |
| Results look out of date after replacing a PDF | Changed PDFs are detected automatically. To force a full rebuild, delete `multiMProgram/data/cache/`. |
