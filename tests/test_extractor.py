"""Tests for the extractor module."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.config import Settings
from src.extractor import extract
from src.schemas import SCHEMA_REGISTRY


class TestExtract:
    """Tests for the extract function."""

    def test_unknown_schema_raises_error(self, settings: Settings) -> None:
        """Extracting with an unknown schema raises ValueError."""
        with pytest.raises(ValueError, match="Unknown schema 'nonexistent'"):
            import asyncio

            asyncio.run(extract(text="some text", schema_name="nonexistent", settings=settings))

    def test_error_message_lists_available_schemas(self, settings: Settings) -> None:
        """Error message includes all available schema names."""
        with pytest.raises(ValueError, match="person") as exc_info:
            import asyncio

            asyncio.run(extract(text="text", schema_name="invalid", settings=settings))

        error_msg = str(exc_info.value)
        assert "company" in error_msg
        assert "event" in error_msg
        assert "invoice" in error_msg
        assert "person" in error_msg

    async def test_extract_calls_runner(self, settings: Settings) -> None:
        """Extract creates agent, session, and runner correctly."""
        mock_event = MagicMock()
        mock_event.content.parts = [MagicMock()]
        mock_event.content.parts[0].text = '{"name": "John", "age": 30}'

        async def mock_run_async(*args: object, **kwargs: object):  # type: ignore[no-untyped-def]
            yield mock_event

        with (
            patch("src.extractor.Agent") as mock_agent_cls,
            patch("src.extractor.Runner") as mock_runner_cls,
            patch("src.extractor.InMemorySessionService") as mock_session_cls,
        ):
            mock_session = AsyncMock()
            mock_session.id = "test-session-id"
            mock_session_cls.return_value.create_session = AsyncMock(return_value=mock_session)

            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            result = await extract(
                text="John is 30 years old",
                schema_name="person",
                settings=settings,
            )

            assert result == {"name": "John", "age": 30}
            mock_agent_cls.assert_called_once()
            call_kwargs = mock_agent_cls.call_args[1]
            assert call_kwargs["name"] == "extractor"
            assert call_kwargs["model"] == settings.default_model

    async def test_extract_handles_non_json_response(self, settings: Settings) -> None:
        """Extract handles non-JSON text responses gracefully."""
        mock_event = MagicMock()
        mock_event.content.parts = [MagicMock()]
        mock_event.content.parts[0].text = "This is not JSON"

        async def mock_run_async(*args: object, **kwargs: object):  # type: ignore[no-untyped-def]
            yield mock_event

        with (
            patch("src.extractor.Agent"),
            patch("src.extractor.Runner") as mock_runner_cls,
            patch("src.extractor.InMemorySessionService") as mock_session_cls,
        ):
            mock_session = AsyncMock()
            mock_session.id = "test-session-id"
            mock_session_cls.return_value.create_session = AsyncMock(return_value=mock_session)

            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            result = await extract(
                text="some text",
                schema_name="person",
                settings=settings,
            )

            assert "raw_text" in result

    async def test_extract_with_person_schema(self, settings: Settings) -> None:
        """Extract with person schema sets correct output_schema."""
        mock_event = MagicMock()
        mock_event.content.parts = [MagicMock()]
        mock_event.content.parts[0].text = '{"name": "Alice"}'

        async def mock_run_async(*args: object, **kwargs: object):  # type: ignore[no-untyped-def]
            yield mock_event

        with (
            patch("src.extractor.Agent") as mock_agent_cls,
            patch("src.extractor.Runner") as mock_runner_cls,
            patch("src.extractor.InMemorySessionService") as mock_session_cls,
        ):
            mock_session = AsyncMock()
            mock_session.id = "test-session-id"
            mock_session_cls.return_value.create_session = AsyncMock(return_value=mock_session)
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            await extract(text="Alice is an engineer", schema_name="person", settings=settings)

            call_kwargs = mock_agent_cls.call_args[1]
            assert call_kwargs["output_schema"] == SCHEMA_REGISTRY["person"]

    async def test_extract_with_company_schema(self, settings: Settings) -> None:
        """Extract with company schema sets correct output_schema."""
        mock_event = MagicMock()
        mock_event.content.parts = [MagicMock()]
        mock_event.content.parts[0].text = '{"name": "Acme"}'

        async def mock_run_async(*args: object, **kwargs: object):  # type: ignore[no-untyped-def]
            yield mock_event

        with (
            patch("src.extractor.Agent") as mock_agent_cls,
            patch("src.extractor.Runner") as mock_runner_cls,
            patch("src.extractor.InMemorySessionService") as mock_session_cls,
        ):
            mock_session = AsyncMock()
            mock_session.id = "test-session-id"
            mock_session_cls.return_value.create_session = AsyncMock(return_value=mock_session)
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            await extract(text="Acme Corp", schema_name="company", settings=settings)

            call_kwargs = mock_agent_cls.call_args[1]
            assert call_kwargs["output_schema"] == SCHEMA_REGISTRY["company"]

    async def test_extract_with_invoice_schema(self, settings: Settings) -> None:
        """Extract with invoice schema sets correct output_schema."""
        mock_event = MagicMock()
        mock_event.content.parts = [MagicMock()]
        mock_event.content.parts[0].text = '{"invoice_number": "INV-001"}'

        async def mock_run_async(*args: object, **kwargs: object):  # type: ignore[no-untyped-def]
            yield mock_event

        with (
            patch("src.extractor.Agent") as mock_agent_cls,
            patch("src.extractor.Runner") as mock_runner_cls,
            patch("src.extractor.InMemorySessionService") as mock_session_cls,
        ):
            mock_session = AsyncMock()
            mock_session.id = "test-session-id"
            mock_session_cls.return_value.create_session = AsyncMock(return_value=mock_session)
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            await extract(text="Invoice INV-001", schema_name="invoice", settings=settings)

            call_kwargs = mock_agent_cls.call_args[1]
            assert call_kwargs["output_schema"] == SCHEMA_REGISTRY["invoice"]

    async def test_extract_with_event_schema(self, settings: Settings) -> None:
        """Extract with event schema sets correct output_schema."""
        mock_event_data = MagicMock()
        mock_event_data.content.parts = [MagicMock()]
        mock_event_data.content.parts[0].text = '{"name": "PyCon"}'

        async def mock_run_async(*args: object, **kwargs: object):  # type: ignore[no-untyped-def]
            yield mock_event_data

        with (
            patch("src.extractor.Agent") as mock_agent_cls,
            patch("src.extractor.Runner") as mock_runner_cls,
            patch("src.extractor.InMemorySessionService") as mock_session_cls,
        ):
            mock_session = AsyncMock()
            mock_session.id = "test-session-id"
            mock_session_cls.return_value.create_session = AsyncMock(return_value=mock_session)
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            await extract(text="PyCon 2024", schema_name="event", settings=settings)

            call_kwargs = mock_agent_cls.call_args[1]
            assert call_kwargs["output_schema"] == SCHEMA_REGISTRY["event"]

    async def test_extract_returns_empty_dict_for_no_content(self, settings: Settings) -> None:
        """Extract returns empty dict when no events have content."""
        mock_event = MagicMock()
        mock_event.content = None

        async def mock_run_async(*args: object, **kwargs: object):  # type: ignore[no-untyped-def]
            yield mock_event

        with (
            patch("src.extractor.Agent"),
            patch("src.extractor.Runner") as mock_runner_cls,
            patch("src.extractor.InMemorySessionService") as mock_session_cls,
        ):
            mock_session = AsyncMock()
            mock_session.id = "test-session-id"
            mock_session_cls.return_value.create_session = AsyncMock(return_value=mock_session)
            mock_runner = MagicMock()
            mock_runner.run_async = mock_run_async
            mock_runner_cls.return_value = mock_runner

            result = await extract(text="some text", schema_name="person", settings=settings)

            assert result == {}
