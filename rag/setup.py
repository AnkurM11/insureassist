##rag/setup.py
##Now here will be the chromadb setup plus embeddings model setup
## And if the collection is empty then do the setup from beginning

import chromadb
from sentence_transformers import SentenceTransformer
from config.settings import SENTENCE_TRANSFORMER_MODEL,CHROMADB_PATH, COLLECTION_NAME, PDF_FOLDER

##embeddings model have to load
embedding_model = SentenceTransformer(SENTENCE_TRANSFORMER_MODEL)

##chromadb client creation
chromadb_client =  chromadb.PersistentClient(
    path=CHROMADB_PATH
)

##persistantclient we have used as the data will be going to stored in disk only

##collection to store the data with a name like in this collection our embeddings will be going to stored
collection = chromadb_client.get_or_create_collection(
    name=COLLECTION_NAME
)

##if collection exists then it is well and good and if not then recreate
print("chromadb is ready!")

print(f"the collection name is : {collection.name}")

##now here we will check the collection count if empty then create and store it else use the stored one
if collection.count() == 0:
    print(f"the collection is empty have to loadpdf and store the latest chunks : {collection.count()}")

    from rag.loader import load_pdfs
    from rag.embeddings import store_chunks

    chunks = load_pdfs(PDF_FOLDER)

    store_chunks(collection, chunks, embedding_model)
    print(f" the count of collection after loading pdf chunks : {collection.count()}")

else:
    print(f"the collection is already having data with chunks : {collection.count()}")

