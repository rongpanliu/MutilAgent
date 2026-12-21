
from agent.prompts import sub_agents_config
from tools.db_tool import list_sql_tables, get_table_data, execute_sql_query

database_query_agent = {
    "name":sub_agents_config["tavily"].get("db"),
    "description":sub_agents_config["tavily"].get("description"),
    "system_prompt":sub_agents_config["tavily"].get("system_prompt"),
    "tools":[list_sql_tables,get_table_data,execute_sql_query]
}