"""Batch extraction pipeline using asyncio.gather."""

import asyncio

from src.config import Settings
from src.extractor import extract


async def batch_extract(
    texts: list[str],
    schema_name: str,
    settings: Settings,
) -> list[dict]:
    """Extract structured data from multiple texts concurrently.

    Args:
        texts: List of free text inputs.
        schema_name: Key in SCHEMA_REGISTRY identifying the target schema.
        settings: Application settings.

    Returns:
        List of extracted data dictionaries, one per input text.
    """
    tasks = [extract(text=text, schema_name=schema_name, settings=settings) for text in texts]
    results: list[dict] = await asyncio.gather(*tasks)
    return results
