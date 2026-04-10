from langgraph.checkpoint.memory import MemorySaver


def test_create_bot_agent_returns_runnable():
    from app.agent.agent import create_bot_agent

    checkpointer = MemorySaver()
    agent = create_bot_agent(checkpointer)

    # create_agent returns a compiled LangGraph — it should have invoke/ainvoke
    assert hasattr(agent, "invoke")
    assert hasattr(agent, "ainvoke")
