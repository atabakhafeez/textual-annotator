"""A widget to allow annotating free text"""
from __future__ import annotations

from textual import on
from textual.app import ComposeResult
from textual.widgets import Input

from textual_annotator.widgets.annotators.base import BaseAnnotator
from textual_annotator.widgets.messages import LabelSelected


class FreeTextAnnotator(BaseAnnotator):
    """A widget to allow annotating free text"""

    def compose(self) -> ComposeResult:
        yield Input(placeholder="Freetext label...", id="annotator-input")

    @on(Input.Submitted, "#annotator-input")
    def post_input(self, event: Input.Submitted):
        """Post the input to the annotation viewer"""
        self.post_message(LabelSelected(event.value))
        self.reset_input()

    def reset_input(self):
        """Reset the input"""
        self.query_one(Input).value = ""
