"""CLI interface for Structured Output Extractor using Typer and Rich."""

import asyncio

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.config import get_settings
from src.extractor import extract as extract_single
from src.io import read_input, write_output
from src.pipeline import batch_extract
from src.schemas import SCHEMA_REGISTRY

app = typer.Typer(
    name="extractor",
    help="Extract structured data from free text via Google ADK output_schema.",
)
console = Console()


@app.command()
def extract(
    text: str = typer.Option(None, "--text", "-t", help="Text to extract data from."),
    file: str = typer.Option(None, "--file", "-f", help="Path to a text file to extract from."),
    schema: str = typer.Option("person", "--schema", "-s", help="Schema to use for extraction."),
    output: str = typer.Option(None, "--output", "-o", help="Output file path."),
    fmt: str = typer.Option("json", "--format", help="Output format (json, csv)."),
) -> None:
    """Extract structured data from a single text input or file."""
    if text is None and file is None:
        console.print("[red]Error:[/red] Provide either --text or --file.")
        raise typer.Exit(code=1)

    if schema not in SCHEMA_REGISTRY:
        console.print(f"[red]Error:[/red] Unknown schema '{schema}'.")
        raise typer.Exit(code=1)

    settings = get_settings()

    if file:
        texts = read_input(file)
        if not texts:
            console.print("[yellow]Warning:[/yellow] No text found in file.")
            raise typer.Exit(code=1)
        input_text = texts[0]
    else:
        input_text = text  # type: ignore[assignment]

    result = asyncio.run(extract_single(text=input_text, schema_name=schema, settings=settings))

    if output:
        write_output([result], output, fmt=fmt)
        console.print(f"[green]Output written to {output}[/green]")
    else:
        console.print_json(data=result)


@app.command()
def batch(
    file: str = typer.Option(..., "--file", "-f", help="Path to input file with multiple texts."),
    schema: str = typer.Option("person", "--schema", "-s", help="Schema to use for extraction."),
    output: str = typer.Option(None, "--output", "-o", help="Output file path."),
    fmt: str = typer.Option("json", "--format", help="Output format (json, csv)."),
) -> None:
    """Batch extract structured data from a file with multiple text entries."""
    if schema not in SCHEMA_REGISTRY:
        console.print(f"[red]Error:[/red] Unknown schema '{schema}'.")
        raise typer.Exit(code=1)

    settings = get_settings()
    texts = read_input(file)

    if not texts:
        console.print("[yellow]Warning:[/yellow] No text found in file.")
        raise typer.Exit(code=1)

    console.print(f"[cyan]Processing {len(texts)} texts with schema '{schema}'...[/cyan]")
    results = asyncio.run(batch_extract(texts=texts, schema_name=schema, settings=settings))

    if output:
        write_output(results, output, fmt=fmt)
        console.print(f"[green]Output written to {output}[/green]")
    else:
        for i, result in enumerate(results):
            console.print(Panel(f"[bold]Result {i + 1}[/bold]"))
            console.print_json(data=result)


@app.command(name="list-schemas")
def list_schemas() -> None:
    """List all available extraction schemas."""
    table = Table(title="Available Schemas")
    table.add_column("Name", style="cyan")
    table.add_column("Fields", style="green")

    for name, schema_class in sorted(SCHEMA_REGISTRY.items()):
        fields = ", ".join(schema_class.model_fields.keys())
        table.add_row(name, fields)

    console.print(table)


def main() -> None:
    """Entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
