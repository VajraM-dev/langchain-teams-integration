from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.agent.agent import create_bot_agent
from app.bot.adapter import create_adapter
from app.bot.handler import TeamsBot
from app.api.messages import router
from app.config import settings
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver


@asynccontextmanager
async def default_lifespan(app: FastAPI):
    checkpointer = AsyncPostgresSaver.from_conn_string(settings.database_url)
    await checkpointer.setup()

    agent = create_bot_agent(checkpointer)
    app.state.bot = TeamsBot(agent)
    app.state.adapter = create_adapter()

    try:
        yield
    finally:
        if hasattr(checkpointer, "conn") and checkpointer.conn:
            await checkpointer.conn.close()


def create_app(lifespan=None) -> FastAPI:
    app = FastAPI(
        title="Teams LangChain Bot",
        lifespan=lifespan or default_lifespan,
    )
    app.include_router(router)

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    return app


app = create_app()
