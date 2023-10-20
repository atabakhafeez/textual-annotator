"""This module contains the messages used by the widgets."""
from __future__ import annotations

from dataclasses import dataclass

from textual.message import Message


@dataclass
class LabelSelected(Message):
    """A message to indicate the selected label"""

    label: str
