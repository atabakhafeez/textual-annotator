"""A widget to show the current annotation data"""
from __future__ import annotations

from textual.app import ComposeResult
from textual.widgets import Static

from textual_annotator.widgets.static_text_area import SpanSelectionTextArea


class AnnotationViewer(Static):
    """A widget to show the current annotation data"""

    BORDER_TITLE = "Annotation Data"

    def __init__(self, span_labelling: bool = False):
        super().__init__()
        self.span_labelling = span_labelling

    def compose(self) -> ComposeResult:
        if not self.span_labelling:
            yield Static("", id="annotation")
        else:
            yield SpanSelectionTextArea(id="annotation")

    def update_text(self, text: str):
        """Update the text of the annotation viewer"""
        if not self.span_labelling:
            self.query_one("#annotation").update(text)
        else:
            self.query_one("#annotation").load_text(text)
