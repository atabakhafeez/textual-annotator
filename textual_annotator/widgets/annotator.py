"""
This module contains the widgets for the annotator.
"""

from __future__ import annotations

from dataclasses import dataclass

from textual import on
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.message import Message
from textual.widget import Widget
from textual.widgets import Static, OptionList, Input
from textual.widgets.option_list import Option


@dataclass
class LabelSelected(Message):
    """A message to indicate the selected label"""

    label: str


class BaseAnnotator(Widget):
    """A base class for the annotator"""


class OptionsAnnotator(BaseAnnotator):
    """A widget to allow annotating options"""

    class AnnotationOption(Option):
        """A label for an annotation"""

        def __init__(self, label: str):
            super().__init__(label)
            self.label = label

    def __init__(self, options: list[str] = None):
        super().__init__()
        self._options = options

    def compose(self) -> ComposeResult:
        options = [self.AnnotationOption(label) for label in self._options]
        yield OptionList(*options, id="annotator-option-list")

    @on(OptionList.OptionSelected, "#annotator-option-list")
    def post_selected_label(self, event: OptionList.OptionSelected):
        """Post the selected label to the annotation viewer"""
        label = event.option.label
        self.post_message(LabelSelected(label))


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


class AnnotationViewer(Static):
    """A widget to show the current annotation data"""

    BORDER_TITLE = "Annotation Data"

    def compose(self) -> ComposeResult:
        yield Static("", id="annotation")


class Annotator(Widget):
    """The main widget to show the current annotation"""

    def __init__(self, options: list[str] = None, free_text: bool = False):
        super().__init__()
        self._options = options
        self._free_text = free_text

    def compose(self) -> ComposeResult:
        yield AnnotationViewer()

        with Vertical(id="annotator"):
            if self._options is not None:
                yield OptionsAnnotator(self._options)

            if self._free_text:
                yield FreeTextAnnotator()
