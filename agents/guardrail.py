## if query is insurance related
from graph.state import AgentState     ##package mese file state file me se agentstate naam ka function
from database.connection import client ##groq client which is already created 
from config.settings import MODEL_NAME ##model name is present in the settings.py

def guardrail_node(state : AgentState)-> dict:
    query = state['query']

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
            "role" : "system",
            "content" : "You are an insurance specialist. Based on user queries, decide whether the query is related to insurance or not. Answer only YES or NO."
        },
        {
            "role" : "user",
            "content" : query
        }],
        temperature=0,  ## consistent answer chahiye to
        max_tokens=10   ## sirf yes/no answer chahiye
    )

    answer = response.choices[0].message.content.strip().upper()
    is_valid = answer == "YES"

    print(query)
    print(answer)

    return {"is_valid" : is_valid}
