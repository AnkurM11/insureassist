##here we are going to have the complete langraph logics - nodes , edges , and conditional edges

##now we will create a graph where all the nodes will be present as desk and graph will behave as an office and agentstate will work as a file which will go from every desk.
from langgraph.graph import StateGraph, END
from graph.state import AgentState

##importing all the agents 
# Agents import
from agents.guardrail   import guardrail_node
from agents.supervisor  import supervisor_node
from agents.rag_agent   import rag_agent_node
from agents.sql_agent   import sql_agent_node
from agents.synthesizer import synthesizer_node
from agents.confidence  import confidence_check_node
from agents.escalation  import (
    escalation_node,
    unclear_node,
    rejection_node
)


##routing functions which will guide conditinal edges where to go as per the conditions defined in functions

##now lets create 3 conditional edges where the decision is their after the main node
##1st have to create function for route after guardrail which will going to execute as and when conditional edge works
def route_after_guardrail(state : AgentState)->str:
    if state['is_valid']:
        return "supervisor"
    else:
        return "rejection"

##ek function or banana padega jisme vo route after rag banaya jaa sake like if supervisor node both written karta hai to uske baad sql agent chalna hi chahiye
def route_after_rag(state : AgentState)-> dict:
    if state['route'] == "both":
        return "sql_agent"
    else:
        return "synthesizer"

##last conditional edge route after confidence score
def route_after_confidence(state:AgentState)-> str:
    escalation =  state['escalated']

    if escalation:
        return "escalation"
    else:
        return END

##now this supervisor node given the answer for which route has to follow
##we will have to create a fucntion to do it else and then conditional edge with do the routing part

def route_after_supervisor(state : AgentState)  ->dict:
    route =  state['route']

    if route=="policy" :
        return "rag_agent"
    elif route=="claims" :
        return "sql_agent"
    elif route=="both" :
        return "rag_agent"  ##it will going to execute rag_agent first
    else:
        return "unclear" ##user se clarification


##we have to build a graph and we will define a function build graph which is going to have nodes edges and conditional edges

def build_graph():
    graph = StateGraph(AgentState) ##here we will share the agent state for further results

    ##now we will add each and every function as node onto this graph

    graph.add_node("guardrail", guardrail_node)
    graph.add_node("rejection",rejection_node)
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("rag_agent", rag_agent_node)
    graph.add_node("sql_agent",sql_agent_node)
    graph.add_node ("synthesizer",synthesizer_node)
    graph.add_node("confidence_check",confidence_check_node)
    graph.add_node("unclear",unclear_node)
    ##in graph we will have to add the escalation node and a normal edge as well for end after escalation node
    graph.add_node("escalation",escalation_node)


    ##ek entry point dena hoga agent state jaha se entre karegi
    graph.set_entry_point("guardrail")

    print("graph is ready!")


    ##now here their will be normal edges this edges will sure that once an node runs then this other node will definately runs
    ## normal edges addition hongi now 
    ## edges will give direction after guardrail node kha jana hai 
    ## normal edges hai ye sab not the conditional edges 

    # RAG agent -> Synthesizer
    ##graph.add_edge("rag_agent", "synthesizer") yaha ye directly rag agent ke baad synthesizer nahi chala sakte as if supervisor 
    # both likhta hai to rag phele chalega then sql agent chalega

    ##SQL agent -> Synthesizer
    graph.add_edge("sql_agent","synthesizer")

    ##Synthesizer -> confidence_check
    graph.add_edge("synthesizer","confidence_check")

    ##rejection -> END (because we will have to end the thing after rejection)
    graph.add_edge("rejection", END)

    ##unclear ke baad END hoga because supevisor node ke baad unclear node isko end karna jaruri hai 
    graph.add_edge("unclear",END)

    ##an normal edge to end the graph 
    graph.add_edge("escalation",END)

    print("normal edges added")

    ##the last conditional edges which we are going to use that will decide as per the user queries which node should execute
    ##now lets create conditional edge which will execute for route decision and will execute route function
    graph.add_conditional_edges(
        "guardrail",
        route_after_guardrail,
        {
            "supervisor" :  "supervisor",
            "rejection" : "rejection"
        }   
    )


    ##it has 3 parts
    ##1st part - kis node ke baad ye agala node chalega , means guardrail node ke baad konsa node chalega
    ##2nd part - konsa function decide karega - ki konsa node chalna chahiye ye vo function decide karta hai route after guardrail function decide karega
    ##3rd part - key : value pair yaha key function ne kya return kiya and value next node kya run karna hai as and when function se jo return hua hai

    ##now an conditional edge for if both comes up then reroute it to sql agent
    graph.add_conditional_edges(
        "rag_agent",
        route_after_rag,
        {
            "sql_agent" : "sql_agent",
            "synthesizer" : "synthesizer"
        }
    )

    ##supervisor conditional edge what ever supervisor writtens that will execute the next node
    graph.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            "rag_agent" : "rag_agent",
            "sql_agent" : "sql_agent",
            "unclear"  : "unclear"
        }
    )

    ##now lets add conditional edges as when escalation happens then go to escalation and if it request for ENDS then end
    graph.add_conditional_edges(
        "confidence_check",
        route_after_confidence,
        {
            "escalation" : "escalation",
            END :  END
        }
    )

    return graph.compile()

##here we are ready with our graph
# App — seedha import kar sakte hain
app = build_graph()
print("[Graph] InsureAssist ready!")
