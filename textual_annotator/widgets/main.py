"""
This module contains the widgets for the annotator.
"""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widget import Widget

from .annotation_viewer import AnnotationViewer
from .annotators.freetext_annotator import FreeTextAnnotator
from .annotators.options_annotator import OptionsAnnotator


class AnnotatorMain(Widget):
    """The main widget to show the current annotation"""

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
        yield AnnotationViewer(span_labelling=self._span_labelling)

        with Vertical(id="annotator"):
            if self._options is not None:
                yield OptionsAnnotator(self._options)

            if self._free_text:
                yield FreeTextAnnotator()
