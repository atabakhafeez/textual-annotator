"""A widget to allow annotating with free text."""

from __future__ import annotations

from textual import on
from textual.app import ComposeResult
from textual.widgets import Input

from .base_annotator import BaseAnnotator


class FreeTextAnnotator(BaseAnnotator):
    """A widget to allow annotating with free text."""

    BORDER_TITLE = "Free Text"

    def __init__(self) -> None:
        super().__init__()
        self.free_text: str | None = None

    def compose(self) -> ComposeResult:
        yield Input(placeholder="Freetext label...", id="annotator-input")

    @on(Input.Changed, "#annotator-input")
    def _track_free_text(self, event: Input.Changed) -> None:
        """Track the current free text label."""
        # Normalised to None so clearing the input (which posts a Changed
        # event of its own) can never leave an empty label behind.
        self.free_text = event.value.strip() or None

    def reset_input(self) -> None:
        """Clear the input ready for the next example."""
        self.query_one(Input).value = ""
        self.free_text = None
