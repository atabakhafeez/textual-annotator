"""Base class for the annotators."""

from __future__ import annotations

from textual.containers import VerticalGroup


class BaseAnnotator(VerticalGroup):
    """A base class for the annotators.

    A non-scrolling container: :class:`~textual_annotator.widgets.annotator.Annotator`
    owns the single scrollbar so nested annotators don't compete for scroll offset.
    """

    BORDER_TITLE = "Annotator"
