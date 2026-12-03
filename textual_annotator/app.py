"""The TextualAnnotator app."""

from __future__ import annotations

from pathlib import Path

from textual import on
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.reactive import reactive
from textual.widgets import Footer

from textual_annotator.annotations import (
    DEFAULT_OUTPUT,
    Annotation,
    AnnotationMeta,
    Span,
    save_annotations,
)
from textual_annotator.messages import LabelSkipped, LabelSubmitted
from textual_annotator.theme import ANNOTATOR_THEME
from textual_annotator.widgets.annotator import Annotator
from textual_annotator.widgets.sidebar import AnnotationProgress, Sidebar


class TextualAnnotator(App[None]):
    """A Textual app to annotate data."""

    CSS_PATH = "app.tcss"
    TITLE = "Textual Annotator"
    SUB_TITLE = "Annotate data in your terminal"

    BINDINGS = [
        Binding(
            "ctrl+s",
            "save",
            "Save",
            tooltip="Write the annotations collected so far to disk",
            priority=True,
        ),
    ]

    example_index: reactive[int] = reactive(0)

    def __init__(
        self,
        examples: list[str],
        options: list[str] | None = None,
        free_text: bool = False,
        span_labelling: bool = False,
        output: Path = DEFAULT_OUTPUT,
    ):
        super().__init__()
        self.examples = examples
        self.options = options or None
        self.free_text = free_text
        self.span_labelling = span_labelling
        self.output = Path(output)
        self.annotations: dict[int, Annotation] = {}

    def compose(self) -> ComposeResult:
        yield Sidebar(total_examples=len(self.examples))
        yield Annotator(
            options=self.options,
            free_text=self.free_text,
            span_labelling=self.span_labelling,
        )
        yield Footer()

    def on_mount(self) -> None:
        """Install the app theme and show the first example."""
        self.register_theme(ANNOTATOR_THEME)
        self.theme = ANNOTATOR_THEME.name
        self.show_example(self.example_index)

    @on(LabelSubmitted)
    def _record_annotation(self, event: LabelSubmitted) -> None:
        """Record the annotation for the current example and move on."""
        if event.label or event.spans:
            self.annotate_example(self.example_index, event.label, event.spans)
            self.update_progress()

        self.advance()

    @on(LabelSkipped)
    def _skip_annotation(self) -> None:
        """Leave the current example unannotated and move on."""
        self.annotations.pop(self.example_index, None)
        self.update_progress()
        self.advance()

    def advance(self) -> None:
        """Move to the next example, or save once the last one is done."""
        if self.example_index + 1 >= len(self.examples):
            self.action_save()
            return

        self.example_index += 1

    def update_progress(self) -> None:
        """Update the annotation progress."""
        self.query_one(AnnotationProgress).update(len(self.annotations))

    def annotate_example(
        self,
        example_index: int,
        label: str | None = None,
        spans: list[Span] | None = None,
    ) -> None:
        """Record a label and/or spans against a single example."""
        annotation = self.annotations.setdefault(
            example_index,
            Annotation(example=self.examples[example_index], meta=AnnotationMeta()),
        )

        if label:
            annotation.meta.label = label
        if spans:
            annotation.meta.spans = list(spans)

    def show_example(self, example_index: int) -> None:
        """Load an example into the annotator."""
        self.query_one(Annotator).update_viewer(self.examples[example_index])

    def watch_example_index(self, example_index: int) -> None:
        """Show the example whenever the index changes."""
        if self.is_mounted:
            self.show_example(example_index)

    def validate_example_index(self, example_index: int) -> int:
        """Clamp the example index to the available examples."""
        return max(0, min(example_index, len(self.examples) - 1))

    @on(AnnotationProgress.AnnotationComplete)
    def _save_when_complete(self) -> None:
        """Save as soon as every example has been annotated."""
        self.action_save()

    def action_save(self) -> None:
        """Save the annotations."""
        if not self.annotations:
            self.notify("No annotations to save", severity="warning")
            return

        ordered = [self.annotations[index] for index in sorted(self.annotations)]
        path = save_annotations(ordered, self.output)
        self.notify(f"Saved {len(ordered)} annotations to {path}")


if __name__ == "__main__":
    TextualAnnotator(
        examples=[
            "This is an example sentence",
            "This is another example sentence",
        ],
        options=["Valid", "Invalid"],
        span_labelling=True,
    ).run()
