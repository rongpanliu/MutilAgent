from tools.tavily_tool import internet_search
from agent.prompts import sub_agents_config

network_search_agent = {
    "name":sub_agents_config["tavily"].get("name"),
    "description":sub_agents_config["tavily"].get("description"),
    "system_prompt":sub_agents_config["tavily"].get("system_prompt"),
    "tools":[internet_search]
}