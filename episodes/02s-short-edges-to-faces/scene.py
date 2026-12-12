"""
Short 02s: How your phone knows it's you (15 s, 1080x1920, cut from episode 02)
=============================================================================
A vertical, looping teaser for Part 2. Every cue is timed from voiceover/timings.json.

    explainer stills 02s-short-edges-to-faces
    explainer render 02s-short-edges-to-faces

STORY
  1  Hook: the phone with a face at the bottom, the question on top (readable on mute).
  2  Three layer rows build down the screen: edges -> shapes -> face parts.
  3  The parts fly into the phone's face, the box locks on (FACE 98%), "98% = you",
     "Full video: Part 2"; everything clears back to frame 1 for a seamless loop.

SAFE AREA: content stays between ~15% from the top and ~20% from the bottom, and left of the
right-hand buttons (x < 2.0 at the camera distance used here).
EASTER EGG: Part 1's pixel cat sits in the edges row for 4 frames.
"""

import sys
from pathlib import Path

import bpy
from mathutils import Vector


def _episode_dir():
    try:
        here = Path(__file__).resolve().parent
        if (here / "episode.toml").exists():
            return here
    except NameError:
        pass
    return Path(bpy.path.abspath("//"))


EPISODE_DIR = _episode_dir()
REPO_ROOT = EPISODE_DIR.parents[1]
sys.path.insert(0, str(REPO_ROOT))
for _name in [m for m in sys.modules if m.startswith("explainer_kit")]:
    del sys.modules[_name]

from explainer_kit import palette                                     # noqa: E402
from explainer_kit.animation import (interpolation, keyframe, move_to,  # noqa: E402
                                     pop_in, pop_out, pulse, trace_stroke, visible_between)
from explainer_kit.camera import CameraRig                            # noqa: E402
from explainer_kit.materials import emission_material                 # noqa: E402
from explainer_kit.scene import (add_beat_markers, add_glow, add_starfield,  # noqa: E402
                                 add_voiceover, configure_render, configure_video_output,
                                 reset_scene)
from explainer_kit.shapes import (arc_points, corner_brackets, create_empty,  # noqa: E402
                                  create_pixel_grid, create_polyline, create_rect,
                                  create_sphere, create_text, ellipse_points, rounded_rect_points)
from explainer_kit.timeline import Timeline                           # noqa: E402

# =============================================================================
# Setup
# =============================================================================
tl = Timeline.from_episode(str(EPISODE_DIR))
F = tl.frame
END = tl.end_frame
video = tl.config.get("video", {})

scene = reset_scene()
configure_render(scene, tl.fps, END, (video.get("width", 1080), video.get("height", 1920)))
configure_video_output(scene, str(REPO_ROOT / "renders" / EPISODE_DIR.name / f"{EPISODE_DIR.name}_"))
add_glow(scene, strength=0.3, size=0.35, threshold=1.0)
add_voiceover(scene, tl.audio_path)


class M:
    line = emission_material("Line", palette.CYAN, 1.8)
    line_dim = emission_material("LineDim", palette.CYAN, 0.75)
    screen = emission_material("Screen", (0.01, 0.02, 0.05, 1), 1.0)
    text_white = emission_material("TextWhite", palette.WHITE, 0.95)
    accent = emission_material("Accent", palette.MAGENTA, 1.6)
    accent_text = emission_material("AccentText", palette.MAGENTA, 1.0)
    caption = emission_material("Caption", palette.SOFT_GREY, 0.9)
    tagline = emission_material("Tagline", palette.CYAN, 1.0)
    pulse_dot = emission_material("PulseDot", palette.MAGENTA, 6)
    star = emission_material("Star", palette.STAR, 0.45)
    egg = emission_material("Egg", palette.MAGENTA, 1.0)


# =============================================================================
# Layout
# =============================================================================
PHONE_C, PHONE_S = Vector((0, 0, -1.35)), 0.75          # the phone sits low, under the rows
HEAD = ellipse_points(0, 0, 1.15, 1.45)
EYE = [ellipse_points(0, 0, 0.22, 0.13, 24), ellipse_points(0, 0, 0.06, 0.06, 12)]
FACE_PARTS = {  # name: (strokes around the part's centre, centre offset in the face)
    "EyeL": (EYE, (-0.45, 0.35)),
    "EyeR": (EYE, (0.45, 0.35)),
    "Nose": ([[(0.0, 0.2), (-0.14, -0.28), (0.1, -0.32)]], (0.0, 0.0)),
    "Mouth": ([arc_points(0, 0, 0.55, 200, 340)], (0.0, -0.35)),
}
ROW_Z = {"edges": 3.0, "shapes": 1.7, "parts": 0.45}
ROW_TITLE = {"edges": "1  edges", "shapes": "2  shapes", "parts": "3  face parts"}

