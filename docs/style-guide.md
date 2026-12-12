# Style guide

## Look
- Background: deep navy `#010204` → `palette.BACKGROUND`, with faint stars that loop.
- Accents: neon cyan `#1ABFFF` (primary, data) and magenta `#FF40D9` (actions, highlights,
  the filter). White for text, steel blue for hardware outlines.
- Clean look: Standard view transform (exact palette colours), bloom threshold 1.0 (strength 0.3, size 0.35).
  Panels, cells and text use emission strength <= 1 so they stay sharp and don't glow; lines and accents
  use 1.5-2.5 for a soft halo. Don't go back to strengths of 3-10: the frame washes out and looks hazy.
- Use dark "ink" text on bright cyan cells.
- Font: Arial Rounded Bold (clear "1"). Arrows come from Arial Bold via the per-character fallback in
  `shapes.create_text`.

## Readability (phone first)
- Digits at least 0.3 units at a camera distance of about 12 (around 60 px tall at 1080p).
- One label at a time, at the top: 2-4 words, size 0.11 at camera depth 3. Shots with a label
  use `label_space=True` so the content sits lower.
- Leave at least 5% margin at the frame edges, and check this with `explainer stills`.

## Motion
- Default easing is Bezier. Use `pop_in` (with overshoot) for arrivals, `pulse` to point at things, and
  `trace_stroke` for lines drawing themselves.
- The camera always moves with a purpose: push in to explain, pull back to connect. A small `orbit`
  gives a 3D angle and parallax.
- Motion blur shutter is 0.3: it streaks fast moves without smearing text.

## Story
- Real system first (the device, then the part inside it), then the mechanism, then why it matters, then back
  to the device for a full-circle ending.
- Each video has a strong ending or seamless loop, one 3-5 frame easter egg, and beat markers.
