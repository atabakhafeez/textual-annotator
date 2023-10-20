"""A widget to show the current annotation data"""
from __future__ import annotations

from textual.app import ComposeResult
from textual.widgets import Static


class AnnotationViewer(Static):
    """A widget to show the current annotation data"""

    BORDER_TITLE = "Annotation Data"

    def compose(self) -> ComposeResult:
        yield Static("", id="annotation")

    def update_text(self, text: str):
        """Update the text of the annotation viewer"""
        self.query_one("#annotation").update(text)
