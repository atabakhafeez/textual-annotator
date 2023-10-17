"""
This module contains the widgets for the sidebar.
"""

from __future__ import annotations

from dataclasses import dataclass

from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.message import Message
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Label, ProgressBar, Static


class ProgressCount(Widget):
    """A widget to show the progress count"""

    count: int = reactive(0)

    def __init__(self, total_examples: int = 0):
        super().__init__()
        self.total_examples = total_examples

    def render(self) -> str:
        return f"{self.count} of {self.total_examples}"


class AnnotationProgress(Widget):
    """A widget to show the annotation progress"""

    @dataclass
    class AnnotationComplete(Message):
        """A message to indicate the annotation is complete"""

    def __init__(self, total_examples: int = 0):
        super().__init__()
        self.total_examples = total_examples

    def compose(self) -> ComposeResult:
        yield Label("Progress: ", id="progress-label")
        yield ProgressBar(total=self.total_examples, show_eta=False, name="Progress")
        yield ProgressCount(total_examples=self.total_examples)

    def update(self, count: int):
        """Advance the progress"""
        self.query_one(ProgressBar).update(progress=count)
        self.query_one(ProgressCount).count = count

        if count == self.total_examples:
            self.post_message(self.AnnotationComplete())


class Sidebar(Widget):
    """A sidebar widget to show info about the current annotation project"""

    COMPONENT_CLASSES = {"app-title", "app-subtitle"}

    def __init__(self, total_examples: int):
        super().__init__()
        self.total_examples = total_examples

    def compose(self) -> ComposeResult:
        with Vertical(id="sidebar-header-container"):
            yield Static(
                Text(
                    "Textual Annotator",
                    style=self.get_component_rich_style("app-title"),
                )
            )
            yield Static(
                Text(
                    "Annotate data in your terminal",
                    style=self.get_component_rich_style("app-subtitle"),
                )
            )

        with Vertical(id="sidebar-body-container"):
            with Vertical(id="progress"):
                yield AnnotationProgress(total_examples=self.total_examples)
