##settings.py all the constants will be here
#if you want to change something can change up here itself

##llm model
MODEL_NAME = "llama-3.3-70b-versatile"

##sentence transformer model 
SENTENCE_TRANSFORMER_MODEL = "all-MiniLM-L6-v2"

##RAG settings
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
N_RESULTS = 4

##CONFIDENCE threshold
CONFIDENCE_THRESHOLD = 0.6

##Chromadb 
CHROMADB_PATH = "./data/chromadb"
COLLECTION_NAME = "irdai_docs"

##pdf folders
PDF_FOLDER = "./data/irdai_docs"
