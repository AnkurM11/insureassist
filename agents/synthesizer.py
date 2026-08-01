##now we have the sql_response also now next two nodes sql + rag 
##synthesizer node for final results
from graph.state import AgentState
from config.settings import MODEL_NAME
from database.connection import client

def synthesizer_node(state: AgentState) -> dict:
    query = state['query']
    rag_response = state['rag_response']
    sql_response = state['sql_response']
    context = f"User Query: {query}\n\n"

    if rag_response:
        context += f"Policy Information:\n{rag_response}\n\n"

    if sql_response:
        context += f"Claims Data (from database):\n{sql_response}\n\n"

    context += "Please answer the user query using ALL available information above."

    ##now groq llm call for further results 
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role" : "system",
                "content" :"""You are an insurance assistant. 
                                            Your job is to combine the available information and answer the user query completely.
                                            Rules:
                                            - If Policy Information is available — use it
                                            - If Claims Data is available — use it  
                                            - If BOTH are available — combine BOTH in your answer
                                            - Never ignore any available information
                                            - Answer should be complete and address ALL parts of user query"""
            },
            {
                "role" : "user",
                "content" : f"user_query : {query}, context : {context}"
            }
        ],
        temperature=0,
        max_tokens=500
    )

    combined_results=  response.choices[0].message.content


    return {"final_answer" :  combined_results}
