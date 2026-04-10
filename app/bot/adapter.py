from botbuilder.core import BotFrameworkAdapter, BotFrameworkAdapterSettings

from app.config import settings


def create_adapter() -> BotFrameworkAdapter:
    adapter_settings = BotFrameworkAdapterSettings(
        app_id=settings.microsoft_app_id,
        app_password=settings.microsoft_app_password,
    )
    return BotFrameworkAdapter(adapter_settings)
