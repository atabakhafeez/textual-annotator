"""Tests for annotation (de)serialisation."""

import json

from textual_annotator.annotations import (
    Annotation,
    AnnotationMeta,
    Span,
    export_annotations,
    import_annotations,
    load_annotations,
    save_annotations,
)


def test_round_trip():
    annotations = [
        Annotation("hello world", AnnotationMeta(label="Valid")),
        Annotation("goodbye world", AnnotationMeta(spans=[Span(0, 7, "SPAN")])),
    ]

    assert import_annotations(export_annotations(annotations)) == annotations


def test_export_matches_documented_shape():
    annotation = Annotation("hello world", AnnotationMeta(spans=[Span(0, 5, "GREET")]))

    assert json.loads(export_annotations([annotation])) == [
        {
            "example": "hello world",
            "meta": {
                "label": None,
                "spans": [{"start": 0, "end": 5, "label": "GREET"}],
            },
        }
    ]


def test_save_and_load(tmp_path):
    annotations = [Annotation("hello", AnnotationMeta(label="Valid"))]
    path = save_annotations(annotations, tmp_path / "nested" / "annotations.json")

    assert path.exists()
    assert load_annotations(path) == annotations
