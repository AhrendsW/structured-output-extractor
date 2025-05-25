"""Shared test fixtures."""

import pytest

from src.config import Settings


@pytest.fixture
def settings() -> Settings:
    """Return test settings."""
    return Settings(
        google_api_key="test-key-12345",
        default_model="gemini-2.0-flash",
    )
