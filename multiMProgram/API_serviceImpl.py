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
    
    def get_text():
        return
    
    def get_text_extraction():
        return
    
    def get_chemicals_mentioned():
        return
    
    def get_contraindications():
        return
    
    
    # parsed_docs getter
    def get_guidelines(self):
        return self.parsed_docs

    