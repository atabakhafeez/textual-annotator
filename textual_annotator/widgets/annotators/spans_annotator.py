"""A widget to allow labelling spans of the example text."""

from __future__ import annotations

from dataclasses import dataclass

from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.document._document import Location
from textual.message import Message
from textual.widget import Widget
from textual.widgets import Label, ListItem, ListView, RadioButton, RadioSet, TextArea

from textual_annotator.annotations import Span

from .base_annotator import BaseAnnotator

#: Used when the caller gives no labels, so the mode is usable out of the box.
DEFAULT_LABELS = ["SPAN"]


@dataclass
class SpanLabelled(Message):
    """Posted when a range of the example text has been selected."""

    start: int
    end: int


class SpansAnnotator(BaseAnnotator):
    """A widget to allow labelling spans of the example text."""

    BORDER_TITLE = "Spans Annotator"

    def __init__(self, options: list[str] | None = None):
        super().__init__()
        self._options = options or DEFAULT_LABELS
        self.spans: list[Span] = []

    def compose(self) -> ComposeResult:
        with RadioSet() as radio_set:
            radio_set.border_title = "Labels"
            # Pre-select the first label so a selection can be submitted
            # straight away, without poking at RadioSet internals.
            for index, label in enumerate(self._options):
                yield RadioButton(label=label, value=index == 0, name=label)
        yield SpanSelectableTextArea()
        yield SpansListView()

    @on(SpanLabelled)
    def _record_span(self, event: SpanLabelled) -> None:
        """Record the selected range against the active label."""
        span = Span(event.start, event.end, self.selected_label)
        self.spans.append(span)
        self.query_one(SpansListView).append_span(span)

    @property
    def selected_label(self) -> str:
        """The label currently selected in the radio set."""
        pressed = self.query_one(RadioSet).pressed_button
        return str(pressed.label) if pressed else self._options[0]

    def reset_spans(self) -> None:
        """Clear the spans ready for the next example."""
        self.spans = []
        self.query_one(SpansListView).reset_spans()

    def load_text(self, text: str) -> None:
        """Load the example text to be annotated."""
        self.query_one(SpanSelectableTextArea).load_text(text)
        self.query_one(SpansListView).text = text


class SpanSelectableTextArea(TextArea):
    """A read-only ``TextArea`` used to select spans rather than edit text.

    ``read_only`` (Textual 0.52) replaces the old trick of swallowing every
    printable key in ``_on_key``; ``show_cursor`` keeps the cursor visible so
    the selection is still steerable from the keyboard.
    """

    BORDER_TITLE = "Text"

    BINDINGS = [
        Binding("ctrl+left", "cursor_word_left(True)", "cursor word left", show=False),
        Binding(
            "ctrl+right", "cursor_word_right(True)", "cursor word right", show=False
        ),
        Binding(
            "enter",
            "submit_selection",
            "Label selection",
            tooltip="Label the selected text with the highlighted label",
            priority=True,
        ),
    ]

    def __init__(self) -> None:
        super().__init__(
            read_only=True,
            show_cursor=True,
            soft_wrap=True,
            show_line_numbers=False,
        )
        self.cursor_blink = False

    def action_submit_selection(self) -> None:
        """Label the current selection."""
        start, end = self.selection
        if start == end:
            self.notify("Select some text first", severity="warning")
            return

        self.post_message(SpanLabelled(*self.character_range(start, end)))

    def character_range(self, start: Location, end: Location) -> tuple[int, int]:
        """Convert a ``(row, column)`` selection into character offsets.

        ``Document.get_index_from_location`` (Textual 0.49) does the arithmetic
        that used to be walked line by line here.
        """
        top, bottom = sorted((start, end))
        return (
            self.document.get_index_from_location(top),
            self.document.get_index_from_location(bottom),
        )


class SpansListView(Widget):
    """A widget to display the spans labelled so far."""

    BORDER_TITLE = "Spans"

    def __init__(self) -> None:
        super().__init__()
        self.text = ""
        self._spans: list[Span] = []

    def compose(self) -> ComposeResult:
        yield ListView(*[self._span_to_list_item(span) for span in self._spans])

    def append_span(self, span: Span) -> None:
        """Append a span to the list."""
        self._spans.append(span)
        self.query_one(ListView).append(self._span_to_list_item(span))

    def _span_to_list_item(self, span: Span) -> ListItem:
        """Convert a span to a list item."""
        return ListItem(
            Label(
                f"[{span.label}] {self.text[span.start : span.end]!r}"
                f" ({span.start}–{span.end})",
                markup=False,
            )
        )

    def reset_spans(self) -> None:
        """Clear the spans."""
        self._spans = []
        self.query_one(ListView).clear()
