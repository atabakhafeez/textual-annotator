"""Messages exchanged between the annotator widgets and the app."""

from __future__ import annotations

from dataclasses import dataclass, field

from textual.message import Message

from textual_annotator.annotations import Span


@dataclass
class OptionLabelled(Message):
    """Posted when an option is selected."""

    label: str


@dataclass
class LabelSubmitted(Message):
    """Posted when the annotation for the current example is accepted."""

    label: str | None = None
    spans: list[Span] = field(default_factory=list)


@dataclass
class LabelSkipped(Message):
    """Posted when the current example is skipped without annotating it."""
