"""Dataclasses and (de)serialisation for annotations."""

from __future__ import annotations

import json
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

DEFAULT_OUTPUT = Path("annotations.json")


@dataclass
class Span:
    """A labelled character range within an example."""

    start: int
    end: int
    label: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Span:
        """Build a span from its serialised form."""
        return cls(start=data["start"], end=data["end"], label=data["label"])


@dataclass
class AnnotationMeta:
    """Everything the annotator recorded about a single example."""

    label: str | None = None
    spans: list[Span] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AnnotationMeta:
        """Build annotation meta from its serialised form."""
        return cls(
            label=data.get("label"),
            spans=[Span.from_dict(span) for span in data.get("spans") or []],
        )


@dataclass
class Annotation:
    """An example paired with its annotation meta."""

    example: str
    meta: AnnotationMeta

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Annotation:
        """Build an annotation from its serialised form."""
        return cls(example=data["example"], meta=AnnotationMeta.from_dict(data["meta"]))


def export_annotations(annotations: Iterable[Annotation]) -> str:
    """Serialise annotations to a JSON document."""
    return json.dumps([asdict(annotation) for annotation in annotations], indent=2)


def import_annotations(data: str) -> list[Annotation]:
    """Deserialise annotations from a JSON document."""
    return [Annotation.from_dict(item) for item in json.loads(data)]


def save_annotations(
    annotations: Iterable[Annotation], path: Path = DEFAULT_OUTPUT
) -> Path:
    """Write annotations to ``path``, returning where they landed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(export_annotations(annotations), encoding="utf-8")
    return path


def load_annotations(path: Path = DEFAULT_OUTPUT) -> list[Annotation]:
    """Read annotations previously written by :func:`save_annotations`."""
    return import_annotations(Path(path).read_text(encoding="utf-8"))
