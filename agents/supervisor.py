from graph.state import AgentState
from database.connection import client
from config.settings import MODEL_NAME

def supervisor_node(state : AgentState) -> dict:
    query = state['query']

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role" : "system",
                "content" : "You are a routing assistant for an insurance query system.Based on the user query, return ONLY one of these 4 words: - policy   → if query is about policy terms, coverage, premiums, or insurance documents - claims   → if query is about past claims, claim status, settlement, or claim history - both     → if query needs both policy information and claims data - unclear  → if query is too vague to route Return ONLY the single word. No explanation. No punctuation."
            },
            {
                "role" : "user",
                "content" : query
            }
        ],
        temperature=0,
        max_tokens=10
    )


    route = response.choices[0].message.content.strip().lower()

    print(route)
    print(query)

    return {"route" :  route}
