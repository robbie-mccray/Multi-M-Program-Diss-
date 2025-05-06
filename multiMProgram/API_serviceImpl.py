import spacy
import scispacy
from scispacy.linking import EntityLinker
from scispacy.abbreviation import AbbreviationDetector
from scispacy.umls_linking import UmlsEntityLinker
from spacy_layout import spaCyLayout
import os.path
import json

class APIServiceImpl:

    def __init__(self):
        self.pdf_folder = "multiMProgram/data"  # Data folder directory
        self.nlp = spacy.load("en_ner_bc5cdr_md")  # Load spaCy English biomedical model
        self.layout = spaCyLayout(self.nlp) # Initialize spaCyLayout for PDF processing
        self.parsed_docs = {}
        
        self.nlp.add_pipe("abbreviation_detector")
        self.nlp.add_pipe("scispacy_linker", config={"resolve_abbreviations": True, "linker_name": "umls"})  # Add UMLS linker to the pipeline

        # Map of user-friendly names to parsed_doc keys
        self.condition_map = {
            "Asthma": "asthma_QRG",
            "Chronic Heart failure": "chronic_heart_failure_QRG",
            "Chronic Pain": "chronic_pain_QRG",
            "Diabetes": "diabetes_QRG",
            "Epilepsy": "epilepsy_QRG",
            "Schizophrenia": "schizophrenia_QRG"
        }

        # Extract guideline data from PDFs
        self.parsed_docs = self.extract_guideline_data()


    def extract_guideline_data(self):
        # Finds PDFs in the given folder, converts them to spaCy Doc objects, and stores them in dictionary.
        print("Starting extraction of guideline data from PDFs...")

        self.parsed_docs = {}

        # Checks the filepath and produces error if doesn't exist
        if not os.path.exists(self.pdf_folder):
            print(f"Error: The folder '{self.pdf_folder}' does not exist.")
            return self.parsed_docs
        
        # Declares file_list variable and checks that it has data
        file_list = os.listdir(self.pdf_folder)
        if not file_list:
            print("No files found in the specified folder.")
            return self.parsed_docs

        print(f"Found {len(file_list)} files. Processing PDFs only...")

        # FOR LOOP LOGIC FOR PROCESSING DOCUMENTS
        for file_name in file_list:
            if file_name.endswith(".pdf"):
                file_path = os.path.join(self.pdf_folder, file_name)
                print(f"Processing file: {file_name}")

                try:
                    # Process the PDF and # convert PDF to structured layout using spaCyLayout
                    doc = self.layout(file_path)
                    print(f"Processed layout for: {file_name}")

                    # Re-run NLP processing on top of layout structure to get all data from both
                    doc2 = self.nlp(doc)

                    # Verify data in doc2 object
                    if not doc2:
                        print(f"Warning: No content extracted from {file_name}.")
                        continue

                    # Store the parsed document in a dictionary
                    self.parsed_docs[os.path.splitext(file_name)[0]] = doc2  # Filename as key

                    print(f"Successfully parsed {file_name}\n")
                except Exception as e:
                    print(f"Error processing {file_name}: {e}\n")

        print("Finished extracting all guideline data.\n")

        print("Parsed document names:")
        for doc_name in self.parsed_docs.keys():
            print(doc_name)
        
        return self.parsed_docs
    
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
        # Gets chemicals mentioned in the documents via the nlp's NER
        print("Extracting chemical mentions and UMLS classifications...")
        extracted_chemicals = {}

        for condition in selected_conditions:
            doc_key = self.condition_map.get(condition)
            print(f"→ Condition: {condition}, doc_key: {doc_key}")
            if doc_key in self.parsed_docs:
                try:
                    doc = self.parsed_docs[doc_key]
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
                                    umls_entry = self.nlp.get_pipe("scispacy_linker").kb.cui_to_entity.get(umls_ent_id)
                                    if umls_entry:
                                        umls_list.append({
                                            "cui": umls_ent_id,
                                            "name": umls_entry.canonical_name,
                                            "types": umls_entry.types
                                        })

                            # Skip if no UMLS mapping found (removes from chem mentioned)
                            if not umls_list:
                                continue
                            
                            # Adds chem_text or the entity text to the seen chemicals variable
                            seen_texts.add(chem_text)

                            # Formatting
                            entry = {
                                "text": ent.text,
                                "label": ent.label_,
                                "umls": umls_list
                            }

                            chemical_info.append(entry)

                    # Stores chemical_info under the mapped condition in extracted_chemicals
                    extracted_chemicals[condition] = chemical_info if chemical_info else "No chemicals mentioned"

                except Exception as e:
                    print(f"Exception for {condition}: {e}")
                    extracted_chemicals[condition] = f"Error extracting chemicals: {str(e)}"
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
    

    