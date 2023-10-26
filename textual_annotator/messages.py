"""This module contains the messages used by the widgets."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from textual.message import Message

from textual_annotator.annotations import Span


@dataclass
class OptionLabelled(Message):
    """A message to indicate the selected label"""

    label: str


@dataclass
class SpansLabelled(Message):
    """A message to indicate the labelled spans"""

    spans: List[Span]


@dataclass
class LabelSubmitted(Message):
    """A message to indicate the submitted label"""

    label: Optional[OptionLabelled] = None
    spans: Optional[SpansLabelled] = None


@dataclass
class LabelSkipped(Message):
    """A message to indicate the skipped label"""
