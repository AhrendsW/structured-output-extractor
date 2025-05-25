"""Tests for I/O utilities."""

import json
from pathlib import Path

import pytest

from src.io import read_input, write_output


class TestReadInput:
    """Tests for the read_input function."""

    def test_read_txt_file(self, tmp_path: Path) -> None:
        """Test reading a .txt file with one entry per line."""
        file = tmp_path / "input.txt"
        file.write_text("Alice is 30\nBob is 25\nCarol is 40\n")

        result = read_input(str(file))

        assert result == ["Alice is 30", "Bob is 25", "Carol is 40"]

    def test_read_txt_file_skips_blank_lines(self, tmp_path: Path) -> None:
        """Test that blank lines are skipped in .txt files."""
        file = tmp_path / "input.txt"
        file.write_text("Alice\n\n  \nBob\n")

        result = read_input(str(file))

        assert result == ["Alice", "Bob"]

    def test_read_json_file(self, tmp_path: Path) -> None:
        """Test reading a .json file with a list of strings."""
        file = tmp_path / "input.json"
        file.write_text(json.dumps(["Alice is 30", "Bob is 25"]))

        result = read_input(str(file))

        assert result == ["Alice is 30", "Bob is 25"]

    def test_read_json_file_non_list_raises(self, tmp_path: Path) -> None:
        """Test that a non-list JSON file raises ValueError."""
        file = tmp_path / "input.json"
        file.write_text(json.dumps({"name": "Alice"}))

        with pytest.raises(ValueError, match="must contain a list"):
            read_input(str(file))

    def test_read_csv_file(self, tmp_path: Path) -> None:
        """Test reading a .csv file (first column)."""
        file = tmp_path / "input.csv"
        file.write_text("Alice is 30,extra\nBob is 25,extra\n")

        result = read_input(str(file))

        assert result == ["Alice is 30", "Bob is 25"]

    def test_read_csv_file_skips_empty_rows(self, tmp_path: Path) -> None:
        """Test that empty rows are skipped in .csv files."""
        file = tmp_path / "input.csv"
        file.write_text("Alice\n\nBob\n")

        result = read_input(str(file))

        assert result == ["Alice", "Bob"]

    def test_unsupported_format_raises(self, tmp_path: Path) -> None:
        """Test that unsupported file format raises ValueError."""
        file = tmp_path / "input.xml"
        file.write_text("<data>test</data>")

        with pytest.raises(ValueError, match="Unsupported file format"):
            read_input(str(file))

    def test_read_txt_file_empty(self, tmp_path: Path) -> None:
        """Test reading an empty .txt file returns empty list."""
        file = tmp_path / "input.txt"
        file.write_text("")

        result = read_input(str(file))

        assert result == []

    def test_read_json_converts_non_strings(self, tmp_path: Path) -> None:
        """Test that non-string items in JSON list are converted to strings."""
        file = tmp_path / "input.json"
        file.write_text(json.dumps([1, 2, 3]))

        result = read_input(str(file))

        assert result == ["1", "2", "3"]


class TestWriteOutput:
    """Tests for the write_output function."""

    def test_write_json(self, tmp_path: Path) -> None:
        """Test writing output in JSON format."""
        output = tmp_path / "output.json"
        data = [{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}]

        write_output(data, str(output), fmt="json")

        content = json.loads(output.read_text())
        assert content == data

    def test_write_csv(self, tmp_path: Path) -> None:
        """Test writing output in CSV format."""
        output = tmp_path / "output.csv"
        data = [{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}]

        write_output(data, str(output), fmt="csv")

        lines = output.read_text().strip().splitlines()
        assert lines[0] == "name,age"
        assert "Alice" in lines[1]
        assert "Bob" in lines[2]

    def test_write_csv_empty_data(self, tmp_path: Path) -> None:
        """Test writing CSV with empty data produces empty file."""
        output = tmp_path / "output.csv"

        write_output([], str(output), fmt="csv")

        assert output.read_text() == ""

    def test_write_json_empty_data(self, tmp_path: Path) -> None:
        """Test writing JSON with empty data produces empty list."""
        output = tmp_path / "output.json"

        write_output([], str(output), fmt="json")

        content = json.loads(output.read_text())
        assert content == []

    def test_unsupported_format_raises(self, tmp_path: Path) -> None:
        """Test that unsupported output format raises ValueError."""
        output = tmp_path / "output.xml"

        with pytest.raises(ValueError, match="Unsupported output format"):
            write_output([{"a": 1}], str(output), fmt="xml")

    def test_write_csv_with_heterogeneous_keys(self, tmp_path: Path) -> None:
        """Test CSV output handles rows with different keys."""
        output = tmp_path / "output.csv"
        data = [{"name": "Alice"}, {"name": "Bob", "age": 25}]

        write_output(data, str(output), fmt="csv")

        lines = output.read_text().strip().splitlines()
        assert "name" in lines[0]
        assert "age" in lines[0]

    def test_write_json_default_format(self, tmp_path: Path) -> None:
        """Test that default format is json."""
        output = tmp_path / "output.json"
        data = [{"name": "Alice"}]

        write_output(data, str(output))

        content = json.loads(output.read_text())
        assert content == data
