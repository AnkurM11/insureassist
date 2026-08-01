##3 nodes in one file


## unclear node ye guardrail nahi hai ye alag hai isme itni vague query hoti hai ki supervisor kuch decide hi nahi kar pata hoti insurance se related hi hai par supervisor decide nahi kar pata ki iss query ko kis direction me bheja jaye
## gaurdrail will check if the query is related to claims or insurance or not if not then it will go outside
## unclear node will work when supervisor node is confused about user query
## when route writes the value as unclear then this node will execute

from graph.state import AgentState

def unclear_node(state : AgentState)->dict:
    return {
        "final_answer" :"Could you please be more specific? "
                        "Are you looking for:\n"
                        "1. Policy information (coverage, terms)\n"
                        "2. Claims assistance (status, history)"
    }

##we will have to create a rejection node as well as if gaurdrail node returns false then rejection node will work
def rejection_node(state:AgentState)->dict:
    return {
        "final_answer": "Sorry, I can only help with "
                       "insurance-related queries. "
                       "Please ask about claims, "
                       "policies, or coverage."
    }


##After route_after_confidence we will have to create an escalation node as well as it will give message if escalation is their
def escalation_node(state:AgentState)-> dict:
    return {
        "final_answer" : f"""Your query could not be answered
                            with high confidence.
                            Escalated to human expert —
                            they will contact you within 24 hours."""
    }
