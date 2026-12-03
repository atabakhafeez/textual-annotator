"""The main annotator widget."""

from __future__ import annotations

from textual import on
from textual.app import ComposeResult
from textual.containers import Horizontal, VerticalScroll
from textual.widget import Widget
from textual.widgets import Button

from textual_annotator.messages import LabelSkipped, LabelSubmitted

from .annotation_viewer import AnnotationViewer
from .annotators.freetext_annotator import FreeTextAnnotator
from .annotators.options_annotator import OptionsAnnotator
from .annotators.spans_annotator import SpansAnnotator


class Annotator(Widget):
    """The main widget to show the current annotation."""

    class SkipButton(Button):
        """A button to skip the current annotation."""

        def __init__(self) -> None:
            super().__init__("Skip", id="skip", variant="warning")

    class AcceptButton(Button):
        """A button to accept the current annotation."""

        def __init__(self) -> None:
            super().__init__("Accept", id="accept", variant="success")

    def __init__(
        self,
        options: list[str] | None = None,
        free_text: bool = False,
        span_labelling: bool = False,
    ):
        super().__init__()
        self._options = options
        self._free_text = free_text
        self._span_labelling = span_labelling

    def compose(self) -> ComposeResult:
        # A single scrolling body keeps the annotators scrollable without each
        # one fighting the others for scroll offset, and leaves the buttons
        # docked at the bottom.
        with VerticalScroll(id="annotator-body"):
            if self._span_labelling:
                yield SpansAnnotator(self._options)
            else:
                yield AnnotationViewer()

            # In span mode the options are the span labels, so the radio set
            # lives inside SpansAnnotator rather than beside it.
            if self._options is not None and not self._span_labelling:
                yield OptionsAnnotator(self._options)

            if self._free_text:
                yield FreeTextAnnotator()

        with Horizontal(id="buttons"):
            yield self.SkipButton()
            yield self.AcceptButton()

    @on(Button.Pressed, "#skip")
    def _skip(self) -> None:
        """Skip the current example."""
        self.reset()
        self.post_message(LabelSkipped())

    @on(Button.Pressed, "#accept")
    def _accept(self) -> None:
        """Submit everything the active annotators collected, as one message."""
        label: str | None = None
        spans = []

        if self._options is not None and not self._span_labelling:
            label = self.query_one(OptionsAnnotator).option_selected

        if self._free_text:
            label = self.query_one(FreeTextAnnotator).free_text

        if self._span_labelling:
            spans = list(self.query_one(SpansAnnotator).spans)

        self.reset()
        self.post_message(LabelSubmitted(label=label, spans=spans))

    def reset(self) -> None:
        """Clear the annotators ready for the next example."""
        if self._free_text:
            self.query_one(FreeTextAnnotator).reset_input()

        if self._span_labelling:
            self.query_one(SpansAnnotator).reset_spans()

    def update_viewer(self, text: str) -> None:
        """Show ``text`` as the example to annotate."""
        if self._span_labelling:
            self.query_one(SpansAnnotator).load_text(text)
        else:
            self.query_one(AnnotationViewer).update_text(text)
