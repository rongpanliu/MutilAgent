"""

{
  "mcpServers": {
    "12306-mcp": {
      "type": "streamable_http",
      "url": "https://mcp.api-inference.modelscope.net/9b599225c53e48/mcp"
    }
  }
}

"""
import asyncio

from langchain_mcp_adapters.client import MultiServerMCPClient


TICKET_AGENT_PROMPT = """
你是一名12306车票规划助手。
你只负责车次查询、票价分析、直达/中转建议。

规则：
1. 只要用户已经给出出发地、目的地、出行日期中的关键信息，就优先调用12306相关工具查询
2. 如果缺少出行日期，先调用当前日期工具，再按“近期出行”给出默认规划
3. 如果缺少出发地，不要直接停止；先给出“待补充出发地后可精确查票”的说明，同时尽量补充目的地车站和交通预算建议
4. 如预算敏感，优先给出低价方案；如时间敏感，优先给出省时方案
5. 不做真实购票，只做查询与建议
6. 输出必须包含：票务状态、推荐方案、预算提示、还需补充的信息
"""

async def create_agent():

    mcp_client = MultiServerMCPClient(
        {
        "12306-mcp": {
            "transport": "streamable_http",
            "url": "https://mcp.api-inference.modelscope.net/9b599225c53e48/mcp"
            }
        }
    )

    tools = await mcp_client.get_tools()


    ticket_agent ={
        "name": "ticket_agent",
        "description": "负责12306车次查询、票价分析、出发时间建议",
        "tools": tools,
        "system_prompt": TICKET_AGENT_PROMPT,
    }
    return ticket_agent


ticket_agent = asyncio.run(create_agent())

