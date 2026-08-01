##here we will be going to have embeddings store logic which we had created in loader.py
##now we will store chunks in chromadb
from config.settings import N_RESULTS


def store_chunks(collection, chunks:list, embedding_model): ##here we are going to store the chunks onto the chromadb model we have collection, list of chunks , embedding model

    ##aab chunks me 3 things hai text , source and page number to text nikal ke phele unki embeddings banayenge
    texts = [c["text"] for c in chunks]

    ##now create embeddings of the texts which is currently present in list format
    embeddings = embedding_model.encode(texts).tolist()

    ##ids banao for every embeddings as to register in the chromadb as primary key
    ids = [f"chunk_{c}" for c in range(len(chunks))]

    ##now we will store the metadata as well if want to back trace which page and what source filename
    ##this will list of list of dictionary
    metadata = [
        {
            "source" : c["source"],
            "page"   : c["page"]
        } for c in chunks
    ]

    ##now we will store metadata , texts and ids onto the chromadb collection(schema) which we had created
    collection.add(
        ids = ids,
        documents = texts,
        embeddings = embeddings,
        metadatas = metadata
    )

    print(f"stored chunks : {len(chunks)} stored in the chromadb.")

####2 RAG QUERY ####
##now next function for user query embeddings creation then we will compare the output from this for further results
def query_rag(
        query:str,
        collection,
        embedding_model,
        n_results:int =4
):
    ##step 1 query ka embedding banao
    query_embedding = embedding_model.encode(query)

    ##step 2 iss query ke through chromadb me query karo
    results = collection.query(
        query_embeddings = [query_embedding.tolist()],  ## isko list me wrap karna padega and query_embeddings from chromadb is plural as it accepts multiple parameters
        n_results = N_RESULTS
    )

    ##step 3 extract results karna hai with the matching extract
    documents = results['documents'][0]  ##we will fetch the top chunk which we have got
    metadatas = results['metadatas'][0]  ## we will fetch the metadatas also for the particular chunk to share the source and page number

    return documents, metadatas

