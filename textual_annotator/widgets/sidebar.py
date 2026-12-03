"""The sidebar, showing info about the current annotation project."""

from __future__ import annotations

from dataclasses import dataclass

from textual.app import ComposeResult
from textual.containers import Vertical, VerticalGroup
from textual.message import Message
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Label, ProgressBar, Static


class ProgressCount(Widget):
    """A widget to show the progress count."""

    count: reactive[int] = reactive(0)

    def __init__(self, total_examples: int = 0):
        super().__init__()
        self.total_examples = total_examples

    def render(self) -> str:
        return f"{self.count} of {self.total_examples}"


class AnnotationProgress(Widget):
    """A widget to show the annotation progress."""

    @dataclass
    class AnnotationComplete(Message):
        """Posted when every example has been annotated."""

    def __init__(self, total_examples: int = 0):
        super().__init__()
        self.total_examples = total_examples

    def compose(self) -> ComposeResult:
        yield Label("Progress: ", id="progress-label")
        yield ProgressBar(total=self.total_examples, show_eta=False, name="Progress")
        yield ProgressCount(total_examples=self.total_examples)

    def update(self, count: int) -> None:
        """Set the number of examples annotated so far."""
        self.query_one(ProgressBar).update(progress=count)
        self.query_one(ProgressCount).count = count

        if count == self.total_examples:
            self.post_message(self.AnnotationComplete())


class Sidebar(Widget):
    """A sidebar widget to show info about the current annotation project."""

    def __init__(self, total_examples: int):
        super().__init__()
        self.total_examples = total_examples

    def compose(self) -> ComposeResult:
        # Styled from app.tcss rather than with component styles baked into
        # rich.Text, so the sidebar follows whichever theme is active.
        with VerticalGroup(id="sidebar-header-container"):
            yield Static("Textual Annotator", classes="app-title")
            yield Static("Annotate data in your terminal", classes="app-subtitle")

        with Vertical(id="sidebar-body-container"), VerticalGroup(id="progress"):
            yield AnnotationProgress(total_examples=self.total_examples)
