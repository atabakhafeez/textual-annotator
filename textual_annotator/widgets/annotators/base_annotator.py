"""Base class for the annotator"""
from __future__ import annotations

from textual.containers import ScrollableContainer


class BaseAnnotator(ScrollableContainer):
    """A base class for the annotator"""

    BORDER_TITLE = "Annotator"
