"""A widget to allow annotating with a fixed set of options."""

from __future__ import annotations

from textual import on
from textual.app import ComposeResult
from textual.widgets import RadioButton, RadioSet

from .base_annotator import BaseAnnotator


class OptionsAnnotator(BaseAnnotator):
    """A widget to allow annotating with a fixed set of options."""

    BORDER_TITLE = "Options"

    def __init__(self, options: list[str]):
        super().__init__()
        self._options = options
        self.option_selected: str | None = None

    def compose(self) -> ComposeResult:
        with RadioSet():
            for label in self._options:
                yield RadioButton(label=label, name=label)

    @on(RadioSet.Changed)
    def _track_selected_option(self, event: RadioSet.Changed) -> None:
        """Track the selected option."""
        self.option_selected = event.pressed.name
