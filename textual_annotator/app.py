"""
Module to define the TextualAnnotator app.
"""

from __future__ import annotations

from textual import on
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.reactive import reactive
from textual.widgets import Footer

from textual_annotator.annotations import (
    AnnotationMeta,
    Annotation,
    save_annotations,
    Span,
)
from textual_annotator.widgets.annotation_viewer import AnnotationViewer
from textual_annotator.widgets.annotator import (
    Annotator,
)
from textual_annotator.widgets.messages import LabelSelected
from textual_annotator.widgets.sidebar import AnnotationProgress, Sidebar
from textual_annotator.widgets.static_text_area import SpanLabelled


class TextualAnnotator(App):
    """A Textual app to annotate data."""

    CSS_PATH = "app.tcss"
    TITLE = "Textual Annotator"
    SUB_TITLE = "Annotate data"

    BINDINGS = [
        # Save the annotations
        Binding("ctrl+s", "save", "Save the annotations"),
    ]

    example_index = reactive(0)

    def __init__(
        self,
        examples: list[str],
        options: list[str],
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

    @on(LabelSelected)
    def on_option_selected(self, event: LabelSelected):
        """Handle the event when an option is selected"""
        new_label = self.mark_example_label(self.example_index, event.label)
        if new_label:
            self.update_progress()

        self.example_index += 1

    def update_progress(self):
        """Update the annotation progress"""
        progress = self.query_one(AnnotationProgress)
        progress.update(len(self.annotations))

    def mark_example_label(self, example_index: int, label: str) -> str | None:
        """Mark an example with a label"""
        if annotation := self.annotations.get(example_index):
            if annotation.meta.label == label:
                return None

        self.annotations[example_index] = Annotation(
            example=self.examples[example_index],
            meta=AnnotationMeta(label=label),
        )
        return label

    @on(SpanLabelled)
    def on_span_labelled(self, event: SpanLabelled):
        """Handle the event when a span is labelled"""
        new_span = self.mark_example_span(
            self.example_index, Span(event.start, event.end, event.label)
        )
        if new_span:
            self.update_progress()

    def mark_example_span(self, example_index: int, span: Span) -> Span | None:
        """Mark an example with a label"""
        if annotation := self.annotations.get(example_index):
            if span in annotation.meta.spans:
                return None

        return Span(span.start, span.end, span.label)

    def watch_example_index(self, example_index: int):
        """Watch the example index and update the annotation text"""
        annotation_viewer = self.query_one(AnnotationViewer)
        annotation_viewer.update_text(self.examples[example_index])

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
        print("Saving annotations...")
        print(self.annotations)
        save_annotations(self.annotations.values())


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
        options=OPTIONS,
        # free_text=True,
        span_labelling=True,
    )
    app.run()
