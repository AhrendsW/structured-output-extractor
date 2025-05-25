"""E2E test: structured-output-extractor via LiteLLM/OpenRouter."""

import asyncio
import json
import os

# Load .env into process environment so litellm can find OPENROUTER_API_KEY
from pathlib import Path

env_path = Path(__file__).parent / ".env"
if env_path.exists():
    for line in env_path.read_text().strip().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip())

# Register openrouter provider with ADK's LiteLlm
from google.adk.models import LLMRegistry
from google.adk.models.lite_llm import LiteLlm

LLMRegistry._register(r"openrouter/.*", LiteLlm)

from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from pydantic import BaseModel

from src.config import get_settings


class PersonRequired(BaseModel):
    """Person with all fields required (OpenAI structured output requires this)."""

    name: str
    age: str
    email: str
    occupation: str
    location: str


async def test():
    settings = get_settings()
    print(f"Model: {settings.default_model}")

    agent = Agent(
        name="extractor",
        model=settings.default_model,
        instruction="Extract structured data from text. Return only the extracted data. If a field is unknown, use 'unknown'.",
        output_schema=PersonRequired,
    )

    session_service = InMemorySessionService()
    session = await session_service.create_session(app_name="extractor", user_id="default-user")

    runner = Runner(agent=agent, app_name="extractor", session_service=session_service)
    content = types.Content(
        role="user",
        parts=[
            types.Part.from_text(
                text="John Smith is a 30 year old software engineer from San Francisco. His email is john@example.com"
            )
        ],
    )

    result = {}
    async for event in runner.run_async(
        user_id="default-user", session_id=session.id, new_message=content
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    try:
                        result = json.loads(part.text)
                    except json.JSONDecodeError:
                        result = {"raw_text": part.text}

    print(f"Result: {result}")
    assert isinstance(result, dict), f"Expected dict, got {type(result)}"
    assert "name" in result, f"Missing 'name' in result: {result}"
    assert result["name"].lower().startswith("john"), f"Wrong name: {result['name']}"
    print("PASS")


asyncio.run(test())
