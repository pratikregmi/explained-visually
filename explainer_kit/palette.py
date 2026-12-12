"""Channel look: colors and fonts shared by every episode.

Dark navy background, neon cyan and magenta emission, white text.
"""

import os

CYAN = (0.10, 0.75, 1.00, 1.0)          # #1ABFFF  primary accent
MAGENTA = (1.00, 0.25, 0.85, 1.0)       # #FF40D9  secondary accent / "action"
WHITE = (1.00, 1.00, 1.00, 1.0)
NAVY = (0.03, 0.05, 0.12, 1.0)          # dim panels, dark pixels
INK = (0.004, 0.008, 0.02, 1.0)         # text printed on bright cells
STEEL = (0.40, 0.50, 0.80, 1.0)         # frames, hardware outlines
SOFT_GREY = (0.65, 0.70, 0.80, 1.0)     # neutral values, small captions
STAR = (0.70, 0.85, 1.00, 1.0)
BACKGROUND = (0.004, 0.006, 0.015, 1.0)

# Arial Rounded Bold has a clear "1" (Blender's default font draws it like "I").
# Characters it lacks are drawn from the symbol font (see shapes.create_text).
MAIN_FONT_FILE = "Arial Rounded Bold.ttf"
SYMBOL_FONT_FILE = "Arial Bold.ttf"
SYMBOL_CHARS = "→←↑↓"

FONT_DIRS = (
    "/System/Library/Fonts/Supplemental",   # macOS
    "/Library/Fonts",
    "C:/Windows/Fonts",
    "/usr/share/fonts/truetype/msttcorefonts",
)


def find_font(filename):
    """Absolute path of a font file, or None (Blender's built-in font is used)."""
    for folder in FONT_DIRS:
        path = os.path.join(folder, filename)
        if os.path.exists(path):
            return path
    return None
