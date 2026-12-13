# Explained Visually (YouTube animation project)

Repo for the **AI/ML Explainer** channel (tagline "AI, explained visually"). Portfolio repo name:
`explained-visually`. The user makes git commits themselves: don't commit.

- Style: dark navy background, neon cyan (#1ABFFF) and magenta (#FF40D9) emission, glow, smooth easing.
  See docs/style-guide.md.
- Direction: cinematic and descriptive. Show the **real system** (device → part inside → mechanism →
  back to the device). Visuals should explain more than the voice-over does, in simple language.
- Narration: conversational and punchy, like talking to a friend. Voice: Kokoro `af_heart` (local neural TTS).
- Use the Blender MCP tools to build and preview scenes live in the open Blender when that server is connected.
- 1920x1080, 30 fps, Eevee, H.264 + AAC MP4. Keep scripts compatible with Blender 4.2+ and 5.x.
- Every video: strong ending or seamless loop, one hidden easter egg (3-5 frames), timeline markers on beats.

## Layout and commands
- `explainer_kit/` Blender-side toolkit (bpy), `explainer_pipeline/` CLI, `episodes/NN-slug/`
  (episode.toml, script.md, scene.py, voiceover/timings.json), `templates/episode/`, `docs/`.
- Python env: `.venv` (uv, Python 3.12, `uv pip install -e ".[voice]"`). Run `.venv/bin/explainer ...`:
  `list | new | voice | stills | render | shorts | thumbnail | verify | captions | youtube | publish`
  (`stills`, `render`, `verify` take `--vertical` for the 9:16 version).
- Blender 5.3.1 at /Applications/Blender.app/Contents/MacOS/Blender (not on PATH; the CLI finds it, or use $BLENDER).
- Renders go to `renders/<slug>/` (git-ignored): `<slug>_0001-1800.mp4`, `.srt`, `youtube.md`, `stills/`.

## Project notes (learned so far)
- Episodes: 00-channel-intro (60 s looping intro, standalone legacy script), 01-cnn-edge-detection,
  02-cnn-edges-to-faces (Part 2: filters, ReLU, max pooling, layers → face; reuses 01's phone, face and end card).
- Workflow: script → `explainer voice` → scene timed from timings.json (`tl.word(n, "phrase")`) →
  `explainer stills` (look at them!) → `explainer render` in the background → `explainer publish`.
- Kokoro: speed 0.95 ≈ 174 wpm once silence is trimmed (1.15 gave 191 wpm, too fast). Ep 01 uses ~146 simple
  words, target_total 58 (≈1 s pauses between beats) so the narration ends at 57.5 s and the end card breathes.
  It says "AI/ML" as "A-I, M-L"; pronunciation overrides go in episode.toml `[voice.pronunciations]`.
- macOS `say` voices sound robotic (no Premium voices installed); kept only as a fallback engine.
- Keyframe interpolation: the preference `keyframe_new_interpolation_type` is IGNORED in background
  renders. `explainer_kit.animation.keyframe` sets it per key (Blender 5 slotted-action fcurves via
  `bpy_extras.anim_utils.action_get_channelbag_for_slot`). Use `with interpolation("CONSTANT")`.
- `shapes.measure()` (depsgraph update) resets animated props to the current frame's values: don't
  read `obj.scale`/`obj.location` back for later keys after calling it. Pass explicit values.
- Blender's default font draws "1" like "I". Use Arial Rounded Bold (palette.MAIN_FONT_FILE); it has
  no "→", which comes from Arial Bold via per-character `use_bold` (shapes.create_text).
- Title text is one object per letter, align_y="BOTTOM_BASELINE" for a shared baseline.
- Run Blender with `--python-exit-code 1` so a script error fails the run (the CLI does).
- In zsh an unquoted `$VAR` holding "-f 1 -f 2" is NOT split into arguments: list the frames explicitly.
- Clean look (user feedback: the first render was too bright and hazy): Standard view transform, bloom
  threshold 1.0, emission <= 1 for panels/text, 1.5-2.5 for lines. 64 samples, filter_size 1.15, CRF
  PERC_LOSSLESS. See docs/style-guide.md.
- Eevee with motion blur (shutter 0.25) renders about 0.3 s/frame: 60 s takes about 9 min. Run in the background.
- Blender 5.x prints DeprecationWarnings for use_nodes / compositing_node_group; these are harmless.
- Camera labels sit at about 83% of frame height, well above what LABEL_SPACE reserves: keep content
  top below look_at + ~1.6 units at distance 14, or end the label before something tall appears.
- Shorts: own folder `NNs-short-<slug>` (e.g. 02s-short-edges-to-faces), episode.toml with 1080x1920 / 15 s,
  ~37 words at Kokoro speed 0.88. Loop: last frame == frame 1. Keep content out of the top ~12%, bottom
  ~20% and right ~12% (Shorts UI). CameraRig.label / visible_height assume landscape: don't use them in
  portrait (sensor fit AUTO puts the 36 mm sensor on the height: visible height = 0.72 × distance).
  `[youtube] related_video` adds the Shorts checklist in youtube.md.
- Thumbnails: `explainer thumbnail NN` renders the episode's own scene at `[thumbnail]` (episode.toml:
  beat/fraction, look_at, distance, orbit, hide, badge, lines, highlight) → renders/<slug>/thumbnail.jpg,
  1280x720. Text left, visual right, 2 lines of 1-2 words, PART N badge in magenta.
- FORMAT FROM EPISODE 03 ON (user decision 2026-12-13): one 70 s video = 4 segments × 15 s + a 10 s
  outro (subscribe / next part). Each segment works alone as a Short (own hook in second 1, own payoff).
  Same scene + same voice, rendered twice: 16:9 (YouTube) and 9:16 (vertical camera + layout); code cuts
  the 9:16 render into 4 Shorts and adds a 2 s end card ("Part N of 4 · follow for part N+1"). No
  re-generation for Shorts. Episodes 01-02 stay in the old 60 s format.
- 70 s format in code: `[voice] slots` (voice.py places beat i at slot start + lead_in and refuses lines
  that overflow), `explainer_kit.formats` (EXPLAINER_FORMAT env, `pick(landscape, portrait)`,
  `resolution`), CameraRig is portrait-aware (labels lower + fit width; use label_space=False in portrait),
  `explainer shorts` (pipeline/shorts.py: ffmpeg cut at slot_start..slot_end + Blender end card PNG, 2 s).
  Each segment: first camera shot exactly at the boundary (15.0) and the last at boundary - 0.04, objects
  cleared from boundary - 0.3 (clear_at), the hook on screen within the first frames.
- Ep 03 render times: ~15 min per version (2100 frames).
- Next up: episode 04 "how ChatGPT reads your words" (promised in ep 03's outro) ("how a GPU runs a neural
  network" or another real-device explainer).
