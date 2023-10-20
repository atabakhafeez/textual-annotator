"""A widget to allow annotating free text"""
from __future__ import annotations

from textual import on
from textual.app import ComposeResult
from textual.widgets import Input

from textual_annotator.widgets.annotators.base import BaseAnnotator


class FreeTextAnnotator(BaseAnnotator):
    """A widget to allow annotating free text"""

    def __init__(self):
        super().__init__()
        self.free_text = None

    def compose(self) -> ComposeResult:
        yield Input(placeholder="Freetext label...", id="annotator-input")

    @on(Input.Changed, "#annotator-input")
    def post_input(self, event: Input.Submitted):
        """Post the input to the annotation viewer"""
        self.free_text = event.value

    def reset_input(self):
        """Reset the input"""
        self.query_one(Input).value = ""
