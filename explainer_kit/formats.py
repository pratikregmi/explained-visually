"""One scene, two frames: 16:9 for the YouTube video, 9:16 for the Shorts.

The CLI sets EXPLAINER_FORMAT (``explainer render NN`` / ``explainer render NN --vertical``).
Scenes lay things out with ``pick``::

    from explainer_kit.formats import PORTRAIT, pick, resolution
    INPUT_CENTER = pick(landscape=(-2.4, 0, 0), portrait=(0, 0, 1.8))   # side by side vs stacked

Portrait safe area (Shorts UI): keep content out of the top ~12%, the bottom ~20% and the right ~12%.
"""

import os

FORMAT = os.environ.get("EXPLAINER_FORMAT", "landscape")
PORTRAIT = FORMAT == "portrait"


def pick(landscape, portrait):
    """The value for the current format."""
    return portrait if PORTRAIT else landscape


def resolution(video):
    """(width, height) from episode.toml [video], swapped to tall in portrait."""
    w, h = video.get("width", 1920), video.get("height", 1080)
    return (min(w, h), max(w, h)) if PORTRAIT else (max(w, h), min(w, h))
