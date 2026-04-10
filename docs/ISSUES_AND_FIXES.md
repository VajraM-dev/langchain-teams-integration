# Issues & Fixes Log

Issues encountered during development and integration testing, with root causes and solutions.

---

## 1. AsyncPostgresSaver.from_conn_string() returns a context manager

**Error:**
```
AttributeError: '_AsyncGeneratorContextManager' object has no attribute 'setup'
```

**Root cause:** `AsyncPostgresSaver.from_conn_string()` returns an async context manager, not an instance. Calling `.setup()` directly on it fails.

**Fix:** Use `async with` to unwrap the context manager:
```python
# Before (broken)
checkpointer = AsyncPostgresSaver.from_conn_string(settings.database_url)
await checkpointer.setup()

# After (fixed)
async with AsyncPostgresSaver.from_conn_string(settings.database_url) as checkpointer:
    await checkpointer.setup()
```

**File:** `app/main.py`

---

## 2. Special characters in DATABASE_URL password

**Error:**
```
psycopg.ProgrammingError: invalid percent-encoded token: "djpratz99%"
```

**Root cause:** The `%` character in the Postgres password is interpreted as the start of a URL percent-encoding sequence (like `%20`). Connection strings are URLs, so special characters must be encoded.

**Fix:** Replace `%` with `%25` in the password portion of `DATABASE_URL`:
```
# Before
DATABASE_URL=postgresql://user:djpratz99%@localhost:5432/teams_bot

# After
DATABASE_URL=postgresql://user:djpratz99%25@localhost:5432/teams_bot
```

Other characters that need encoding: `@` → `%40`, `/` → `%2F`, `:` → `%3A`

**File:** `.env`

---

## 3. BotFrameworkAdapter.process_activity() argument order

**Error:**
```
TypeError: BotFrameworkAdapter.parse_request(): received invalid request
```

**Root cause:** The Bot Framework SDK signature is `process_activity(req, auth_header, logic)` where `req` is the Activity object. The plan had the arguments in the wrong order — `auth_header` was passed as the first arg, causing `parse_request()` to try parsing a string as a request object.

**Fix:** Swap the argument order — Activity first, auth header second:
```python
# Before (broken)
await adapter.process_activity(auth_header, activity, bot.on_turn)

# After (fixed)
await adapter.process_activity(activity, auth_header, bot.on_turn)
```

**File:** `app/api/messages.py`

---

## 4. Config tests fail when .env file has ANTHROPIC_MODEL set

**Error:**
```
AssertionError: assert 'claude-haiku-4-5-20251001' == 'claude-sonnet-4-6'
```

**Root cause:** pydantic-settings reads from the `.env` file at construction time. Even after `monkeypatch.delenv("ANTHROPIC_MODEL")`, the `.env` file value still takes effect because env vars and `.env` file are separate sources.

**Fix:** Either set the env var explicitly (which takes precedence over `.env` file) or disable `.env` loading in the test:
```python
# For env-loading test: explicitly set the env var
monkeypatch.setenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")

# For default-value test: disable .env file loading
s = Settings(_env_file=None, ...)
```

**File:** `tests/test_config.py`

---

## 5. aiohttp missing — required by botbuilder-core at runtime

**Error:**
```
ModuleNotFoundError: No module named 'aiohttp'
```

**Root cause:** `botbuilder-core` imports `aiohttp` at runtime but doesn't declare it as a hard dependency in its package metadata. It was missing from our `pyproject.toml`.

**Fix:** Added `aiohttp` as an explicit dependency:
```toml
dependencies = [
    ...
    "aiohttp>=3.13.5",
]
```

**File:** `pyproject.toml`

---

## 6. Teams tenant mismatch — bot registered in personal Azure, tested on company Teams

**Error:**
```
AADSTS700016: Application with identifier '...' was not found in the directory 'Bot Framework'
```

**Root cause:** The Azure Bot app registration lives in a personal Azure tenant, but the Teams client belongs to a company tenant. The Bot Framework can't authenticate across mismatched tenants.

**Not a code issue.** Solutions:
- Register the bot in the same Azure tenant as the Teams organization
- Use the free M365 Developer Program for a sandbox where you control both sides
- Ensure the App Registration is set to **Multi Tenant** in Azure AD > Authentication

---

## Summary

| # | Issue | Category | File |
|---|-------|----------|------|
| 1 | AsyncPostgresSaver context manager | API misuse | `app/main.py` |
| 2 | `%` in DATABASE_URL password | URL encoding | `.env` |
| 3 | process_activity arg order | SDK API mismatch | `app/api/messages.py` |
| 4 | Config tests vs .env file | Test isolation | `tests/test_config.py` |
| 5 | Missing aiohttp dependency | Transitive dep | `pyproject.toml` |
| 6 | Azure tenant mismatch | Infrastructure | N/A |
