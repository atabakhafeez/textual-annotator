"""
This module contains the widgets for the annotator.
"""

from __future__ import annotations

from textual import on
from textual.app import ComposeResult
from textual.containers import Vertical, Horizontal
from textual.widget import Widget
from textual.widgets import Button

from textual_annotator.messages import LabelSubmitted, LabelSkipped
from .annotation_viewer import AnnotationViewer
from .annotators.freetext_annotator import FreeTextAnnotator
from .annotators.options_annotator import OptionsAnnotator
from .annotators.spans_annotator import SpansAnnotator


# pylint: disable=fixme
# TODO: Fix scrolling
class Annotator(Widget):
    """The main widget to show the current annotation"""

    class SkipButton(Button):
        """A button to skip the current annotation"""

        def __init__(self):
            super().__init__("Skip", id="skip", variant="warning")

    class AcceptButton(Button):
        """A button to accept the current annotation"""

        def __init__(self):
            super().__init__("Accept", id="yes", variant="success")

    def __init__(
        self,
        options: list[str] = None,
        free_text: bool = False,
        span_labelling: bool = False,
    ):
        super().__init__()
        self._options = options
        self._free_text = free_text
        self._span_labelling = span_labelling

    def compose(self) -> ComposeResult:
        if not self._span_labelling:
            yield AnnotationViewer()

        with Vertical(id="annotator"):
            if self._span_labelling:
                yield SpansAnnotator()

            if self._options is not None:
                yield OptionsAnnotator(self._options)

            if self._free_text:
                yield FreeTextAnnotator()

            with Horizontal(id="buttons"):
                yield self.SkipButton()
                yield self.AcceptButton()

    @on(Button.Pressed)
    def _on_button_pressed(self, event: Button.Pressed):
        """Post a message when a button is pressed"""
        if event.button.id == "skip":
            self.post_message(LabelSkipped())
            return

        if self._options is not None:
            option_selected = self.query_one(OptionsAnnotator).option_selected
            print(option_selected)
            self.post_message(LabelSubmitted(label=option_selected))

        if self._free_text:
            free_text = self.query_one(FreeTextAnnotator).free_text
            self.post_message(LabelSubmitted(label=free_text))
            self.query_one(FreeTextAnnotator).reset_input()

        if self._span_labelling:
            spans = self.query_one(SpansAnnotator).spans
            self.post_message(LabelSubmitted(spans=spans))
            self.query_one(SpansAnnotator).reset_spans()

    def update_viewer(self, text: str):
        """Update the text of the annotation viewer"""
        if not self._span_labelling:
            self.query_one(AnnotationViewer).update_text(text)
        else:
            self.query_one(SpansAnnotator).load_text(text)
