"""End-to-end tests driving the app through Textual's Pilot harness."""

from textual_annotator.annotations import load_annotations
from textual_annotator.app import TextualAnnotator
from textual_annotator.widgets.annotation_viewer import AnnotationViewer
from textual_annotator.widgets.annotators.freetext_annotator import FreeTextAnnotator
from textual_annotator.widgets.annotators.options_annotator import OptionsAnnotator
from textual_annotator.widgets.annotators.spans_annotator import (
    SpansAnnotator,
    SpanSelectableTextArea,
)
from textual_annotator.widgets.sidebar import ProgressCount

EXAMPLES = ["This is an example sentence", "This is another example sentence"]


# Button._on_click ignores clicks while the "-active" effect is up, so give it
# time to clear before clicking again.
ACTIVE_EFFECT = 0.4


async def click(pilot, selector):
    await pilot.click(selector)
    await pilot.pause(ACTIVE_EFFECT)


async def select_option(pilot, app):
    app.query_one(OptionsAnnotator).query_one("RadioSet").action_toggle_button()
    await pilot.pause()


def make_app(tmp_path, **kwargs):
    return TextualAnnotator(
        examples=EXAMPLES, output=tmp_path / "annotations.json", **kwargs
    )


async def test_first_example_is_shown(tmp_path):
    app = make_app(tmp_path, options=["Valid", "Invalid"])
    async with app.run_test():
        viewer = app.query_one(AnnotationViewer)
        assert EXAMPLES[0] in str(viewer.render())


async def test_option_annotation_advances_and_records(tmp_path):
    app = make_app(tmp_path, options=["Valid", "Invalid"])
    async with app.run_test() as pilot:
        await select_option(pilot, app)
        await click(pilot, "#accept")

        # One accept records exactly one annotation and advances exactly once.
        assert app.example_index == 1
        assert len(app.annotations) == 1
        assert app.annotations[0].meta.label == "Valid"
        assert str(app.query_one(ProgressCount).render()) == "1 of 2"
        assert EXAMPLES[1] in str(app.query_one(AnnotationViewer).render())


async def test_skip_advances_without_recording(tmp_path):
    app = make_app(tmp_path, options=["Valid", "Invalid"])
    async with app.run_test() as pilot:
        await click(pilot, "#skip")

        assert app.example_index == 1
        assert app.annotations == {}


async def test_free_text_is_recorded_and_reset(tmp_path):
    app = make_app(tmp_path, free_text=True)
    async with app.run_test() as pilot:
        await pilot.click("FreeTextAnnotator Input")
        await pilot.press(*"spam")
        await click(pilot, "#accept")

        assert app.annotations[0].meta.label == "spam"
        assert app.query_one(FreeTextAnnotator).free_text is None


async def test_span_offsets_are_character_offsets(tmp_path):
    app = make_app(tmp_path, span_labelling=True, options=["PERSON", "PLACE"])
    async with app.run_test() as pilot:
        text_area = app.query_one(SpanSelectableTextArea)
        text_area.focus()
        text_area.selection = ((0, 11), (0, 18))
        await pilot.pause()
        await pilot.press("enter")
        await pilot.pause()

        spans = app.query_one(SpansAnnotator).spans
        assert len(spans) == 1
        assert (spans[0].start, spans[0].end) == (11, 18)
        assert spans[0].label == "PERSON"
        assert EXAMPLES[0][spans[0].start : spans[0].end] == "example"


async def test_spans_reset_between_examples(tmp_path):
    app = make_app(tmp_path, span_labelling=True)
    async with app.run_test() as pilot:
        text_area = app.query_one(SpanSelectableTextArea)
        text_area.focus()
        text_area.selection = ((0, 0), (0, 4))
        await pilot.pause()
        await pilot.press("enter")
        await pilot.pause()
        await click(pilot, "#accept")

        assert app.annotations[0].meta.spans[0].end == 4
        assert app.query_one(SpansAnnotator).spans == []


async def test_text_area_is_read_only(tmp_path):
    app = make_app(tmp_path, span_labelling=True)
    async with app.run_test() as pilot:
        text_area = app.query_one(SpanSelectableTextArea)
        text_area.focus()
        await pilot.press("x", "backspace")
        await pilot.pause()

        assert text_area.text == EXAMPLES[0]


async def test_annotating_every_example_saves(tmp_path):
    output = tmp_path / "annotations.json"
    app = make_app(tmp_path, options=["Valid", "Invalid"])
    async with app.run_test() as pilot:
        for _ in EXAMPLES:
            await select_option(pilot, app)
            await click(pilot, "#accept")

        assert output.exists()
        annotations = load_annotations(output)
        assert [annotation.example for annotation in annotations] == EXAMPLES
