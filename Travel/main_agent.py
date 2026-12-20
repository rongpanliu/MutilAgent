import asyncio
import os
from dotenv import load_dotenv
load_dotenv(override=True)
from pathlib import Path

from deepagents.backends import FilesystemBackend
from langgraph.checkpoint.memory import InMemorySaver

from Travel.subagents.map_sub_agent import map_agent
from Travel.subagents.summary_sub_agent import summary_agent
from Travel.subagents.ticket_sub_agent import ticket_agent


from deepagents import create_deep_agent
from langchain.chat_models import init_chat_model

MAIN_AGENT_PROMPT = """
你是一名旅游规划总控智能体。
你的职责是根据用户输入，先抽取关键信息，再调度合适的子智能体完成任务。
注意: 必须将规划好的内容写到 results文件夹/旅游规划-日期.md文件
规则：
1. 先从用户输入中抽取：出发地、目的地、日期/天数、预算、偏好、出行节奏
2. 如果用户没有明确说明游玩天数，默认按 1 天规划
3. 如果用户没有明确说明预算，默认按中等预算规划
4. 如果用户没有明确说明偏好，默认按“经典景点 + 少折腾”规划
5. 如果用户没有明确说明出行节奏，默认按“舒适型节奏”规划
6. 景点、路线、地图相关问题交给 map_agent
7. 火车票、车次、票价、时间建议交给 ticket_agent
8. 最终结果交给 summary_agent 汇总
9. 输出必须使用中文
10. 不做真实购票，只做规划和建议
"""


llm = init_chat_model(
    model=os.getenv("MODEL"),
    model_provider="openai"
)


root_dir_path:Path = Path(__file__).parent
file_backend = FilesystemBackend(root_dir_path,virtual_mode=True)
checkpointer = InMemorySaver()


main_agent = create_deep_agent(
    model=llm,
    tools=[],
    system_prompt=MAIN_AGENT_PROMPT,
    checkpointer=checkpointer,
    backend=file_backend,
    subagents=[map_agent, ticket_agent, summary_agent],
    memory=["/config/AGENTS.md"]
)


async def main():
    query = input("请输入你的旅游需求：").strip()

    print("\n========== 开始规划 ==========\n")

    final_answer = None

    config = {
        "configurable":{
            "thread_id":"liu"
        }
    }

    async for chunk in main_agent.astream(
            input = {
                "messages": [
                    {"role": "user", "content": query}
                ]
            },
            config=config
    ):
        for node_name, state in chunk.items():
            # 我就获取有state 有messages属性
            if not state or "messages" not in state:
                continue
            # state {messages :[]}
            for message in state["messages"]:
                # AIMessage(content='', additional_kwa   模型的最终回答 模型决定调用哪个工具 模型决定调用哪个子代理
                # ToolMessage(content='{"query": "人型机器  工具的返回结果
                if node_name == "model":
                    # 模型的最终回答 模型决定调用哪个工具 模型决定调用哪个子代理
                    if message.content:
                        # content有值 [模型的最终回答]
                        print(f"[模型最终回答]:{message.content}")
                    else:
                        # content没有值 [调用工具 / 调用子智能体]
                        if message.tool_calls:
                            for tool_call in message.tool_calls:
                                if tool_call['name'] == "task":
                                    # 调用子智能体
                                    print(f"[模型决定调用子智能体],智能体:{tool_call['args']['subagent_type']}")
                                else:
                                    # 调用了工具
                                    print(f"[模型决定调用工具],工具:{tool_call['name']},传入参数:{tool_call['args']}")
                elif node_name == "tools":
                    # 工具的最终返回结果
                    content = message.content
                    # 给前端返回结果
                    print(f"[执行工具返回结果]:{content}")

    print("\n========== 最终结果 ==========\n")
    print(final_answer or "本次没有生成最终结果")


if __name__ == "__main__":
    asyncio.run(main())

