"""
Module to define the TextualAnnotator app.
"""

from __future__ import annotations

from textual import on
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.reactive import reactive
from textual.widgets import Footer

from textual_annotator.annotations import AnnotationMeta, Annotation, save_annotations
from textual_annotator.widgets.annotator import AnnotationViewer, Annotator
from textual_annotator.widgets.sidebar import AnnotationProgress, Sidebar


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

    def __init__(self, examples: list[str] = None, options: list[str] = None):
        super().__init__()
        self.examples = examples
        self.options = options
        self.annotations: dict[int, Annotation] = {}

    def compose(self) -> ComposeResult:
        yield Sidebar(total_examples=len(self.examples))
        yield Annotator(options=self.options)
        yield Footer()

    @on(Annotator.LabelSelection)
    async def on_option_selected(self, event: Annotator.LabelSelection):
        """Handle the event when an option is selected"""
        new_label = self.mark_example(self.example_index, event.label)
        if new_label:
            progress = self.query_one(AnnotationProgress)
            progress.update(len(self.annotations))

        self.example_index += 1

    def get_highlighted_label(self) -> str:
        """Get the highlighted label"""
        annotator = self.query_one(Annotator)
        return annotator.get_highlighted_label()

    def mark_example(self, example_index: int, label: str) -> str | None:
        """Mark an example with a label"""
        if annotation := self.annotations.get(example_index):
            if annotation.meta.label == label:
                return None

        self.annotations[example_index] = Annotation(
            example=self.examples[example_index],
            meta=AnnotationMeta(label=label),
        )
        return label

    def watch_example_index(self, example_index: int):
        """Watch the example index and update the annotation text"""
        annotation_viewer = self.query_one(AnnotationViewer)
        annotation_viewer.update(self.examples[example_index])

    def validate_example_index(self, example_index: int) -> int:
        """Validate the example index"""
        if example_index < 0:
            example_index = 0
        elif example_index >= len(self.examples):
            example_index = len(self.examples) - 1

        return example_index

    @on(AnnotationProgress.AnnotationComplete)
    async def on_annotation_complete(self):
        """Handle the event when the annotation is complete"""
        await self.action_save()

    async def action_save(self):
        """Save the annotations"""
        print("Saving annotations...")
        print(self.annotations)
        save_annotations(self.annotations.values())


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
