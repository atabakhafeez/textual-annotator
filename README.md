# textual-annotator

Interactive text annotation within the terminal, built with
[Textual](https://textual.textualize.io/).

Point it at a CSV, annotate each row without leaving your terminal, and get a
JSON file of annotations back.

## Install

The project is managed with [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

## Usage

Pick at least one annotation mode:

```bash
# Choose one of a fixed set of labels
uv run textual-annotator run data/data.csv --option Valid --option Invalid

# Type a label yourself
uv run textual-annotator run data/data.csv --free-text

# Label spans within the text; the options become the span labels
uv run textual-annotator run data/data.csv \
    --span-labelling --option PERSON --option PLACE --option DATE
```

| Option | Description |
| --- | --- |
| `--option`, `-o` | A label to choose from. Repeat for each label. Doubles as the span labels under `--span-labelling`. |
| `--free-text` | Annotate with a free text label. |
| `--span-labelling` | Label character spans within the example text. |
| `--text-column` | CSV column holding the text (default: `Text`). |
| `--output` | Where to write the annotations (default: `annotations.json`). |

### Keys

| Key | Action |
| --- | --- |
| `enter` | In span mode, label the selected text. |
| `ctrl+s` | Save the annotations collected so far. |
| `ctrl+p` | Command palette (includes theme switching). |

Annotations are saved automatically once every example has been annotated.

In span mode, select text with the mouse, or with `shift`+arrows and
`ctrl`+`shift`+left/right to extend by word, then press `enter` to label the
selection with whichever label is highlighted.

## Output

```json
[
  {
    "example": "This is an example sentence",
    "meta": {
      "label": null,
      "spans": [{ "start": 11, "end": 18, "label": "PERSON" }]
    }
  }
]
```

`start` and `end` are character offsets into `example`.

## Development

```bash
uv sync                  # install, including dev dependencies
uv run pytest            # run the tests
uv run ruff check .      # lint
uv run ruff format .     # format
uv run pre-commit install

# Run the app with the Textual devtools console attached
uv run textual console
uv run textual run --dev textual_annotator.app:TextualAnnotator
```
