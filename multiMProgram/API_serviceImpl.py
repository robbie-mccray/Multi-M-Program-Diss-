import spacy
import scispacy
from scispacy.linking import EntityLinker
from scispacy.abbreviation import AbbreviationDetector
from scispacy.umls_linking import UmlsEntityLinker
from spacy_layout import spaCyLayout
import os.path

class APIServiceImpl:

    def __init__(self):
        self.pdf_folder = "multiMProgram/data"  # Data folder directory
        nlp = spacy.load("en_core_sci_sm")  # Load spaCy English biomedical model
        self.layout = spaCyLayout(nlp) # Initialize spaCyLayout for PDF processing
        self.parsed_docs = {}
        
        nlp.add_pipe("abbreviation_detector")
        nlp.add_pipe("scispacy_linker")  # Add linker to the pipeline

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
        # Finds PDFs in the given folder, converts them to spaCy Doc objects, and stores them.
        print("Extracting guideline data from PDFs into variable...")

        self.parsed_docs = {}

        for file_name in os.listdir(self.pdf_folder):
            if file_name.endswith(".pdf"):
                file_path = os.path.join(self.pdf_folder, file_name)

                try:
                    # Process the PDF and convert it into a spaCy Doc object
                    doc = self.layout(file_path)

                    # Store the parsed document in a dictionary
                    self.parsed_docs[os.path.splitext(file_name)[0]] = doc  # Filename as key

                    print(f"Successfully parsed {file_name}")
                except Exception as e:
                    print(f"Error processing {file_name}: {e}")

        print("Finished extracting all guideline data.")
        return self.parsed_docs
    

    def get_text(self, selected_conditions):
        # Get the text extracted by nlp and spacy layout for conditions selected in frontend
        try:
            # Filter the parsed documents based on the selected conditions
            filtered_text = {}
            for condition in selected_conditions:
                doc_key = self.condition_map.get(condition)
                if doc_key and doc_key in self.parsed_docs:
                    doc = self.parsed_docs[doc_key]
                    # Extract plain text from the spaCy Doc object
                    text_content = doc.text if doc else "No text available"
                    filtered_text[condition] = text_content

            return filtered_text
        
        except Exception as e:
            print(f"Error retrieving text for conditions {selected_conditions}: {e}")
            return {"error": str(e)}

    
    def get_text_extraction(self, selected_conditions):
        print("Extracting relevant headers from pre-parsed documents...")

        keywords = [
            "management", "therapy", "therapies", "pharmacological",
            "non-pharmacological", "treatment", "health", "wellbeing",
            "in", "people", "procedures", "postdischarge"
        ]
        
        extracted_data = {}

        for condition in selected_conditions:
            doc_key = self.condition_map.get(condition)
            if doc_key and doc_key in self.parsed_docs:
                try:
                    doc = self.parsed_docs[doc_key]
                    file_data = {}

                    # Iterate over each page to find relevant headers
                    for page in doc._.layout.pages:
                        for block in page.blocks:
                            text = block.text.strip().lower()
                            if block.tag == 'H' and any(keyword in text for keyword in keywords):
                                header = block.text.strip()
                                text_below = []

                                # Collect text from subsequent blocks until the next header or end of page
                                for subsequent_block in page.blocks[page.blocks.index(block) + 1:]:
                                    if subsequent_block.tag == 'H':
                                        break
                                    text_below.append(subsequent_block.text.strip())

                                file_data[header] = " ".join(text_below)

                    extracted_data[condition] = file_data
                    print(f"Extracted data for condition: {condition}")
                except Exception as e:
                    print(f"Error extracting headers from {condition}: {e}")

        print("Finished extracting relevant headers.")
        return extracted_data
    
    def get_chemicals_mentioned():
        return
    
    def get_contraindications():
        return
    
    
    # parsed_docs getter
    def get_guidelines(self):
        return self.parsed_docs

    