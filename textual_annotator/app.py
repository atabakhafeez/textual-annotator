"""
Module to define the TextualAnnotator app.
"""

from __future__ import annotations

from typing import Optional

from textual import on
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.reactive import reactive
from textual.widgets import Footer

from textual_annotator.annotations import (
    AnnotationMeta,
    Annotation,
    Span,
    save_annotations,
)
from textual_annotator.messages import LabelSubmitted
from textual_annotator.widgets.annotator import Annotator
from textual_annotator.widgets.sidebar import AnnotationProgress, Sidebar


class TextualAnnotator(App):
    """A Textual app to annotate data."""

    CSS_PATH = "app.tcss"
    TITLE = "Textual Annotator"
    SUB_TITLE = "Annotate data"

    BINDINGS = [
        # Save the annotations
        Binding("ctrl+s", "save", "Save the annotations", priority=True),
    ]

    example_index = reactive(0)

    def __init__(
        self,
        examples: list[str],
        options: Optional[list[str]] = None,
        free_text: bool = False,
        span_labelling: bool = False,
    ):
        super().__init__()
        self.examples = examples
        self.options = options
        self.free_text = free_text
        self.span_labelling = span_labelling
        self.annotations: dict[int, Annotation] = {}

    def compose(self) -> ComposeResult:
        yield Sidebar(total_examples=len(self.examples))
        yield Annotator(
            options=self.options,
            free_text=self.free_text,
            span_labelling=self.span_labelling,
        )
        yield Footer()

    @on(LabelSubmitted)
    def on_option_selected(self, event: LabelSubmitted):
        """Handle the event when a label is submitted"""
        label = event.label
        if label:
            self.mark_example_label(self.example_index, label)

        spans = event.spans
        if spans:
            self.mark_example_span(self.example_index, event.spans)

        self.update_progress()
        self.example_index += 1

    def update_progress(self):
        """Update the annotation progress"""
        progress = self.query_one(AnnotationProgress)
        progress.update(len(self.annotations))

    def mark_example_label(self, example_index: int, label: str) -> None:
        """Mark an example with a label"""
        self.annotations[example_index] = Annotation(
            example=self.examples[example_index],
            meta=AnnotationMeta(label=label),
        )

    def mark_example_span(self, example_index: int, spans: list[Span]) -> None:
        """Mark an example with a label"""
        self.annotations[example_index] = Annotation(
            example=self.examples[example_index],
            meta=AnnotationMeta(spans=spans),
        )

    def watch_example_index(self, example_index: int):
        """Watch the example index and update the annotation text"""
        self.query_one(Annotator).update_viewer(self.examples[example_index])

    def validate_example_index(self, example_index: int) -> int:
        """Validate the example index"""
        if example_index < 0:
            example_index = 0
        elif example_index >= len(self.examples):
            example_index = len(self.examples) - 1

        return example_index

    @on(AnnotationProgress.AnnotationComplete)
    def on_annotation_complete(self):
        """Handle the event when the annotation is complete"""
        self.action_save()

    def action_save(self):
        """Save the annotations"""
        if not self.annotations:
            self.notify("No annotations to save")
            return

        save_annotations(self.annotations.values())
        self.notify("Annotations saved")


SOME_LONG_TEXT = (
    "Lorem ipsum dolor sit amet, consectetur adipiscing elit. "
    "Sed non risus. Suspendisse lectus tortor, dignissim sit amet, "
    "adipiscing nec, ultricies sed, dolor. Cras elementum ultrices diam. "
    "Maecenas ligula massa, varius a, semper congue, euismod non, mi. "
)

EXAMPLES = [
    # SOME_LONG_TEXT,
    "This is an example sentence",
    "This is another example sentence",
]
OPTIONS = ["Valid", "Invalid"]

if __name__ == "__main__":
    app = TextualAnnotator(
        examples=EXAMPLES,
        # options=OPTIONS,
        # free_text=True,
        span_labelling=True,
    )
    app.run()
