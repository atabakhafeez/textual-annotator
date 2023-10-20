"""A widget to allow annotating options"""
from __future__ import annotations

from textual import on
from textual.app import ComposeResult
from textual.widgets import OptionList
from textual.widgets._option_list import Option

from textual_annotator.widgets.annotators.base import BaseAnnotator
from textual_annotator.widgets.messages import LabelSelected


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
