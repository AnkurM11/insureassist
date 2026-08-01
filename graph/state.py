##agentState.py this will store the state from each and every node
##A shared document for each and every single node
from typing import TypedDict, Optional

class AgentState(TypedDict):
    query        : str            ##input query by user through streamlit
    is_valid     : bool           ##guadrail likhega for yes/no next stoppage ke liye
    route        : str            ## route to specific tool as per user query if is_valid is true
    rag_response : Optional[str]  ##rag response is in optional format as it can write none like if other agent runs for tracking purpose it will write None
    sql_response : Optional[str]  ##sql response if route select for sql_response
    final_answer : Optional[str]  ##synthesizer likhega both answers will combine
    confidence   : float          ## confidence score for the response
    escalated    :  bool          ## human escalation flag on the basis of confidence score
