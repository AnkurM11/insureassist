##here we have the rag agent which will be going to use to take the from pdfs and consolidate and share it with llm


##now we will create rag node as we have the context , query , source , page numbers for validation purpose
##rag node will call query rag function by using query from state

from graph.state import AgentState
from rag.setup import collection, embedding_model
from config.settings import MODEL_NAME
from database.connection import client
from rag.embeddings import query_rag

def rag_agent_node(state : AgentState) -> dict:
    query = state['query']

    ##we will use this query in rag function that we have created above
    ##step 1 - 1st find the relavant chunks from the chromadb based on the semantic similarity

    documents, metadatas = query_rag(
        query=query,
        collection=collection,
        embedding_model=embedding_model
    )

    ##now for every documents and metadatas which we have found with rag pipeline use it
    ## we will create context with the chunks that we are going to get from the above search
    context = ""
    for i , (doc, meta) in enumerate(zip(documents, metadatas)):
        context += f"\nSource: {meta['source']}, Page: {meta['page']}\n"
        context += f"{doc}\n"
        context += "-" * 50

    ##step 3 we will use this context query and source to get the results from the groq
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role" : "system",
                "content" : "you are an insurance expert based on user query and shared context by us select the the relavant chunk and share the better results as per the context shared by us with page number and sources with proper formatting."
             },
             {
                 "role" :"user",
                 "content" : f"user_query : {state['query']} \n context : {context}"             }
        ],
        temperature=0.1,
        max_tokens=500
    )

    rag_response = response.choices[0].message.content

    print(f"rag response generated : {rag_response}")

    return {"rag_response" : rag_response}
