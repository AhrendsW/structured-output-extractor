"""Tests for the pipeline module."""

from unittest.mock import AsyncMock, patch

from src.config import Settings
from src.pipeline import batch_extract


class TestBatchExtract:
    """Tests for the batch_extract function."""

    async def test_batch_extract_calls_extract_for_each_text(self, settings: Settings) -> None:
        """batch_extract calls extract once per input text."""
        texts = ["Alice is 30", "Bob is 25", "Carol is 40"]
        mock_results = [
            {"name": "Alice", "age": 30},
            {"name": "Bob", "age": 25},
            {"name": "Carol", "age": 40},
        ]

        with patch("src.pipeline.extract", new_callable=AsyncMock) as mock_extract:
            mock_extract.side_effect = mock_results

            results = await batch_extract(texts=texts, schema_name="person", settings=settings)

            assert len(results) == 3
            assert mock_extract.call_count == 3
            assert results == mock_results

    async def test_batch_extract_empty_list(self, settings: Settings) -> None:
        """batch_extract returns empty list for empty input."""
        with patch("src.pipeline.extract", new_callable=AsyncMock) as mock_extract:
            results = await batch_extract(texts=[], schema_name="person", settings=settings)

            assert results == []
            mock_extract.assert_not_called()

    async def test_batch_extract_passes_schema_name(self, settings: Settings) -> None:
        """batch_extract passes the correct schema_name to extract."""
        with patch("src.pipeline.extract", new_callable=AsyncMock) as mock_extract:
            mock_extract.return_value = {"name": "Acme"}

            await batch_extract(texts=["Acme Corp"], schema_name="company", settings=settings)

            call_kwargs = mock_extract.call_args[1]
            assert call_kwargs["schema_name"] == "company"
