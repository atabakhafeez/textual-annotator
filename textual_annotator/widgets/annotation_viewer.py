"""A widget to show the current annotation data."""

from __future__ import annotations

from textual.widgets import Static


class AnnotationViewer(Static):
    """A widget to show the example currently being annotated."""

    BORDER_TITLE = "Annotation Data"

    def update_text(self, text: str) -> None:
        """Update the text of the annotation viewer."""
        self.update(text)
