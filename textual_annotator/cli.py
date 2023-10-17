"""
CLI for the textual annotator
"""

from pathlib import Path

import pandas as pd
import typer

from textual_annotator.app import TextualAnnotator

app = typer.Typer()


@app.command()
def run(
    data: Path = typer.Argument(..., help="Path to the data to annotate"),
    options: list[str] = typer.Option(None, help="List of options to annotate"),
):
    """Run the textual annotator"""

    df = pd.read_csv(data)
    examples = df["Text"].tolist()
    annotator = TextualAnnotator(
        examples=examples,
        options=options,
    )
    annotator.run()


if __name__ == "__main__":
    app()
