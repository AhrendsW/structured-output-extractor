"""I/O utilities for reading input files and writing output."""

import csv
import json
from pathlib import Path


def read_input(file_path: str) -> list[str]:
    """Read text inputs from a file.

    Supports .txt (one entry per line), .json (list of strings), and .csv (first column).

    Args:
        file_path: Path to the input file.

    Returns:
        List of text strings.

    Raises:
        ValueError: If the file format is unsupported.
    """
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".txt":
        text = path.read_text(encoding="utf-8")
        return [line.strip() for line in text.splitlines() if line.strip()]

    if suffix == ".json":
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return [str(item) for item in data]
        raise ValueError("JSON file must contain a list of strings.")

    if suffix == ".csv":
        rows: list[str] = []
        with path.open(encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            for row in reader:
                if row:
                    rows.append(row[0].strip())
        return [r for r in rows if r]

    raise ValueError(f"Unsupported file format: '{suffix}'. Supported: .txt, .json, .csv")


def write_output(data: list[dict], output_path: str, fmt: str = "json") -> None:
    """Write extraction results to a file.

    Args:
        data: List of extracted data dictionaries.
        output_path: Path to the output file.
        fmt: Output format, either 'json' or 'csv'.

    Raises:
        ValueError: If the format is unsupported.
    """
    path = Path(output_path)

    if fmt == "json":
        with path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return

    if fmt == "csv":
        if not data:
            path.write_text("", encoding="utf-8")
            return

        fieldnames: list[str] = []
        for row in data:
            for key in row:
                if key not in fieldnames:
                    fieldnames.append(key)

        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        return

    raise ValueError(f"Unsupported output format: '{fmt}'. Supported: json, csv")
