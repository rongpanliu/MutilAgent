import os
from dotenv import load_dotenv
load_dotenv(override=True)

from langchain.chat_models import init_chat_model

model = init_chat_model(
    model=os.getenv("LLM_QWEN_MAX"),
    model_provider="openai"
)




