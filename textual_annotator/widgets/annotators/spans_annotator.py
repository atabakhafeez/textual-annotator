"""A widget to allow free text span labelling"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple, List

from textual import events, on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.document._document import Location
from textual.message import Message
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import TextArea, RadioSet, RadioButton, ListView, ListItem, Label

from textual_annotator.annotations import Span
from .base_annotator import BaseAnnotator


@dataclass
class SpanLabelled(Message):
    """A message to indicate the selected label"""

    start: int
    end: int
    label: str | None = None


DUMMY_OPTIONS = ["dummy1", "dummy2", "dummy3"]


class SpansAnnotator(BaseAnnotator):
    """A widget to allow free text span labelling"""

    BORDER_TITLE = "Spans Annotator"

    spans: List[Span] = reactive([], always_update=True)

    def __init__(self, options: list[str] = None):
        super().__init__()
        if not options:
            options = DUMMY_OPTIONS
        self._options = options
        self.spans = []

    def compose(self) -> ComposeResult:
        with Vertical():
            with RadioSet() as radio_set:
                for label in self._options:
                    yield RadioButton(label=label, value=False, name=label)
                radio_set.border_title = "Labels"
                # pylint: disable=protected-access
                radio_set._selected = 0
                radio_set.action_toggle()
            yield SpanSelectableTextArea()
            yield SpansListView()

    @on(SpanLabelled)
    def _on_span_labelled(self, event: SpanLabelled) -> None:
        """Handle the span labelled event"""
        option = self._get_selected_option()
        span = Span(event.start, event.end, option)

        self.spans.append(span)
        self.query_one(SpansListView).append_span(span)

    def _get_selected_option(self) -> str:
        """Get the selected option"""

        return str(self.query_one(RadioSet).pressed_button.label)

    def reset_spans(self):
        """Reset the spans"""

        self.spans = []
        self.query_one(SpansListView).reset_spans()

    def load_text(self, text: str):
        """Load the text into the text area"""

        self.query_one(SpanSelectableTextArea).load_text(text)
        self.query_one(SpansListView).text = text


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

        self._span = None

    def on_mount(self) -> None:
        """Mount the widget"""

        super().on_mount()
        self.cursor_blink = False
        self.show_line_numbers = False
        self._bindings.bind(
            "enter", "submit_selection", "Submit selection", show=True, priority=True
        )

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
            self._span = SpanLabelled(span_start, span_end)

    def action_submit_selection(self):
        """Submit the current selection"""
        if self._span:
            self.post_message(self._span)
            self._span = None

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


class SpansListView(Widget):
    """A widget to display the spans"""

    BORDER_TITLE = "Spans"

    def __init__(self):
        super().__init__()
        self.text = ""
        self._spans = []

    def compose(self) -> ComposeResult:
        yield ListView(*self._spans_to_list_items())

    def append_span(self, span: Span) -> None:
        """Append a span"""
        self._spans.append(span)
        self.query_one(ListView).append(self._span_to_list_item(span))

    def _span_to_list_item(self, span: Span) -> ListItem:
        """Convert a span to a list item"""

        return ListItem(
            Label(
                f"Start: {span.start} End: {span.end}"
                f" Label: {span.label} Text: {self.text[span.start:span.end]}"
            )
        )

    def _spans_to_list_items(self) -> list[ListItem]:
        """Convert the spans to list items"""

        return [self._span_to_list_item(span) for span in self._spans]

    def reset_spans(self):
        """Reset the spans"""
        self._spans = []
        self.query_one(ListView).clear()
