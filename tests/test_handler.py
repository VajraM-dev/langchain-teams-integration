import pytest
from unittest.mock import AsyncMock, MagicMock, PropertyMock


@pytest.mark.asyncio
async def test_on_message_activity_calls_agent_and_responds():
    from app.bot.handler import TeamsBot

    mock_agent = MagicMock()
    mock_response_message = MagicMock()
    mock_response_message.content = "Hello! I can help with that."
    mock_agent.ainvoke = AsyncMock(
        return_value={"messages": [mock_response_message]}
    )

    bot = TeamsBot(mock_agent)

    turn_context = AsyncMock()
    turn_context.activity.text = "Hi there"
    turn_context.activity.conversation.id = "convo-123"

    await bot.on_message_activity(turn_context)

    mock_agent.ainvoke.assert_called_once_with(
        {"messages": [{"role": "user", "content": "Hi there"}]},
        config={"configurable": {"thread_id": "convo-123"}},
    )
    turn_context.send_activity.assert_called_once_with(
        "Hello! I can help with that."
    )


@pytest.mark.asyncio
async def test_on_message_activity_handles_empty_text():
    from app.bot.handler import TeamsBot

    mock_agent = MagicMock()
    bot = TeamsBot(mock_agent)

    turn_context = AsyncMock()
    turn_context.activity.text = None
    turn_context.activity.conversation.id = "convo-456"

    await bot.on_message_activity(turn_context)

    mock_agent.ainvoke.assert_not_called()
    turn_context.send_activity.assert_called_once()
    call_args = turn_context.send_activity.call_args[0][0]
    assert "empty" in call_args.lower() or "didn" in call_args.lower()
