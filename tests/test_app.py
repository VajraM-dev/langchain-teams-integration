from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient


@asynccontextmanager
async def mock_lifespan(app: FastAPI):
    yield


def test_health_endpoint():
    from app.main import create_app

    app = create_app(lifespan=mock_lifespan)
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_messages_endpoint_returns_200():
    from app.main import create_app

    app = create_app(lifespan=mock_lifespan)

    mock_adapter = MagicMock()
    mock_adapter.process_activity = AsyncMock(return_value=None)
    mock_bot = MagicMock()

    app.state.adapter = mock_adapter
    app.state.bot = mock_bot

    with TestClient(app) as client:
        response = client.post(
            "/api/messages",
            json={
                "type": "message",
                "id": "test-1",
                "text": "hello",
                "channelId": "msteams",
                "conversation": {"id": "convo-1"},
                "from": {"id": "user-1"},
                "recipient": {"id": "bot-1"},
                "serviceUrl": "https://smba.trafficmanager.net/teams/",
            },
        )

    assert response.status_code in (200, 201)
    mock_adapter.process_activity.assert_called_once()
