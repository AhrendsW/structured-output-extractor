"""Tests for CLI commands."""

from pathlib import Path
from unittest.mock import AsyncMock, patch

from typer.testing import CliRunner

from src.cli import app

runner = CliRunner()


class TestListSchemas:
    """Tests for the list-schemas command."""

    def test_list_schemas_succeeds(self) -> None:
        """Test that list-schemas command runs successfully."""
        result = runner.invoke(app, ["list-schemas"])
        assert result.exit_code == 0

    def test_list_schemas_shows_all_schemas(self) -> None:
        """Test that list-schemas output contains all registered schemas."""
        result = runner.invoke(app, ["list-schemas"])
        assert result.exit_code == 0
        assert "person" in result.output
        assert "company" in result.output
        assert "invoice" in result.output
        assert "event" in result.output

    def test_list_schemas_shows_fields(self) -> None:
        """Test that list-schemas output contains field names."""
        result = runner.invoke(app, ["list-schemas"])
        assert result.exit_code == 0
        assert "name" in result.output


class TestExtractCommand:
    """Tests for the extract command."""

    def test_extract_help(self) -> None:
        """Test that extract --help shows options."""
        result = runner.invoke(app, ["extract", "--help"])
        assert result.exit_code == 0
        assert "--text" in result.output
        assert "--file" in result.output
        assert "--schema" in result.output
        assert "--output" in result.output
        assert "--format" in result.output

    def test_extract_no_input_fails(self) -> None:
        """Test that extract without text or file fails."""
        result = runner.invoke(app, ["extract"])
        assert result.exit_code == 1

    def test_extract_unknown_schema_fails(self) -> None:
        """Test that extract with unknown schema fails."""
        result = runner.invoke(app, ["extract", "--text", "test data", "--schema", "nonexistent"])
        assert result.exit_code == 1
        assert "Unknown schema" in result.output

    def test_extract_with_text(self) -> None:
        """Test extract command with --text flag and mocked extractor."""
        with patch("src.cli.extract_single", new_callable=AsyncMock) as mock_extract:
            mock_extract.return_value = {"name": "Alice", "age": 30}

            result = runner.invoke(
                app, ["extract", "--text", "Alice is 30 years old", "--schema", "person"]
            )
            assert result.exit_code == 0
            mock_extract.assert_called_once()

    def test_extract_with_file(self, tmp_path: Path) -> None:
        """Test extract command with --file flag."""
        input_file = tmp_path / "input.txt"
        input_file.write_text("Alice is 30\n")

        with patch("src.cli.extract_single", new_callable=AsyncMock) as mock_extract:
            mock_extract.return_value = {"name": "Alice", "age": 30}

            result = runner.invoke(
                app, ["extract", "--file", str(input_file), "--schema", "person"]
            )
            assert result.exit_code == 0

    def test_extract_with_output_file(self, tmp_path: Path) -> None:
        """Test extract command writes to output file."""
        output_file = tmp_path / "output.json"

        with patch("src.cli.extract_single", new_callable=AsyncMock) as mock_extract:
            mock_extract.return_value = {"name": "Alice", "age": 30}

            result = runner.invoke(
                app,
                [
                    "extract",
                    "--text",
                    "Alice is 30",
                    "--schema",
                    "person",
                    "--output",
                    str(output_file),
                ],
            )
            assert result.exit_code == 0
            assert "Output written to" in result.output
            assert output_file.exists()

    def test_extract_file_empty_content(self, tmp_path: Path) -> None:
        """Test extract with empty file produces warning."""
        input_file = tmp_path / "empty.txt"
        input_file.write_text("")

        result = runner.invoke(app, ["extract", "--file", str(input_file), "--schema", "person"])
        assert result.exit_code == 1


class TestBatchCommand:
    """Tests for the batch command."""

    def test_batch_help(self) -> None:
        """Test that batch --help shows options."""
        result = runner.invoke(app, ["batch", "--help"])
        assert result.exit_code == 0
        assert "--file" in result.output
        assert "--schema" in result.output
        assert "--output" in result.output
        assert "--format" in result.output

    def test_batch_unknown_schema_fails(self) -> None:
        """Test that batch with unknown schema fails."""
        result = runner.invoke(app, ["batch", "--file", "input.txt", "--schema", "nonexistent"])
        assert result.exit_code == 1
        assert "Unknown schema" in result.output

    def test_batch_with_file(self, tmp_path: Path) -> None:
        """Test batch command processes file and prints results."""
        input_file = tmp_path / "input.txt"
        input_file.write_text("Alice is 30\nBob is 25\n")

        with patch("src.cli.batch_extract", new_callable=AsyncMock) as mock_batch:
            mock_batch.return_value = [
                {"name": "Alice", "age": 30},
                {"name": "Bob", "age": 25},
            ]

            result = runner.invoke(app, ["batch", "--file", str(input_file), "--schema", "person"])
            assert result.exit_code == 0
            mock_batch.assert_called_once()

    def test_batch_with_output_file(self, tmp_path: Path) -> None:
        """Test batch command writes to output file."""
        input_file = tmp_path / "input.txt"
        input_file.write_text("Alice is 30\n")
        output_file = tmp_path / "output.json"

        with patch("src.cli.batch_extract", new_callable=AsyncMock) as mock_batch:
            mock_batch.return_value = [{"name": "Alice", "age": 30}]

            result = runner.invoke(
                app,
                [
                    "batch",
                    "--file",
                    str(input_file),
                    "--schema",
                    "person",
                    "--output",
                    str(output_file),
                ],
            )
            assert result.exit_code == 0
            assert "Output written to" in result.output
            assert output_file.exists()

    def test_batch_empty_file(self, tmp_path: Path) -> None:
        """Test batch with empty file produces warning."""
        input_file = tmp_path / "empty.txt"
        input_file.write_text("")

        result = runner.invoke(app, ["batch", "--file", str(input_file), "--schema", "person"])
        assert result.exit_code == 1
