"""A widget to allow annotating options"""
from __future__ import annotations

from textual import on
from textual.app import ComposeResult
from textual.widgets import RadioSet, RadioButton

from textual_annotator.widgets.annotators.base import BaseAnnotator


class OptionsAnnotator(BaseAnnotator):
    """A widget to allow annotating options"""

    def __init__(self, options: list[str] = None):
        super().__init__()
        self._options = options
        self.option_selected = None

    def compose(self) -> ComposeResult:
        with RadioSet():
            for label in self._options:
                yield RadioButton(label=label, value=False, name=label)

    @on(RadioSet.Changed)
    def handle_changed(self, event: RadioSet.Changed):
        """Handle the event when a radio button is pressed"""
        print(event.pressed.name)
        self.option_selected = event.pressed.name
