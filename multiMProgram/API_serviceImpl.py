import spacy
from spacy.tokens import DocBin
import os.path
import json
import threading

# Bump this if the way documents or chemicals are cached changes, so old caches get rebuilt
CACHE_FORMAT_VERSION = 1

class APIServiceImpl:

    def __init__(self):
        # Paths are based on this file's location so the app works from any working directory
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.pdf_folder = os.path.join(base_dir, "data")  # Data folder directory
        self.cache_folder = os.path.join(self.pdf_folder, "cache")  # Parsed PDFs are cached here
        self.manifest_path = os.path.join(self.cache_folder, "manifest.json")
        self.model_name = "en_ner_bc5cdr_md"  # spaCy English biomedical model

        self.nlp = None
        self.layout = None  # spaCyLayout + UMLS linker are only loaded if a PDF needs (re)parsing
        self.parsed_docs = {}
        self.chemicals = {}  # doc_key -> chemical list with UMLS info, worked out when the PDF is parsed

        # Map of user-friendly names to parsed_doc keys
        self.condition_map = {
            "Asthma": "asthma_QRG",
            "Chronic Heart failure": "chronic_heart_failure_QRG",
            "Chronic Pain": "chronic_pain_QRG",
            "Diabetes": "diabetes_QRG",
            "Epilepsy": "epilepsy_QRG",
            "Schizophrenia": "schizophrenia_QRG"
        }

        # Load the model and guideline data in the background so the server can start straight away.
        # The controller checks self.ready before handling requests.
        self.ready = threading.Event()
        self.load_error = None
        threading.Thread(target=self._load, name="guideline-loader", daemon=True).start()


    def _load(self):
        # Runs in the background thread: loads the model then the guideline data
        try:
            print("Loading NLP model and guideline data in the background...")
            self.nlp = spacy.load(self.model_name)
            self.parsed_docs = self.extract_guideline_data()
            print("Guideline data loaded - server is ready.\n")
        except Exception as e:
            self.load_error = f"Failed to load guideline data: {e}"
            print(self.load_error)
        finally:
            self.ready.set()


    def _setup_parsing_pipeline(self):
        # Loads the slow parts (PDF layout parser and UMLS linker, ~1-2 min) only when a PDF has to be parsed
        if self.layout is not None:
            return

        print("Loading PDF layout parser and UMLS linker (only needed when PDFs are new or changed)...")
        from scispacy.abbreviation import AbbreviationDetector  # noqa: F401 - registers "abbreviation_detector"
        from scispacy.linking import EntityLinker  # noqa: F401 - registers "scispacy_linker"
        from spacy_layout import spaCyLayout

        self.layout = spaCyLayout(self.nlp)  # Initialize spaCyLayout for PDF processing
        self.nlp.add_pipe("abbreviation_detector")
        self.nlp.add_pipe("scispacy_linker", config={"resolve_abbreviations": True, "linker_name": "umls"})  # Add UMLS linker to the pipeline


    def extract_guideline_data(self):
        # Finds PDFs in the given folder, converts them to spaCy Doc objects, and stores them in dictionary.
        # PDFs that haven't changed since the last run are loaded from the cache instead of being parsed again.
        print("Starting extraction of guideline data from PDFs...")

        parsed_docs = {}

        # Checks the filepath and produces error if doesn't exist
        if not os.path.exists(self.pdf_folder):
            print(f"Error: The folder '{self.pdf_folder}' does not exist.")
            return parsed_docs

        pdf_files = sorted(f for f in os.listdir(self.pdf_folder) if f.endswith(".pdf"))
        if not pdf_files:
            print("No PDF files found in the specified folder.")
            return parsed_docs

        print(f"Found {len(pdf_files)} PDFs.")

        cached_files = self._read_manifest().get("files", {})
        new_manifest_files = {}

        # FOR LOOP LOGIC FOR PROCESSING DOCUMENTS
        for file_name in pdf_files:
            doc_key = os.path.splitext(file_name)[0]  # Filename as key
            file_path = os.path.join(self.pdf_folder, file_name)
            fingerprint = self._fingerprint(file_path)

            doc = None
            cached = cached_files.get(doc_key)

            # Use the cached copy if the PDF is unchanged since it was cached
            if cached and cached.get("fingerprint") == fingerprint:
                doc = self._load_cached_doc(doc_key)
                if doc is not None:
                    chemicals = cached.get("chemicals", [])
                    print(f"Loaded from cache: {file_name}")

            # Otherwise parse the PDF and cache the result
            if doc is None:
                parsed = self._parse_pdf(file_name, file_path)
                if parsed is None:
                    continue
                doc, chemicals = parsed
                if not self._save_cached_doc(doc_key, doc):
                    fingerprint = None  # Not cached, so make sure it gets parsed again next time

            parsed_docs[doc_key] = doc
            self.chemicals[doc_key] = chemicals
            new_manifest_files[doc_key] = {"fingerprint": fingerprint, "chemicals": chemicals}

        self._write_manifest({"version": self._cache_version(), "files": new_manifest_files})

        print("Finished extracting all guideline data.\n")

        print("Parsed document names:")
        for doc_name in parsed_docs.keys():
            print(doc_name)

        return parsed_docs


    def _parse_pdf(self, file_name, file_path):
        # Full (slow) parse of one PDF. Returns (doc, chemicals) or None if it fails.
        self._setup_parsing_pipeline()
        print(f"Processing file: {file_name}")

        try:
            # Process the PDF and convert PDF to structured layout using spaCyLayout
            doc = self.layout(file_path)
            print(f"Processed layout for: {file_name}")

            # Re-run NLP processing on top of layout structure to get all data from both
            doc2 = self.nlp(doc)

            # Verify data in doc2 object
            if not doc2:
                print(f"Warning: No content extracted from {file_name}.")
                return None

            chemicals = self._extract_chemicals(doc2)
            print(f"Successfully parsed {file_name}\n")
            return doc2, chemicals
        except Exception as e:
            print(f"Error processing {file_name}: {e}\n")
            return None


    def _extract_chemicals(self, doc):
        # Gets chemicals mentioned in the document via the nlp's NER and links them to UMLS.
        # Done once at parse time and cached, so the UMLS linker isn't needed at startup.
        linker = self.nlp.get_pipe("scispacy_linker")
        seen_texts = set()
        chemical_info = []

        for ent in doc.ents:
            if "CHEMICAL" in ent.label_:
                # Gets ent text and strips and lowers checks if already seen (is duplicate)
                chem_text = ent.text.strip().lower()
                if chem_text in seen_texts:
                    continue

                # Prepares UMLS list by checking the UMLS knowledge base for entry and linking found chemicals to UMLS types and IDs
                umls_list = []
                if hasattr(ent._, "kb_ents"):
                    for umls_ent_id, _ in ent._.kb_ents[:3]:
                        umls_entry = linker.kb.cui_to_entity.get(umls_ent_id)
                        if umls_entry:
                            umls_list.append({
                                "cui": umls_ent_id,
                                "name": umls_entry.canonical_name,
                                "types": list(umls_entry.types)
                            })

                # Skip if no UMLS mapping found (removes from chem mentioned)
                if not umls_list:
                    continue

                # Adds chem_text or the entity text to the seen chemicals variable
                seen_texts.add(chem_text)

                # Formatting
                chemical_info.append({
                    "text": ent.text,
                    "label": ent.label_,
                    "umls": umls_list
                })

        return chemical_info


    # ---------- Cache helpers ----------

    def _cache_version(self):
        # If any of these change, the whole cache is rebuilt
        return {
            "format": CACHE_FORMAT_VERSION,
            "spacy": spacy.__version__,
            "model": f"{self.model_name}-{self.nlp.meta.get('version', 'unknown')}"
        }

    def _fingerprint(self, file_path):
        # Size + last-modified time identifies whether a PDF has changed
        stat = os.stat(file_path)
        return {"size": stat.st_size, "mtime": stat.st_mtime}

    def _read_manifest(self):
        # Returns the cache manifest, or {} if it's missing, unreadable or from different versions
        try:
            with open(self.manifest_path, "r") as f:
                manifest = json.load(f)
        except (OSError, ValueError):
            return {}

        if manifest.get("version") != self._cache_version():
            print("Cache was built with different versions - rebuilding it.")
            return {}
        return manifest

    def _write_manifest(self, manifest):
        try:
            os.makedirs(self.cache_folder, exist_ok=True)
            tmp_path = self.manifest_path + ".tmp"
            with open(tmp_path, "w") as f:
                json.dump(manifest, f, indent=2)
            os.replace(tmp_path, self.manifest_path)
        except OSError as e:
            print(f"Warning: could not write cache manifest: {e}")

    def _cache_path(self, doc_key):
        return os.path.join(self.cache_folder, f"{doc_key}.spacy")

    def _load_cached_doc(self, doc_key):
        # Loads a cached Doc (keeps layout spans and entities). Returns None if missing or unreadable.
        path = self._cache_path(doc_key)
        if not os.path.exists(path):
            return None
        try:
            docs = list(DocBin().from_disk(path).get_docs(self.nlp.vocab))
            return docs[0] if docs else None
        except Exception as e:
            print(f"Warning: could not read cache for {doc_key}, parsing again: {e}")
            return None

    def _save_cached_doc(self, doc_key, doc):
        # Saves a parsed Doc to the cache. Returns True on success.
        try:
            os.makedirs(self.cache_folder, exist_ok=True)
            DocBin(docs=[doc]).to_disk(self._cache_path(doc_key))
            return True
        except Exception as e:
            print(f"Warning: could not cache {doc_key}: {e}")
            return False

    
    def format_text(self, doc, filter_keywords=None):
        # formats text (aims to reduce bloat in methods) by Extracting and grouping text into section headers and content
        # If keywords are passed, only includes sections matching those keywords
        formatted_sections = {} # Headers as keys and text as value
        current_header = "General"
        current_text = [] # Text under current header
        include_section = True  # Default to True if no filter_keywords provided

        for span in doc.spans.get("layout", []):
            label = span.label_
            text = span.text.strip()
            lower_text = text.lower()

            if label == "section_header":
                # Save previous section if needed
                if include_section and current_text:
                    formatted_sections[current_header] = "<br>".join(current_text)

                current_header = text
                current_text = []

                # Check if header itself matches keywords (only if filtering)
                include_section = True  # default for get_text()
                if filter_keywords:
                    include_section = any(keyword in lower_text for keyword in filter_keywords)

            elif label in ("text", "list_item"):
                if not filter_keywords or include_section:
                    current_text.append(f"• {text}" if label == "list_item" else text) # formats list items

        # Capture last section
        if include_section and current_text:
            formatted_sections[current_header] = "<br>".join(current_text)

        return formatted_sections

    def get_text(self, selected_conditions):
        # Gets all text in documents for conditions selected in frontend by the user
        print("\nExtracting formatted text for selected conditions...")
        result = {}
        for condition in selected_conditions:
            doc_key = self.condition_map.get(condition)
            if doc_key in self.parsed_docs:
                print(f"Processing condition: {condition} (doc key: {doc_key})")
                doc = self.parsed_docs[doc_key]
                sectioned = self.format_text(doc)
                result[condition] = "<br><br>".join(
                    f"<b>{header}</b><br>{content}" for header, content in sectioned.items()
                )
            else:
                print(f"Warning: No parsed document found for condition '{condition}'")
        print("Finished extracting formatted text.\n")
        return result

    
    def get_text_extraction(self, selected_conditions):
        # Searches for keywords in header text of selected documents and gets the header and the text below it
        print("Extracting relevant text based on keywords...\n")

        keywords = [
            "management", "therapy", "therapies", "pharmacological",
            "non-pharmacological", "treatment", "health", "wellbeing",
            "adults", "elderly", "pregnant", "women", "men", "people", 
            "procedures", "postdischarge"
        ]

        result = {}

        for condition in selected_conditions:
            doc_key = self.condition_map.get(condition)
            if doc_key in self.parsed_docs:
                print(f"Filtering for condition: {condition} with keywords")
                doc = self.parsed_docs[doc_key]
                extracted = self.format_text(doc, filter_keywords=keywords) # Uses format text while passing keywords
                print(f"Extracted headers for {condition}: {list(extracted.keys())}\n")
                result[condition] = extracted
            else:
                print(f"Warning: No parsed document found for condition '{condition}'")
        print("Finished keyword-based extraction.\n")
        return result
                
    def get_chemicals_mentioned(self, selected_conditions):
        # Gets chemicals mentioned in the documents via the nlp's NER, with UMLS classifications.
        # The chemical lists are worked out when each PDF is parsed (see _extract_chemicals) and cached.
        print("Extracting chemical mentions and UMLS classifications...")
        extracted_chemicals = {}

        for condition in selected_conditions:
            doc_key = self.condition_map.get(condition)
            print(f"→ Condition: {condition}, doc_key: {doc_key}")
            if doc_key in self.parsed_docs:
                chemical_info = self.chemicals.get(doc_key, [])

                # Stores chemical_info under the mapped condition in extracted_chemicals
                extracted_chemicals[condition] = chemical_info if chemical_info else "No chemicals mentioned"
            else:
                print(f"No document found for {condition}")

        print("Finished extracting chemical info.\n")
        return extracted_chemicals

        
    def get_matcher(self, selected_conditions):
        # Gets the diseases mentioned in the selected documents and searches for cross-condition mentions of selected conditions
        print("\nRunning matcher to find cross-condition references...\n")
        matcher_results = {}

        for condition in selected_conditions:
            doc_key = self.condition_map.get(condition)
            if not doc_key or doc_key not in self.parsed_docs:
                continue

            doc = self.parsed_docs[doc_key]
            # Build a list of other selected condition names (excluding the current one)
            condition_mentions = [c.lower() for c in selected_conditions if c != condition]
            
            results_for_condition = {}

            current_header = None
            section_buffer = []

            # Store section-wise content to retrieve when match is found
            all_sections = []

            for span in doc.spans["layout"]:
                label = span.label_
                text = span.text.strip()

                # When a new section header is encountered, save the previous section
                if label == "section_header":
                    if current_header and section_buffer:
                        all_sections.append((current_header, "\n".join(section_buffer)))
                    current_header = text
                    section_buffer = []
                # Otherwise, collect the text or list item into the current section
                elif label in ("text", "list_item"):
                    section_buffer.append(text)

            # Append the last section
            if current_header and section_buffer:
                all_sections.append((current_header, "\n".join(section_buffer)))

            # Search for condition mentions
            for header, section_text in all_sections:
                lower_text = section_text.lower()
                if any(cond in lower_text for cond in condition_mentions):
                    results_for_condition[header] = section_text

            # If matches were found, store them; otherwise, note that no relevant mentions exist
            matcher_results[condition] = results_for_condition if results_for_condition else {"No relevant mentions found.": ""}

        print("Matcher Results:", matcher_results)
        return matcher_results
    
    def get_contraindications(self, selected_conditions):
        # Get contraindications from JSON file
        result = {condition: [] for condition in selected_conditions}
        file_path = os.path.join(self.pdf_folder, "contraindications.json")

        if not os.path.exists(file_path):
            return {cond: "No contraindications data available" for cond in selected_conditions}

        with open(file_path, "r") as f:
            contraindications_data = json.load(f)

        for condition in selected_conditions:
            condition_data = contraindications_data.get(condition, {})
            for other in selected_conditions:
                if other == condition:
                    continue
                conflict_entries = condition_data.get(other, [])
                for entry in conflict_entries:
                    result[condition].append({
                        "with": other,
                        "type": entry.get("type", "unknown"),
                        "severity": entry.get("severity", "unknown"),
                        "agents": entry.get("agents", []),
                        "explanation": entry.get("explanation", "No explanation provided.")
                    })

        # Format fallback if nothing found
        for cond, val in result.items():
            if not val:
                result[cond] = "No contraindications found."

        return result
    

    