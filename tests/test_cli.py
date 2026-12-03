"""Tests for reading examples from CSV."""

import pytest
import typer

from textual_annotator.cli import read_examples


def write_csv(tmp_path, content):
    path = tmp_path / "data.csv"
    path.write_text(content, encoding="utf-8")
    return path


def test_reads_text_column(tmp_path):
    path = write_csv(tmp_path, "Text\nfirst\nsecond\n")

    assert read_examples(path, "Text") == ["first", "second"]


def test_skips_blank_rows(tmp_path):
    path = write_csv(tmp_path, "Text\nfirst\n\n   \nsecond\n")

    assert read_examples(path, "Text") == ["first", "second"]


def test_missing_column_is_a_usage_error(tmp_path):
    path = write_csv(tmp_path, "Sentence\nfirst\n")

    with pytest.raises(typer.BadParameter, match="No 'Text' column"):
        read_examples(path, "Text")
