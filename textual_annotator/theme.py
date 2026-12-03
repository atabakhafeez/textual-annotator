"""The app's own colour theme.

Textual 0.86 replaced the old ``App.dark`` flag with named themes, so the
project's purple palette now lives here instead of being hard-coded at the top
of ``app.tcss``. Registering it as a theme means the design tokens
(``$primary``, ``$panel``, ``$text-muted`` ...) are derived from the palette,
and the user can switch themes from the command palette.
"""

from textual.theme import Theme

ANNOTATOR_THEME = Theme(
    name="annotator",
    primary="#6C2BD9",
    secondary="#7E3AF2",
    accent="#9061F9",
    warning="#FF9F1C",
    error="#E02424",
    success="#0E9F6E",
    background="#16131F",
    surface="#1E1A2B",
    panel="#262036",
    dark=True,
    variables={
        "border": "#9061F9 60%",
        "block-cursor-background": "#6C2BD9",
        "input-selection-background": "#9061F9 40%",
    },
)
