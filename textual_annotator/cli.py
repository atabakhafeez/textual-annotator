"""CLI for the textual annotator."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Annotated

import typer

from textual_annotator import __version__
from textual_annotator.annotations import DEFAULT_OUTPUT
from textual_annotator.app import TextualAnnotator

app = typer.Typer(add_completion=False, help=__doc__)


def read_examples(data: Path, column: str) -> list[str]:
    """Read the examples to annotate from a CSV file.

    Uses the stdlib ``csv`` module: the tool only ever needed one column of
    text, which is not worth a pandas dependency.
    """
    with data.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise typer.BadParameter(f"{data} is empty")
        if column not in reader.fieldnames:
            raise typer.BadParameter(
                f"No {column!r} column in {data} "
                f"(found: {', '.join(reader.fieldnames)})"
            )
        return [row[column] for row in reader if (row[column] or "").strip()]


@app.command()
def run(
    data: Annotated[Path, typer.Argument(help="Path to the CSV data to annotate")],
    options: Annotated[
        list[str] | None,
        typer.Option(
            "--option",
            "-o",
            help="A label to choose from. Repeat for each label. "
            "Doubles as the span labels when --span-labelling is used.",
        ),
    ] = None,
    free_text: Annotated[
        bool, typer.Option("--free-text", help="Annotate with a free text label")
    ] = False,
    span_labelling: Annotated[
        bool,
        typer.Option("--span-labelling", help="Label spans within the example text"),
    ] = False,
    text_column: Annotated[
        str, typer.Option("--text-column", help="CSV column holding the text")
    ] = "Text",
    output: Annotated[
        Path, typer.Option("--output", help="Where to write the annotations")
    ] = DEFAULT_OUTPUT,
) -> None:
    """Annotate the examples in a CSV file."""
    if not (options or free_text or span_labelling):
        raise typer.BadParameter(
            "Choose at least one annotation mode: --option, --free-text "
            "or --span-labelling"
        )

    examples = read_examples(data, text_column)
    if not examples:
        raise typer.BadParameter(f"No examples found in {data}")

    TextualAnnotator(
        examples=examples,
        options=options,
        free_text=free_text,
        span_labelling=span_labelling,
        output=output,
    ).run()


@app.command()
def version() -> None:
    """Show the installed version."""
    typer.echo(__version__)


if __name__ == "__main__":
    app()
