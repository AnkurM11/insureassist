##here we will be going to create sql_agent node for queries related to cliams and needs to fetch the data
##query to sql node

from graph.state import AgentState
from config.settings import MODEL_NAME
import pandas as pd
from database.connection import client, engine

def sql_agent_node(state :AgentState) -> dict:
    query = state['query']

    ##we have the query now we will have to share the schema details to llm as well
    schema = """
Table_name : claims,
	column_name		data_type	is_nullable
0	claim_id		text		YES
1	customer_id		text		YES
2	customer_name		text		YES
3	claim_type		text		YES
4	claim_amount		bigint		YES
5	claim_date		text		YES
6	claim_status		text		YES
7	region			text		YES
8	policy_number		text		YES
9	settlement_amount	bigint		YES
10	days_to_settle		bigint		YES
11	fraud_flag		bigint		YES
"""

    ##their will be conditional node which will decide based on claims this node should run or not
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role"    : "system",
                "content" : "you are an sql generation expert based on user query, kindly generate only select proper postgre format query without the ; mark or any extra addition  the query should be directly executable ,a simple query only which we can use to fetch the respective data with the help of table name (table_name=claims). consider the case sensitive logics as well while creating a query like 'pending' should be like 'Pending'and handle the similar cases."
                },
                {
                    "role"    : "user",
                    "content" : f"query : {query}, schema : {schema}"
                }
        ]
    )

    sql_results = response.choices[0].message.content.strip()
    ##1st we will check the query is select query or not
    if "SELECT" not in sql_results.upper():
        return {"sql_response": f"Invalid query: {sql_results}"}
    ## then we will check if the query which is shared is safe to execute without update , delete or insert key words
    invalid_results = ["UPDATE" , "DELETE","INSERT"]
    if any(word in sql_results.upper() for word in invalid_results):
        return {"sql_response": "Unsafe query blocked"}

    ##the sql results which has been generated we will have to execute that query and fetch the results in dataframe
    from sqlalchemy import text
    with engine.connect() as conn:
        df_results = pd.read_sql(text(sql_results), conn)

    return {"sql_response" : df_results.to_string()}