# =============================================================================
# The phone (present in frame 1 and the last frame: the loop)
# =============================================================================
phone = create_empty("Phone", tuple(PHONE_C))
phone.scale = (PHONE_S,) * 3
create_polyline("Phone_Body", [rounded_rect_points(1.8, 3.5, 0.25)], M.line_dim, 0.03, parent=phone)
create_rect("Phone_Screen", 1.6, 3.1, M.screen, (0, 0.04, 0), phone)
create_polyline("Phone_Lens", [ellipse_points(0, 1.64, 0.05, 0.05, 16)], M.line_dim, 0.015, parent=phone)
create_rect("Phone_Button", 0.04, 0.5, M.line_dim, (0.93, 0, 0.6), phone)
create_polyline("Face_Head", [HEAD], M.line, 0.035, parent=phone)
face_parts = {}
for name, (strokes, (ox, oz)) in FACE_PARTS.items():
    face_parts[name] = create_polyline(f"Face_{name}", strokes, M.line, 0.035, (ox, -0.005, oz), phone)
box = create_polyline("Phone_FaceBox", corner_brackets(1.45, 1.8, 0.28), M.accent, 0.025, parent=phone)
tag = create_text("Phone_FaceTag", "FACE 98%", (0, -0.02, 1.12), 0.2, M.accent_text, phone)
keyframe(box.data, "bevel_factor_end", 1, 0.0)
keyframe(tag, "scale", 1, (0, 0, 0))

# =============================================================================
# Beat 1: the hook question
# =============================================================================
hook = create_text("Hook", "How does your phone\nknow it's you?", (0, -0.02, 3.0), 0.46, M.text_white)
pop_in(hook, 4, 1.0, duration=8)
pulse(face_parts["EyeL"], F(tl.word(1, "you?")), 1.25, 10)
pulse(face_parts["EyeR"], F(tl.word(1, "you?")), 1.25, 10)
pop_out(hook, F(tl.start(2)) - 4, 6)

# =============================================================================
# Beat 2: three layer rows build down the screen
# =============================================================================
def row_title(row, frame):
    title = create_text(f"RowTitle_{row}", ROW_TITLE[row], (-2.05, -0.02, ROW_Z[row] + 0.45), 0.24,
                        M.caption, align_x="LEFT", align_y="BOTTOM_BASELINE")
    pop_in(title, frame, 1.0, duration=8)
    return title


def drop_signal(name, z_from, z_to, frame):
    dot = create_sphere(name, 0.07, M.pulse_dot, (-2.25, -0.05, z_from))
    keyframe(dot, "scale", 1, (0, 0, 0))
    keyframe(dot, "scale", frame - 1, (0, 0, 0))
    keyframe(dot, "scale", frame, (1, 1, 1))
    keyframe(dot, "location", frame, (-2.25, -0.05, z_from))
    keyframe(dot, "location", frame + 9, (-2.25, -0.05, z_to))
    keyframe(dot, "scale", frame + 9, (1, 1, 1))
    keyframe(dot, "scale", frame + 10, (0, 0, 0))


rows = {"edges": [], "shapes": [], "parts": []}
t_edges = tl.word(2, "edges")
titles = [row_title("edges", F(t_edges) - 4)]
EDGE_GLYPHS = [[[(0, -0.3), (0, 0.3)]], [[(-0.3, 0), (0.3, 0)]], [[(-0.25, -0.25), (0.25, 0.25)]]]
for k, strokes in enumerate(EDGE_GLYPHS):
    glyph = create_polyline(f"Edge_{k}", strokes, M.line, 0.035, ((k - 1) * 1.25, 0, ROW_Z["edges"]))
    pop_in(glyph, F(t_edges) + k * 3, 1.0, duration=8)
    rows["edges"].append(glyph)
CAT = ["#......#", "##....##", "########", "#.####.#", "########", "###..###", ".######.", "..####.."]
egg = create_pixel_grid("EasterEgg_Cat", CAT, 0.06, M.egg, None, (1.6, 0, ROW_Z["edges"] - 0.05))
EGG_FRAME = F(t_edges) + 20
visible_between(egg, EGG_FRAME, EGG_FRAME + 4)

t_corners, t_curves = tl.word(2, "corners"), tl.word(2, "curves")
titles.append(row_title("shapes", F(t_corners) - 6))
drop_signal("Signal_1", ROW_Z["edges"], ROW_Z["shapes"], F(t_corners) - 9)
shape_parts = [([[(-0.3, 0.3), (-0.3, -0.3), (0.3, -0.3)]], t_corners),
               ([arc_points(0.3, -0.3, 0.6, 90, 180)], t_curves),
               ([ellipse_points(0, 0, 0.33, 0.33)], t_curves + 0.3)]
