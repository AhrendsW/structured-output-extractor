"""Core extraction logic using Google ADK with output_schema."""

import json

from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from src.config import Settings
from src.schemas import SCHEMA_REGISTRY


async def extract(text: str, schema_name: str, settings: Settings) -> dict:
    """Extract structured data from free text using the specified schema.

    Args:
        text: The free text to extract data from.
        schema_name: Key in SCHEMA_REGISTRY identifying the target schema.
        settings: Application settings.

    Returns:
        Extracted data as a dictionary.

    Raises:
        ValueError: If the schema_name is not found in the registry.
    """
    if schema_name not in SCHEMA_REGISTRY:
        available = ", ".join(sorted(SCHEMA_REGISTRY.keys()))
        raise ValueError(f"Unknown schema '{schema_name}'. Available schemas: {available}")

    schema_class = SCHEMA_REGISTRY[schema_name]

    agent = Agent(
        name="extractor",
        model=settings.default_model,
        instruction="Extract structured data from text. Return only the extracted data.",
        output_schema=schema_class,
    )

    session_service = InMemorySessionService()

    session = await session_service.create_session(
        app_name="extractor",
        user_id="default-user",
    )

    runner = Runner(
        agent=agent,
        app_name="extractor",
        session_service=session_service,
    )

    content = types.Content(
        role="user",
        parts=[types.Part.from_text(text=text)],
    )

    result: dict = {}

    async for event in runner.run_async(
        user_id="default-user",
        session_id=session.id,
        new_message=content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    try:
                        result = json.loads(part.text)
                    except json.JSONDecodeError:
                        result = {"raw_text": part.text}

    return result
