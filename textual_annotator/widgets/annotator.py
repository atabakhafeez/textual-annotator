"""
This module contains the widgets for the annotator.
"""

from __future__ import annotations

from dataclasses import dataclass

from textual import on
from textual.app import ComposeResult
from textual.message import Message
from textual.widget import Widget
from textual.widgets import Static, OptionList
from textual.widgets.option_list import Option


class AnnotationLabel(Option):
    """A label for an annotation"""

    def __init__(self, label: str):
        super().__init__(label)
        self.label = label


class AnnotationViewer(Static):
    """A widget to show the current annotation data"""

    BORDER_TITLE = "Annotation Data"

    def compose(self) -> ComposeResult:
        yield Static("", id="annotation")


class Annotator(Widget):
    """The main widget to show the current annotation"""

    @dataclass
    class LabelSelection(Message):
        """A message to indicate the selected label"""

        label: str

    def __init__(self, options: list[str] = None):
        super().__init__()
        self._options = options

    def compose(self) -> ComposeResult:
        yield AnnotationViewer()
        options = [AnnotationLabel(label) for label in self._options]
        yield OptionList(*options, id="annotator-option-list")

    @on(OptionList.OptionSelected, "#annotator-option-list")
    def post_selected_label(self, event: OptionList.OptionSelected):
        """Post the selected label to the annotation viewer"""
        label = event.option.label
        self.post_message(self.LabelSelection(label))