for k, (strokes, t_shape) in enumerate(shape_parts):
    shape = create_polyline(f"Shape_{k}", strokes, M.line, 0.035, ((k - 1) * 1.25, 0, ROW_Z["shapes"]))
    keyframe(shape.data, "bevel_factor_end", 1, 0.0)
    trace_stroke(shape, F(t_shape), F(t_shape + 0.4))
    rows["shapes"].append(shape)

t_eyes = tl.word(2, "eyes")
titles.append(row_title("parts", F(t_eyes) - 6))
drop_signal("Signal_2", ROW_Z["shapes"], ROW_Z["parts"], F(t_eyes) - 9)
PART_X = {"EyeL": -1.45, "EyeR": -0.75, "Nose": 0.35, "Mouth": 1.45}
PART_WORD = {"EyeL": "eyes", "EyeR": "eyes", "Nose": "a nose", "Mouth": "a mouth"}
ROW_PART_S = 1.1
flyers = {}
for name, (strokes, _) in FACE_PARTS.items():
    z = ROW_Z["parts"] + (0.38 if name == "Mouth" else 0.0)
    part = create_polyline(f"Row_{name}", strokes, M.line, 0.03, (PART_X[name], -0.01, z))
    part.scale = (ROW_PART_S,) * 3
    t_part = tl.word(2, PART_WORD[name]) + (0.12 if name == "EyeR" else 0)
    keyframe(part.data, "bevel_factor_end", 1, 0.0)
    trace_stroke(part, F(t_part), F(t_part + 0.35))
    flyers[name] = part

# =============================================================================
# Beat 3: the parts fly into the face, the phone locks on, then back to frame 1
# =============================================================================
t_add, t_boom, t_face = tl.word(3, "Add up"), tl.word(3, "boom"), tl.word(3, "face,")
for obj in rows["edges"] + rows["shapes"] + titles:
    pop_out(obj, F(t_add), 8)
for k, (name, part) in enumerate(flyers.items()):
    _, (ox, oz) = FACE_PARTS[name]
    f0 = F(t_add + 0.3) + k * 3
    keyframe(part, "location", f0, tuple(part.location))
    keyframe(part, "scale", f0, (ROW_PART_S,) * 3)
    keyframe(part, "location", f0 + 12, (PHONE_C.x + ox * PHONE_S, -0.01, PHONE_C.z + oz * PHONE_S))
    keyframe(part, "scale", f0 + 12, (PHONE_S,) * 3)
    keyframe(part, "scale", f0 + 13, (0, 0, 0))              # merges into the face's own stroke
    pulse(face_parts[name], f0 + 12, 1.3, 10)

keyframe(phone, "scale", F(t_boom) - 1, (PHONE_S,) * 3)
pulse(phone, F(t_boom), 1.08, 12)
trace_stroke(box, F(t_face), F(t_face) + 8)
keyframe(box, "scale", F(t_face), (1.35, 1.35, 1.35))
keyframe(box, "scale", F(t_face) + 10, (1, 1, 1))
pop_in(tag, F(t_face) + 8, 1.0, duration=8)

score = create_text("Score", "98% = you", (0, -0.02, 2.55), 0.62, M.tagline, align_y="BOTTOM_BASELINE")
pop_in(score, F(tl.word(3, "ninety-eight")), 1.0, duration=10)
card = create_text("PartTwoCard", "Full video: Part 2", (0, -0.02, 1.75), 0.3, M.text_white,
                   align_y="BOTTOM_BASELINE")
card_line = create_rect("PartTwoCard_Line", 3.3, 0.02, M.accent, (0, -0.02, 1.62))
pop_in(card, F(tl.word(3, "Part 2")) - 3, 1.0, duration=10)
pop_in(card_line, F(tl.word(3, "Part 2")), (3.3, 1, 0.02), duration=10)

CLEAR = END - 22                                           # back to exactly frame 1 for the loop
for obj in (score, card, card_line, tag):
    pop_out(obj, CLEAR, 8)
trace_stroke(box, CLEAR + 4, CLEAR + 14, start=1.0, end=0.0)

# =============================================================================
# Camera, stars, markers
# =============================================================================
rig = CameraRig(scene, lens=50)
LOOK = (0, 0, -0.05)
for seconds, distance, orbit in ((0.0, 11.7, (0.25, 0.1)), (tl.start(2), 11.5, (0.0, 0.1)),
                                 (tl.start(3), 11.2, (-0.25, 0.0)), (tl.end(3), 11.2, (-0.1, 0.0)),
                                 (tl.seconds, 11.7, (0.25, 0.1))):
    rig.shot(min(F(seconds), END), LOOK, distance, orbit, label_space=False)

add_starfield(END, M.star, count=26, radius=(0.025, 0.05))
add_beat_markers(scene, tl, extra=[("easter egg", EGG_FRAME)])
scene.frame_set(1)
print(f"Short 02s built: {END} frames, beats at {[F(b.start) for b in tl.beats.values()]}, egg at {EGG_FRAME}")
