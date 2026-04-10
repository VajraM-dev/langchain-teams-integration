# Teams Integration LLM

FastAPI backend connecting a LangChain agent (Claude) to Microsoft Teams via Azure Bot Service.

## Prerequisites

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) package manager
- PostgreSQL instance
- Azure Bot registration (App ID + Password)
- Anthropic API key
- [ngrok](https://ngrok.com/) for local development

## Setup

1. Install dependencies:

   ```bash
   uv sync
   ```

2. Copy `.env.example` to `.env` and fill in your credentials:

   ```bash
   cp .env.example .env
   ```

3. Ensure your PostgreSQL database is running and accessible.

4. Start the server:

   ```bash
   uv run uvicorn app.main:app --reload --port 3978
   ```

5. In a separate terminal, start ngrok:

   ```bash
   ngrok http 3978
   ```

6. Copy the ngrok HTTPS URL and set it as the messaging endpoint in your Azure Bot registration:

   ```
   https://<your-ngrok-id>.ngrok-free.app/api/messages
   ```

7. Open Teams and message your bot.

## Running Tests

```bash
uv run pytest -v
```

## Project Structure

```
app/
  main.py       - FastAPI app, lifespan, health check
  config.py     - Settings from env vars
  agent/
    agent.py    - LangChain agent factory
    tools.py    - Demo tools (time, calculator, Wikipedia)
  bot/
    adapter.py  - Bot Framework adapter
    handler.py  - Teams activity handler
  api/
    messages.py - POST /api/messages webhook
```
