"""
This module contains the dataclasses to represent the annotations.
"""

import json
from dataclasses import dataclass
from typing import Union

from dataclasses_json import dataclass_json

from textual_annotator import DATA_FOLDER


@dataclass_json
@dataclass
class Span:
    """A dataclass to represent a span"""

    start: int
    end: int
    label: str


@dataclass_json
@dataclass
class AnnotationMeta:
    """A dataclass to represent the annotation meta"""

    label: Union[str, None] = None
    spans: list[Span] = None


@dataclass_json
@dataclass
class Annotation:
    """A dataclass to represent an annotation"""

    example: str
    meta: AnnotationMeta


def export_annotations(annotations: list[Annotation]) -> str:
    """Export the annotations"""
    annotations_list = [x.to_dict() for x in annotations]
    return json.dumps(annotations_list, indent=2)


def import_annotations(data: str) -> list[Annotation]:
    """Import the annotations"""
    annotations_dict = json.loads(data)
    # pylint: disable=no-member
    return [Annotation.from_dict(x) for x in annotations_dict]


def save_annotations(annotations: list[Annotation]):
    """Save the annotations"""
    with open(DATA_FOLDER / "annotations.json", "w", encoding="utf-8") as f:
        f.write(export_annotations(annotations))


def load_annotations() -> dict[int, Annotation]:
    """Load the annotations"""
    with open(DATA_FOLDER / "annotations.json", "r", encoding="utf-8") as f:
        return import_annotations(f.read())
