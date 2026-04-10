# Azure Bot & Teams Setup

Step-by-step guide to register the bot in Azure and connect it to Teams.

## 1. Create an Azure Bot Resource

1. Go to [Azure Portal](https://portal.azure.com) > **Create a resource** > search **Azure Bot**
2. Fill in:
   - **Bot handle**: `teams-langchain-bot` (or any unique name)
   - **Subscription / Resource group**: pick yours
   - **Pricing tier**: F0 (free) is fine for dev
   - **Microsoft App ID**: select **Create new Microsoft App ID**
3. Click **Create** and wait for deployment

## 2. Get App ID and Password

1. Go to your new Bot resource > **Configuration**
2. Copy the **Microsoft App ID** — paste into `.env` as `MICROSOFT_APP_ID`
3. Click **Manage Password** (next to the App ID) — this opens the App Registration in Entra ID
4. Under **Certificates & secrets** > **Client secrets** > **New client secret**
   - Description: `teams-bot-dev`
   - Expiry: pick what works (e.g., 6 months)
5. Copy the **Value** (not Secret ID) immediately — paste into `.env` as `MICROSOFT_APP_PASSWORD`

> The secret value is only shown once. If you lose it, delete and create a new one.

## 3. Configure the Messaging Endpoint

1. Start your local server and ngrok:
   ```bash
   uv run uvicorn app.main:app --reload --port 3978
   ngrok http 3978
   ```
2. Copy the ngrok HTTPS URL (e.g., `https://abc123.ngrok-free.app`)
3. In Azure Portal > your Bot resource > **Configuration**
4. Set **Messaging endpoint** to:
   ```
   https://<your-ngrok-id>.ngrok-free.app/api/messages
   ```
5. Click **Apply**

> Every time ngrok restarts, it generates a new URL. Update the messaging endpoint accordingly.

## 4. Enable the Teams Channel

1. In your Bot resource > **Channels**
2. Click **Microsoft Teams** (the Teams icon)
3. Accept the Terms of Service
4. Click **Apply**

The bot is now available in Teams.

## 5. Add the Bot to Teams

### Option A: By App ID (quickest for dev)

1. Open Microsoft Teams
2. Go to **Chat** > **New chat**
3. In the "To:" field, paste the **Microsoft App ID**
4. Send a message — the bot should respond

### Option B: Via Teams App Package (for sharing with others)

1. Create a `manifest.json`:
   ```json
   {
     "$schema": "https://developer.microsoft.com/en-us/json-schemas/teams/v1.17/MicrosoftTeams.schema.json",
     "manifestVersion": "1.17",
     "version": "1.0.0",
     "id": "<MICROSOFT_APP_ID>",
     "developer": {
       "name": "Dev",
       "websiteUrl": "https://example.com",
       "privacyUrl": "https://example.com/privacy",
       "termsOfUseUrl": "https://example.com/terms"
     },
     "name": { "short": "LangChain Bot" },
     "description": {
       "short": "AI assistant powered by Claude",
       "full": "A LangChain agent connected to Teams via Azure Bot Service"
     },
     "icons": { "outline": "outline.png", "color": "color.png" },
     "accentColor": "#FFFFFF",
     "bots": [
       {
         "botId": "<MICROSOFT_APP_ID>",
         "scopes": ["personal", "team", "groupChat"]
       }
     ]
   }
   ```
2. Create two placeholder PNG icons (32x32 `outline.png`, 192x192 `color.png`)
3. Zip all three files into `bot-app.zip`
4. In Teams > **Apps** > **Manage your apps** > **Upload a custom app** > select the zip
5. Click **Add**

## 6. Verify It Works

1. Make sure all services are running:
   - PostgreSQL
   - FastAPI server (`port 3978`)
   - ngrok tunneling to `3978`
2. Messaging endpoint in Azure points to current ngrok URL
3. `.env` has all values filled in:
   ```
   MICROSOFT_APP_ID=<from step 2>
   MICROSOFT_APP_PASSWORD=<from step 2>
   ANTHROPIC_API_KEY=<your key>
   DATABASE_URL=postgresql://user:password@localhost:5432/teams_bot
   ```
4. Send a message in Teams — you should get a response from Claude

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Bot doesn't respond | Check ngrok is running and endpoint URL matches in Azure |
| 401 Unauthorized | App ID or password is wrong in `.env` |
| 500 errors in server logs | Check `DATABASE_URL` is correct and Postgres is running |
| "App not found" in Teams | Make sure the Teams channel is enabled (step 4) |
| ngrok URL changed | Update the messaging endpoint in Azure Bot Configuration |

## Architecture Reminder

```
Teams -> Azure Bot Service -> ngrok -> localhost:3978/api/messages -> FastAPI -> LangChain Agent (Claude)
```

Azure Bot Service handles auth token validation. Your server receives pre-validated activities via the Bot Framework SDK. The `MICROSOFT_APP_ID` and `MICROSOFT_APP_PASSWORD` are used by the SDK to verify incoming requests are actually from Azure.
