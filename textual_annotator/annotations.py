"""
This module contains the dataclasses to represent the annotations.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AnnotationMeta:
    """A dataclass to represent the annotation meta"""

    label: str | None = None


@dataclass
class Annotation:
    """A dataclass to represent an annotation"""

    example: str
    meta: AnnotationMeta
