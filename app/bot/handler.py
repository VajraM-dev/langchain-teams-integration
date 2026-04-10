from botbuilder.core import ActivityHandler, TurnContext


class TeamsBot(ActivityHandler):
    def __init__(self, agent):
        super().__init__()
        self.agent = agent

    async def on_message_activity(self, turn_context: TurnContext):
        user_message = turn_context.activity.text
        if not user_message:
            await turn_context.send_activity(
                "I didn't receive any text. Please send a message."
            )
            return

        conversation_id = turn_context.activity.conversation.id
        config = {"configurable": {"thread_id": conversation_id}}

        try:
            result = await self.agent.ainvoke(
                {"messages": [{"role": "user", "content": user_message}]},
                config=config,
            )
            response_text = result["messages"][-1].content
        except Exception:
            response_text = "Sorry, something went wrong. Please try again."

        await turn_context.send_activity(response_text)
