from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse
from botbuilder.core import TurnContext
from botbuilder.schema import Activity

router = APIRouter()


@router.post("/api/messages")
async def messages(request: Request) -> Response:
    body = await request.json()
    activity = Activity().deserialize(body)

    auth_header = request.headers.get("Authorization", "")
    adapter = request.app.state.adapter
    bot = request.app.state.bot

    invoke_response = await adapter.process_activity(
        auth_header, activity, bot.on_turn
    )

    if invoke_response:
        return JSONResponse(
            content=invoke_response.body, status_code=invoke_response.status
        )
    return Response(status_code=201)
