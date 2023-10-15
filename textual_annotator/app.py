"""
Module to define the TextualAnnotator app.
"""

from __future__ import annotations

from typing import Union

from rich.text import Text
from textual import on
from textual.app import App, ComposeResult
from textual.containers import Vertical
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Label, Static, ProgressBar, Footer, OptionList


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


class AnnotationData(Static):
    """A widget to show the current annotation data"""

    BORDER_TITLE = "Annotation Data"

    def compose(self) -> ComposeResult:
        yield Static("", id="annotation")


class Annotator(Widget):
    """The main widget to show the current annotation"""

    def __init__(self, options: list[str] = None):
        super().__init__()
        self._options = options

    def compose(self) -> ComposeResult:
        yield AnnotationData()
        yield OptionList(*self._options, id="annotator-option-list")


class TextualAnnotator(App):
    """A Textual app to annotate data."""

    CSS_PATH = "app.tcss"
    TITLE = "Textual Annotator"
    SUB_TITLE = "Annotate data"

    example_index = reactive(0)

    def __init__(self, examples: list[str] = None, options: list[str] = None):
        super().__init__()
        self.examples = examples
        self.options = options
        self.labels = {}

    def compose(self) -> ComposeResult:
        yield Sidebar(total_examples=len(self.examples))
        yield Annotator(options=self.options)
        yield Footer()

    @on(OptionList.OptionSelected)
    async def on_option_selected(self, option: OptionList.OptionSelected):
        """Handle the event when an option is selected"""
        new_label = self.mark_example(self.example_index, option.option)
        if new_label:
            progress = self.query_one(AnnotationProgress)
            progress.update(len(self.labels))

        self.example_index += 1

    def mark_example(self, example_index: int, label: str) -> Union[None, str]:
        """Mark an example with a label"""
        if new_label := self.labels.get(example_index):
            if new_label == label:
                return None

        self.labels[example_index] = label
        return label

    def watch_example_index(self, example_index: int):
        """Watch the example index and update the annotation text"""
        annotation = self.query_one(AnnotationData)
        annotation.update(self.examples[example_index])

    def validate_example_index(self, example_index: int) -> int:
        """Validate the example index"""
        if example_index < 0:
            example_index = 0
        elif example_index >= len(self.examples):
            example_index = len(self.examples) - 1

        return example_index


EXAMPLES = [
    "This is an example sentence",
    "This is another example sentence",
]
OPTIONS = ["Valid", "Invalid"]

if __name__ == "__main__":
    app = TextualAnnotator(
        examples=EXAMPLES,
        options=OPTIONS,
    )
    app.run()
