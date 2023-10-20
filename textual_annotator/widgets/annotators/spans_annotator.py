"""A widget to allow free text span labelling"""

from dataclasses import dataclass
from typing import Tuple, List

from textual import events, on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.document._document import Location
from textual.message import Message
from textual.widgets import TextArea, RadioSet, RadioButton

from textual_annotator.annotations import Span
from textual_annotator.widgets.annotators.base import BaseAnnotator


@dataclass
class SpanLabelled(Message):
    """A message to indicate the selected label"""

    start: int
    end: int
    label: str


DUMMY_OPTIONS = ["dummy1", "dummy2", "dummy3"]


class SpansAnnotator(BaseAnnotator):
    """A widget to allow free text span labelling"""

    BORDER_TITLE = "Spans Annotator"

    def __init__(self, options: list[str] = None):
        super().__init__()
        if not options:
            options = DUMMY_OPTIONS
        self._options = options
        self.spans = None

    def compose(self) -> ComposeResult:
        with Vertical():
            with RadioSet() as radio_set:
                for label in self._options:
                    yield RadioButton(label=label, value=False, name=label)
                radio_set.border_title = "Labels"
            yield SpanSelectableTextArea()
            # pylint: disable=fixme
            # TODO: Add widget to show the spans


class SpanSelectableTextArea(TextArea):
    """A TextArea that allows for span annotation"""

    BORDER_TITLE = "Text"

    BINDINGS = [
        Binding("ctrl+left", "cursor_word_left(True)", "cursor word left", show=False),
        Binding(
            "ctrl+right", "cursor_word_right(True)", "cursor word right", show=False
        ),
    ]

    def __init__(self):
        super().__init__()
        self.cursor_blink = False
        self.show_line_numbers = False

        self.spans: List[Span] = []

    def on_mount(self) -> None:
        """Mount the widget"""

        super().on_mount()
        self.cursor_blink = False
        self.show_line_numbers = False

    async def _on_key(self, event: events.Key) -> None:
        """Ignore key events"""

        edit_keys = {"backspace", "delete", "enter"}
        if event.is_printable or event.name in edit_keys:
            event.stop()
            event.prevent_default()

    @on(TextArea.SelectionChanged)
    def _on_selection_changed(self, event: TextArea.SelectionChanged) -> None:
        start, end = event.selection

        if start != end:
            span_start, span_end = self.get_document_actual_span(start, end)
            selected_text = self.document.text[span_start : span_end + 1]

            self.spans.append(SpanLabelled(span_start, span_end, selected_text))

    def get_document_actual_span(
        self, start: Location, end: Location
    ) -> Tuple[int, int]:
        """Get the actual span of the document"""

        if start == end:
            return start, end

        top, bottom = sorted((start, end))
        top_row, top_column = top
        bottom_row, bottom_column = bottom

        lines = self.document.lines

        # Get the actual start
        actual_start = 0
        for i, line in enumerate(lines):
            if i == top_row:
                break
            actual_start += len(line) + 1
        actual_start += top_column

        # Get the actual end
        actual_end = 0
        for i, line in enumerate(lines):
            if i == bottom_row:
                break
            actual_end += len(line) + 1
        actual_end += bottom_column

        return actual_start, actual_end

    def reset_spans(self):
        """Reset the spans"""

        self.spans = []
