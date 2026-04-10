from langchain.agents import create_agent

from app.agent.tools import get_tools
from app.config import settings


def create_bot_agent(checkpointer):
    model = f"anthropic:{settings.anthropic_model}"
    return create_agent(
        model=model,
        tools=get_tools(),
        system_prompt="You are a helpful assistant in Microsoft Teams. Be concise and helpful.",
        checkpointer=checkpointer,
    )
