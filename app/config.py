from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    microsoft_app_id: str = ""
    microsoft_app_password: str = ""
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-6"
    database_url: str = ""

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
