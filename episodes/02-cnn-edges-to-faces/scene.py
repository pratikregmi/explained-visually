"""
Episode 02: From edges to faces, how a CNN sees you (Part 2), 60 s
====================================================================
Every cue is timed from voiceover/timings.json (``explainer voice 02``).

    explainer stills 02        review PNGs at each beat's midpoint
    explainer render 02        full MP4 with the voice-over

STORY (beats from script.md)
  1  Part 1's edge image next to the phone's face: "?" -> dive into the phone.
  2  A deck of dozens of filters; three step forward (|, -, /), each scans the
     same image and drops its own feature map.
  3  ReLU: a gate sweeps a row (-2 0 3 -1); negatives flip to 0, the 3 survives.
  4  Max pooling: 2x2 blocks keep their biggest number, 16 numbers -> 4.
  5  Layer 2 turns edge maps into combos: a corner snaps together, a curve, a circle.
  6  Layer 3: eyes, nose, mouth.
  7  The parts fly into a face, a score bar fills to 98%, the phone locks on.
  8  Recap strip edge -> corner -> eye -> face; title card; collapse to a point of light.

EASTER EGG: 4 frames in beat 2, one card at the back of the deck shows Part 1's pixel cat.
"""

import math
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
    return Path(bpy.path.abspath("//"))           # run from a saved .blend next to the files


EPISODE_DIR = _episode_dir()
REPO_ROOT = EPISODE_DIR.parents[1]
sys.path.insert(0, str(REPO_ROOT))
for _name in [m for m in sys.modules if m.startswith("explainer_kit")]:
    del sys.modules[_name]                         # fresh toolkit on every run inside Blender

from explainer_kit import palette                                     # noqa: E402
from explainer_kit.animation import (flash, interpolation, keyframe, move_to,  # noqa: E402
                                     pop_in, pop_out, pulse, trace_stroke, visible_between)
from explainer_kit.camera import CameraRig                            # noqa: E402
from explainer_kit.materials import emission_material                 # noqa: E402
from explainer_kit.scene import (add_beat_markers, add_glow, add_starfield,  # noqa: E402
                                 add_voiceover, configure_render, configure_video_output,
                                 reset_scene)
from explainer_kit.shapes import (arc_points, corner_brackets, create_empty,  # noqa: E402
                                  create_pixel_grid, create_polyline, create_rect,
                                  create_sphere, create_text, ellipse_points, measure,
                                  rounded_rect_points)
from explainer_kit.timeline import Timeline                           # noqa: E402

# =============================================================================
# Setup
# =============================================================================
tl = Timeline.from_episode(str(EPISODE_DIR))
F = tl.frame
END = tl.end_frame
video = tl.config.get("video", {})

scene = reset_scene()
configure_render(scene, tl.fps, END, (video.get("width", 1920), video.get("height", 1080)))
configure_video_output(scene, str(REPO_ROOT / "renders" / EPISODE_DIR.name / f"{EPISODE_DIR.name}_"))
add_glow(scene, strength=0.3, size=0.35, threshold=1.0)
add_voiceover(scene, tl.audio_path)


class M:
    """Materials (clean look: panels/text <= 1, lines and accents above 1 get a soft halo)."""
    line = emission_material("Line", palette.CYAN, 1.8)
    line_dim = emission_material("LineDim", palette.CYAN, 0.75)
    edge = emission_material("Edge", palette.WHITE, 2.5, brightness_from_object_color=True)
    pixel_dark = emission_material("PixelDark", palette.NAVY, 1.5)
    pixel_mid = emission_material("PixelMid", palette.CYAN, 0.3)
    pixel_bright = emission_material("PixelBright", palette.CYAN, 0.85)
    screen = emission_material("Screen", (0.01, 0.02, 0.05, 1), 1.0)
    text_white = emission_material("TextWhite", palette.WHITE, 0.95)
    text_ink = emission_material("TextInk", palette.INK, 1)
    filter_frame = emission_material("FilterFrame", palette.MAGENTA, 1.5)
    weight_neg = emission_material("WeightNeg", palette.MAGENTA, 1.0)
    accent = emission_material("Accent", palette.MAGENTA, 1.6)
    accent_text = emission_material("AccentText", palette.MAGENTA, 1.0)
    caption = emission_material("Caption", palette.SOFT_GREY, 0.9)
    label = emission_material("Label", palette.WHITE, 0.95)
    underline = emission_material("Underline", palette.MAGENTA, 1.4)
    hardware = emission_material("Hardware", palette.STEEL, 0.9)
    pulse_dot = emission_material("PulseDot", palette.MAGENTA, 6)
    title = emission_material("Title", palette.WHITE, 1.0)
    tagline = emission_material("Tagline", palette.CYAN, 1.0)
    end_line = emission_material("EndLine", palette.CYAN, 2.2)
    end_dot = emission_material("EndDot", palette.WHITE, 8)
    star = emission_material("Star", palette.STAR, 0.45)
    egg = emission_material("Egg", palette.MAGENTA, 1.0)


FACE_C = Vector((0, 0, 0.3))                         # where the face (and phone) sits in beats 7-8
HEAD = ellipse_points(0, 0, 1.15, 1.45)
FACE_PARTS = {  # name: (strokes around the part's own centre, offset of that centre in the face)
    "EyeL": ([ellipse_points(0, 0, 0.22, 0.13, 24), ellipse_points(0, 0, 0.06, 0.06, 12)], (-0.45, 0.35)),
    "EyeR": ([ellipse_points(0, 0, 0.22, 0.13, 24), ellipse_points(0, 0, 0.06, 0.06, 12)], (0.45, 0.35)),
    "Nose": ([[(0.0, 0.2), (-0.14, -0.28), (0.1, -0.32)]], (0.0, 0.0)),
    "Mouth": ([arc_points(0, 0, 0.55, 200, 340)], (0.0, -0.35)),
}
FACE_STROKES = [HEAD] + [[(x + ox, z + oz) for x, z in stroke]
                         for strokes, (ox, oz) in FACE_PARTS.values() for stroke in strokes]


def build_phone(prefix, location):
    """Phone with a screen, lens, button and a face-detection box (child objects)."""
    phone = create_empty(prefix, location)
    create_polyline(f"{prefix}_Body", [rounded_rect_points(1.8, 3.5, 0.25)], M.line_dim, 0.03, parent=phone)
    create_rect(f"{prefix}_Screen", 1.6, 3.1, M.screen, (0, 0.04, 0), phone)
    create_polyline(f"{prefix}_Lens", [ellipse_points(0, 1.64, 0.05, 0.05, 16)], M.line_dim, 0.015, parent=phone)
    create_rect(f"{prefix}_Button", 0.04, 0.5, M.line_dim, (0.93, 0, 0.6), phone)
    box = create_polyline(f"{prefix}_FaceBox", corner_brackets(1.45, 1.8, 0.28), M.accent, 0.025, parent=phone)
    tag = create_text(f"{prefix}_FaceTag", "FACE 98%", (0, -0.02, 1.1), 0.16, M.accent_text, phone)
    keyframe(box.data, "bevel_factor_end", 1, 0.0)
    keyframe(tag, "scale", 1, (0, 0, 0))
    return phone, box, tag


def lock_on(box, tag, frame):
    """Detection box snaps onto the face, then its tag appears."""
    trace_stroke(box, frame, frame + 8)
    keyframe(box, "scale", frame, (1.35, 1.35, 1.35))
    keyframe(box, "scale", frame + 10, (1, 1, 1))
    pop_in(tag, frame + 8, 1.0, duration=8)


def hidden_until(obj, frame):
    keyframe(obj, "scale", 1, (0, 0, 0))
    keyframe(obj, "scale", frame - 1, (0, 0, 0))


def number_cell(name, value, x, z, pitch, parent, lit=False, size=None):
    """A square cell with its number: bright cells get dark ink text."""
    cell = create_rect(f"{name}_Cell", pitch * 0.9, pitch * 0.9, M.pixel_bright if lit else M.pixel_dark,
                       (x, 0, z), parent)
    text = create_text(f"{name}_Value", str(value), (x, -0.02, z), size or pitch * 0.45,
                       M.text_ink if lit else (M.weight_neg if value < 0 else M.text_white), parent)
    return cell, text


# =============================================================================
# Beat 1: edges from Part 1, but edges aren't a face
# =============================================================================
t1 = tl.start(1)
hook = create_empty("HookImage", (-3.0, 0, 0))
for r in range(6):
    for c in range(6):
        cell = create_rect(f"Hook_{r}{c}", 0.45, 0.45, M.pixel_bright if c >= 3 else M.pixel_dark,
                           ((c - 2.5) * 0.5, 0, (2.5 - r) * 0.5), hook)
        pop_in(cell, F(t1 + 0.05) + abs(c - 2.5) * 3 + r, (0.45, 1, 0.45), duration=8)
hook_edge = create_rect("Hook_Edge", 0.05, 3.1, M.edge, (0, -0.015, 0), hook)
hook_edge.color = (0.6, 0, 0, 1)
keyframe(hook_edge, "color", 1, (0.6, 0, 0, 1))
keyframe(hook_edge, "scale", F(t1 + 0.4), (0.05, 1, 0))
keyframe(hook_edge, "scale", F(t1 + 0.9), (0.05, 1, 3.1))
flash(hook_edge, F(tl.word(1, "found edges")), peak=1.6, rest=0.6, rise=3, fall=16)

t_but, t_aface, t_you = tl.word(1, "But edges"), tl.word(1, "a face"), tl.word(1, "to you")
phone1, _, _ = build_phone("HookPhone", (3.0, 0, 0))
hook_face = create_polyline("HookFace", FACE_STROKES, M.line, 0.035, location=(3.0, 0, 0))
pop_in(phone1, F(t_but), 1.0, duration=12)
keyframe(hook_face.data, "bevel_factor_end", 1, 0.0)
trace_stroke(hook_face, F(t_but + 0.1), F(t_aface + 0.3))
question = create_text("Question", "?", (0, -0.02, 0), 1.2, M.accent)
pop_in(question, F(t_aface), 1.0, duration=10)
pulse(question, F(t_you) - 6, 1.25, 12)
t_dive_out = tl.end(1) + 0.35
for obj in (hook, question):
    pop_out(obj, F(t_dive_out) - 6, 6)
for obj in (phone1, hook_face):
    pop_out(obj, F(t_dive_out), 4)

# =============================================================================
# Beat 2: dozens of filters, each makes its own feature map
# =============================================================================
t2 = tl.start(2)
IMG = ["......",
       "..##..",
       ".####.",
       "######",
       "######",
       "......"]
IMG_V = [[1 if ch == "#" else 0 for ch in row] for row in IMG]
KERNELS = {  # name: (3x3 weights, glyph strokes drawn on the card)
    "Vertical": ([[-1, 0, 1]] * 3, [[(0, -0.24), (0, 0.24)]]),
    "Horizontal": ([[1, 1, 1], [0, 0, 0], [-1, -1, -1]], [[(-0.24, 0), (0.24, 0)]]),
    "Diagonal": ([[0, 1, 1], [-1, 0, 1], [-1, -1, 0]], [[(-0.21, -0.21), (0.21, 0.21)]]),
}


def convolve(kernel):
    return [[sum(kernel[i][j] * IMG_V[r + i][c + j] for i in range(3) for j in range(3))
             for c in range(4)] for r in range(4)]


IMG_PITCH, IMG_Z = 0.26, 0.9
image2 = create_pixel_grid("Image2", IMG, IMG_PITCH, M.pixel_bright, M.pixel_dark, (0, 0, IMG_Z), gap=0.1)
pop_in(image2, F(t2 + 0.1), 1.0, duration=10)
image_frame = create_polyline("Image2_Frame", [rounded_rect_points(6 * IMG_PITCH + 0.18, 6 * IMG_PITCH + 0.18, 0.06)], M.line_dim, 0.012,
                              location=(0, 0, IMG_Z))
pop_in(image_frame, F(t2 + 0.1), 1.0, duration=10)

t_dozens = tl.word(2, "dozens")
CARD, CARD_Z, DECK = 0.75, -0.6, 13
HERO_SLOT = {4: "Vertical", 6: "Horizontal", 8: "Diagonal"}
HERO_X = {"Vertical": -3.6, "Horizontal": 0.0, "Diagonal": 3.6}
deck, heroes = [], {}
for k in range(DECK):
    angle = math.radians(-54 + 108 * k / (DECK - 1))
    card = create_empty(f"Card_{k}", (4.2 * math.sin(angle), 0.02 * k, CARD_Z - 0.9 * (1 - math.cos(angle))))
    card.rotation_euler = (0, angle, 0)
    create_polyline(f"Card_{k}_Frame", [rounded_rect_points(CARD, CARD, 0.06)], M.filter_frame, 0.018, parent=card)
    create_rect(f"Card_{k}_Back", CARD - 0.04, CARD - 0.04, M.screen, (0, 0.02, 0), card)
    name = HERO_SLOT.get(k)
    if name:
        create_polyline(f"Card_{k}_Glyph", KERNELS[name][1], M.line, 0.03, parent=card)
        heroes[name] = card
    else:                                   # other filters: faint random strokes
        a = math.radians(17 * k)
        create_polyline(f"Card_{k}_Glyph", [[(-0.2 * math.cos(a), -0.2 * math.sin(a)),
                                             (0.2 * math.cos(a), 0.2 * math.sin(a))]], M.line_dim, 0.018, parent=card)
    pop_in(card, F(t_dozens - 0.2) + k, 1.0, duration=8)
    deck.append(card)

CAT = ["#......#", "##....##", "########", "#.####.#", "########", "###..###", ".######.", "..####.."]
egg_cat = create_pixel_grid("EasterEgg_Cat", CAT, 0.075, M.egg, None, (0, -0.01, 0), deck[11])
t_vertical = tl.word(2, "Vertical")
EGG_FRAME = min(F(t_dozens - 0.2) + 19, F(t_vertical) - 9)
visible_between(egg_cat, EGG_FRAME, EGG_FRAME + 4)

for card in deck:
    if card not in heroes.values():
        pop_out(card, F(t_vertical) - 4, 6)

MAP_PITCH, MAP_Z = 0.28, -2.05
scanner = create_polyline("Scanner", [rounded_rect_points(3 * IMG_PITCH, 3 * IMG_PITCH, 0.04)],
                          M.accent, 0.02, location=(0, -0.03, IMG_Z))
with interpolation("CONSTANT"):
    keyframe(scanner, "scale", 1, (0, 0, 0))
maps = {}
for name, t_name in (("Vertical", t_vertical), ("Horizontal", tl.word(2, "horizontal")),
                     ("Diagonal", tl.word(2, "diagonals"))):
    card, x = heroes[name], HERO_X[name]
    move_to(card, "location", F(t_name - 0.25), F(t_name + 0.2), (x, -0.05, CARD_Z))
    move_to(card, "rotation_euler", F(t_name - 0.25), F(t_name + 0.2), (0, 0, 0))
    pulse(card, F(t_name + 0.2), 1.15, 10)
    fmap = create_empty(f"Map_{name}", (x, 0, MAP_Z))
    values = convolve(KERNELS[name][0])
    scan_start = F(t_name + 0.25)
    for r in range(4):
        for c in range(4):
            level = abs(values[r][c])
            mat = M.pixel_bright if level >= 2 else (M.pixel_mid if level == 1 else M.pixel_dark)
            cell = create_rect(f"Map_{name}_{r}{c}", MAP_PITCH * 0.9, MAP_PITCH * 0.9, mat,
                               ((c - 1.5) * MAP_PITCH, 0, (1.5 - r) * MAP_PITCH), fmap)
            pop_in(cell, scan_start + (r * 4 + c) * 2 + 1, (MAP_PITCH * 0.9, 1, MAP_PITCH * 0.9), duration=5)
    with interpolation("CONSTANT"):                           # the filter scans the image, stop by stop
        keyframe(scanner, "scale", scan_start, (1, 1, 1))
        for k in range(16):
            r, c = divmod(k, 4)
            keyframe(scanner, "location", scan_start + k * 2,
                     ((c - 1.5) * IMG_PITCH, -0.03, IMG_Z + (1.5 - r) * IMG_PITCH))
        keyframe(scanner, "scale", scan_start + 32, (0, 0, 0))
    maps[name] = (fmap, values)
for k, (fmap, _) in enumerate(maps.values()):
    pulse(fmap, F(tl.word(2, "feature map")) + k * 3, 1.12, 12)
map_tag = create_text("MapTag", "3 feature maps", (0, -0.02, MAP_Z - 0.95), 0.2, M.caption)
pop_in(map_tag, F(tl.word(2, "feature map")), 1.0, duration=8)

t3 = tl.start(3)
for obj in [image2, image_frame, map_tag] + list(heroes.values()) + [m for m, _ in maps.values()]:
    pop_out(obj, F(t3 - 0.3), 8)

# =============================================================================
# Beat 3: ReLU, negatives become zero
# =============================================================================
RELU_ROW, RELU_PITCH, RELU_Z = [-2, 0, 3, -1], 1.3, -0.25
relu = create_empty("ReLU", (0, 0, RELU_Z))
relu_numbers = {}
for k, value in enumerate(RELU_ROW):
    x = (k - 1.5) * RELU_PITCH
    cell, text = number_cell(f"ReLU_{k}", value, x, 0, RELU_PITCH, relu, lit=value > 0, size=0.55)
    pop_in(cell, F(t3 + 0.1) + k * 3, (RELU_PITCH * 0.9, 1, RELU_PITCH * 0.9), duration=8)
    pop_in(text, F(t3 + 0.2) + k * 3, 1.0, duration=8)
    relu_numbers[k] = text
rule = create_text("ReLU_Rule", "negative → 0", (0, -0.02, 1.35), 0.42, M.text_white, align_y="BOTTOM_BASELINE")
pop_in(rule, F(tl.word(3, "simple rule")), 1.0, duration=10)
pulse(rule, F(tl.word(3, "negative")), 1.12, 12)

t_gate, gate_seconds, GATE_X = tl.word(3, "becomes zero") - 0.3, 1.3, 3.1
gate = create_rect("ReLU_Gate", 0.06, 1.75, M.accent, (-GATE_X, -0.06, RELU_Z))
hidden_until(gate, F(t_gate))
keyframe(gate, "scale", F(t_gate), (0.06, 1, 1.75))
with interpolation("LINEAR"):
    keyframe(gate, "location", F(t_gate), (-GATE_X, -0.06, RELU_Z))
    keyframe(gate, "location", F(t_gate + gate_seconds), (GATE_X, -0.06, RELU_Z))
pop_out(gate, F(t_gate + gate_seconds), 5)
for k, value in enumerate(RELU_ROW):
    if value >= 0:
        continue
    x = (k - 1.5) * RELU_PITCH
    t_pass = t_gate + (x + GATE_X) / (2 * GATE_X) * gate_seconds
    pop_out(relu_numbers[k], F(t_pass), 4)
    zero = create_text(f"ReLU_{k}_Zero", "0", (x, -0.02, 0), 0.55, M.text_white, relu)
    hidden_until(zero, F(t_pass) + 3)
    pop_in(zero, F(t_pass) + 3, 1.0, duration=8)
t_strong = tl.word(3, "strong signals")
kept_tag = create_text("ReLU_Kept", "survives", (0.5 * RELU_PITCH, -0.02, RELU_Z - 1.05), 0.24, M.tagline)
pop_in(kept_tag, F(t_strong), 1.0, duration=8)
keyframe(relu_numbers[2], "scale", F(t_strong) - 1, (1, 1, 1))
pulse(relu_numbers[2], F(t_strong), 1.3, 14)

t4 = tl.start(4)
for obj in (relu, rule, kept_tag):
    pop_out(obj, F(t4 - 0.3), 8)

# =============================================================================
# Beat 4: max pooling, keep the biggest number of each 2x2 block
# =============================================================================
POOL_IN = [[0, 3, 1, 0], [1, 2, 0, 0], [0, 0, 0, 2], [1, 0, 3, 1]]
P_PITCH, P_IN_X, P_OUT_X, P_Z = 0.8, -2.5, 2.9, -0.15
pool_in = create_empty("PoolIn", (P_IN_X, 0, P_Z))
pool_numbers = {}
for r in range(4):
    for c in range(4):
        x, z = (c - 1.5) * P_PITCH, (1.5 - r) * P_PITCH
        cell, text = number_cell(f"Pool_{r}{c}", POOL_IN[r][c], x, z, P_PITCH, pool_in, size=0.36)
        pop_in(cell, F(t4 + 0.05) + r * 3 + c, (P_PITCH * 0.9, 1, P_PITCH * 0.9), duration=8)
        pop_in(text, F(t4 + 0.15) + r * 3 + c, 1.0, duration=8)
        pool_numbers[r, c] = text

t_block, t_big, t_small = tl.word(4, "two-by-two"), tl.word(4, "biggest"), tl.word(4, "Smaller map")
pool_out = create_empty("PoolOut", (P_OUT_X, 0, P_Z))
for b, (br, bc) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
    cx, cz = (bc * 2 - 1) * P_PITCH, (1 - br * 2) * P_PITCH
    block = create_polyline(f"Pool_Block_{b}", [rounded_rect_points(2 * P_PITCH + 0.05, 2 * P_PITCH + 0.05, 0.08)],
                            M.accent, 0.022, location=(cx, -0.04, cz), parent=pool_in)
    keyframe(block.data, "bevel_factor_end", 1, 0.0)
    trace_stroke(block, F(t_block) + b * 5, F(t_block) + b * 5 + 10)
    cells = [(br * 2 + i, bc * 2 + j) for i in range(2) for j in range(2)]
    winner = max(cells, key=lambda rc: POOL_IN[rc[0]][rc[1]])
    value = POOL_IN[winner[0]][winner[1]]
    wx, wz = (winner[1] - 1.5) * P_PITCH, (1.5 - winner[0]) * P_PITCH
    f_win = F(t_big) + b * 4
    for rc in cells:                                        # the losers shrink away
        if rc != winner:
            keyframe(pool_numbers[rc], "scale", f_win, (1, 1, 1))
            keyframe(pool_numbers[rc], "scale", f_win + 8, (0.45, 0.45, 0.45))
    lit = create_rect(f"Pool_Win_{b}", P_PITCH * 0.9, P_PITCH * 0.9, M.pixel_bright, (wx, -0.01, wz), pool_in)
    pop_in(lit, f_win, (P_PITCH * 0.9, 1, P_PITCH * 0.9), duration=8)
    pop_out(pool_numbers[winner], f_win - 1, 1)
    ink = create_text(f"Pool_Win_{b}_Value", str(value), (wx, -0.02, wz), 0.36, M.text_ink, pool_in)
    hidden_until(ink, f_win)
    pop_in(ink, f_win, 1.0, duration=8)
    # the winner flies into the 2x2 map on the right
    ox, oz = (bc - 0.5) * P_PITCH, (0.5 - br) * P_PITCH
    flyer = create_text(f"Pool_Fly_{b}", str(value), (P_IN_X + wx, -0.08, P_Z + wz), 0.36, M.tagline)
    f_fly = F(t_small - 0.3) + b * 3
    hidden_until(flyer, f_fly)
    keyframe(flyer, "scale", f_fly, (1, 1, 1))
    keyframe(flyer, "location", f_fly, (P_IN_X + wx, -0.08, P_Z + wz))
    keyframe(flyer, "location", f_fly + 14, (P_OUT_X + ox, -0.08, P_Z + oz))
    keyframe(flyer, "scale", f_fly + 14, (1, 1, 1))
    keyframe(flyer, "scale", f_fly + 15, (0, 0, 0))
    cell, text = number_cell(f"PoolOut_{b}", value, ox, oz, P_PITCH, pool_out, lit=True, size=0.36)
    pop_in(cell, f_fly + 13, (P_PITCH * 0.9, 1, P_PITCH * 0.9), duration=6)
    pop_in(text, f_fly + 14, 1.0, duration=6)
arrow = create_text("Pool_Arrow", "→", (0.75, -0.02, P_Z), 0.6, M.text_white)
pop_in(arrow, F(t_small - 0.4), 1.0, duration=8)
counter = create_text("Pool_Counter", "16 → 4 numbers", (0.2, -0.02, P_Z - 2.0), 0.3, M.caption,
                      align_y="BOTTOM_BASELINE")
pop_in(counter, F(tl.word(4, "same important")), 1.0, duration=10)

t5 = tl.start(5)
for obj in (pool_in, pool_out, arrow, counter):
    pop_out(obj, F(t5 - 0.3), 8)

# =============================================================================
# Beat 5: layer 2 combines edge maps into corners, curves, circles
# =============================================================================
STACK_X = -4.7
stack = create_empty("Layer1Stack", (STACK_X, 0, 0.1))
for k, (fmap_name, (_, values)) in enumerate(maps.items()):
    offset = (k - 1) * 0.2
    sheet = create_empty(f"Stack_{k}", (offset, 0.05 * (2 - k), offset), stack)
    create_rect(f"Stack_{k}_Back", 1.35, 1.35, M.screen, (0, 0.01, 0), sheet)
    create_polyline(f"Stack_{k}_Frame", [rounded_rect_points(1.35, 1.35, 0.06)], M.hardware, 0.014, parent=sheet)
    rows = ["".join("#" if abs(v) >= 2 else "." for v in row) for row in values]
    create_pixel_grid(f"Stack_{k}_Map", rows, 0.27, M.pixel_bright, M.pixel_dark, (0, -0.01, 0), sheet)
    pop_in(sheet, F(t5 + 0.1) + k * 3, 1.0, duration=8)
stack_tag = create_text("Layer1Tag", "layer 1 maps", (STACK_X, -0.02, -1.15), 0.2, M.caption)
pop_in(stack_tag, F(t5 + 0.3), 1.0, duration=8)

L2_X = 1.1
layer2 = create_empty("Layer2", (L2_X, 0, 0))
panel2 = create_polyline("Layer2_Panel", [rounded_rect_points(7.2, 2.7, 0.2)], M.hardware, 0.025, parent=layer2)
keyframe(panel2.data, "bevel_factor_end", 1, 0.0)
trace_stroke(panel2, F(t5 + 0.2), F(t5 + 1.0))
layer2_tag = create_text("Layer2_Tag", "layer 2", (-3.35, -0.02, 1.0), 0.2, M.caption, layer2,
                         align_x="LEFT", align_y="BOTTOM_BASELINE")
pop_in(layer2_tag, F(t5 + 0.6), 1.0, duration=8)

t_maps = tl.word(5, "edge maps")
x0, x1 = STACK_X + 0.95, L2_X - 3.7
link = create_rect("Layer_Link", x1 - x0, 0.035, M.hardware, ((x0 + x1) / 2, 0.02, 0))
pop_in(link, F(t_maps - 0.4), (x1 - x0, 1, 0.035), duration=6)
dot = create_sphere("Layer_Signal", 0.08, M.pulse_dot, (x0, -0.05, 0))
hidden_until(dot, F(t_maps))
keyframe(dot, "scale", F(t_maps), (1, 1, 1))
keyframe(dot, "location", F(t_maps), (x0, -0.05, 0))
keyframe(dot, "location", F(t_maps + 0.5), (x1, -0.05, 0))
keyframe(dot, "scale", F(t_maps + 0.5), (1, 1, 1))
keyframe(dot, "scale", F(t_maps + 0.5) + 1, (0, 0, 0))
pulse(stack, F(t_maps - 0.1), 1.08, 10)

t_corner, t_curve, t_circle = tl.word(5, "corners"), tl.word(5, "curves"), tl.word(5, "circles")
corner_v = create_polyline("Corner_V", [[(-0.4, -0.45), (-0.4, 0.45)]], M.line, 0.035, (-2.4 - 0.45, 0, 0.1), layer2)
corner_h = create_polyline("Corner_H", [[(-0.4, -0.45), (0.45, -0.45)]], M.line, 0.035, (-2.4, 0, 0.1 - 0.45), layer2)
for part in (corner_v, corner_h):
    pop_in(part, F(t_corner - 0.55), 1.0, duration=8)
move_to(corner_v, "location", F(t_corner - 0.2), F(t_corner + 0.2), (-2.4, 0, 0.1))
move_to(corner_h, "location", F(t_corner - 0.2), F(t_corner + 0.2), (-2.4, 0, 0.1))
curve = create_polyline("Curve", [arc_points(0.45, -0.45, 0.9, 90, 180)], M.line, 0.035, (0, 0, 0.1), layer2)
circle = create_polyline("Circle", [ellipse_points(0, 0, 0.5, 0.5)], M.line, 0.035, (2.4, 0, 0.1), layer2)
for obj, t_obj in ((curve, t_curve), (circle, t_circle)):
    keyframe(obj.data, "bevel_factor_end", 1, 0.0)
    trace_stroke(obj, F(t_obj - 0.1), F(t_obj + 0.5))
for name, x, t_obj in (("corner", -2.4, t_corner), ("curve", 0, t_curve), ("circle", 2.4, t_circle)):
    tag = create_text(f"Layer2_{name}", name, (x, -0.02, -0.95), 0.2, M.caption, layer2)
    pop_in(tag, F(t_obj + 0.2), 1.0, duration=8)

# =============================================================================
# Beat 6: layer 3 combines shapes into face parts
# =============================================================================
t6 = tl.start(6)
for obj in (stack, stack_tag, link):
    pop_out(obj, F(t6 - 0.1), 8)
move_to(layer2, "location", F(t6), F(t6 + 0.7), (-3.5, 0, 0))
move_to(layer2, "scale", F(t6), F(t6 + 0.7), (0.5, 0.5, 0.5))

L3_X = 2.25
layer3 = create_empty("Layer3", (L3_X, 0, 0))
panel3 = create_polyline("Layer3_Panel", [rounded_rect_points(5.8, 2.7, 0.2)], M.hardware, 0.025, parent=layer3)
keyframe(panel3.data, "bevel_factor_end", 1, 0.0)
trace_stroke(panel3, F(t6 + 0.1), F(t6 + 0.8))
layer3_tag = create_text("Layer3_Tag", "layer 3", (-2.65, -0.02, 1.0), 0.2, M.caption, layer3,
                         align_x="LEFT", align_y="BOTTOM_BASELINE")
pop_in(layer3_tag, F(t6 + 0.4), 1.0, duration=8)
x0, x1 = -3.5 + 1.85, L3_X - 2.95
link23 = create_rect("Layer23_Link", x1 - x0, 0.035, M.hardware, ((x0 + x1) / 2, 0.02, 0))
pop_in(link23, F(t6 + 0.6), (x1 - x0, 1, 0.035), duration=6)

LAYER3_SPOT = {"EyeL": ((0.05, 0.25), 1.6), "EyeR": ((0.85, 0.25), 1.6),
               "Nose": ((2.25, 0.2), 1.7), "Mouth": ((3.9, 0.5), 1.4)}
PART_WORD = {"EyeL": "Eyes", "EyeR": "Eyes", "Nose": "Noses", "Mouth": "A mouth"}
parts = {}
for name, (strokes, _) in FACE_PARTS.items():
    (x, z), size = LAYER3_SPOT[name]
    part = create_polyline(f"Part_{name}", strokes, M.line, 0.032, (x, -0.01, z))
    t_word = tl.word(6, PART_WORD[name]) + (0.12 if name == "EyeR" else 0)
    hidden_until(part, F(t_word))
    keyframe(part, "scale", F(t_word), (size, size, size))
    keyframe(part.data, "bevel_factor_end", 1, 0.0)
    trace_stroke(part, F(t_word), F(t_word + 0.45))
    parts[name] = (part, size)
for name, x, t_word in (("eyes", 0.45, "Eyes"), ("nose", 2.25, "Noses"), ("mouth", 3.9, "A mouth")):
    tag = create_text(f"Layer3_{name}", name, (x - L3_X, -0.02, -0.95), 0.2, M.caption, layer3)
    pop_in(tag, F(tl.word(6, t_word) + 0.2), 1.0, duration=8)

# =============================================================================
# Beat 7: the clues add up to a face
# =============================================================================
t7 = tl.start(7)
for obj in (layer2, layer3, link23):
    pop_out(obj, F(t7 - 0.1), 8)
head = create_polyline("Head", [HEAD], M.line, 0.035, location=tuple(FACE_C))
keyframe(head.data, "bevel_factor_end", 1, 0.0)
trace_stroke(head, F(t7 + 0.1), F(t7 + 0.9))

PART_ARRIVE = {"EyeL": "Two eyes", "EyeR": "Two eyes", "Nose": "a nose", "Mouth": "a mouth"}
for name, (part, size) in parts.items():
    _, (ox, oz) = FACE_PARTS[name]
    f0 = F(tl.word(7, PART_ARRIVE[name])) + (3 if name == "EyeR" else 0)
    keyframe(part, "location", f0, tuple(part.location))
    keyframe(part, "scale", f0, (size, size, size))
    keyframe(part, "location", f0 + 14, (FACE_C.x + ox, -0.01, FACE_C.z + oz))
    keyframe(part, "scale", f0 + 14, (1, 1, 1))

BAR_Z, BAR_W = -2.05, 4.0
score = create_empty("Score", (0, 0, BAR_Z))
create_polyline("Score_Frame", [rounded_rect_points(BAR_W + 0.1, 0.36, 0.1)], M.hardware, 0.018, parent=score)
score_tag = create_text("Score_Tag", "face score", (-BAR_W / 2, -0.02, 0.32), 0.2, M.caption, score,
                        align_x="LEFT", align_y="BOTTOM_BASELINE")
pop_in(score, F(t7 + 0.5), 1.0, duration=10)
fill = create_rect("Score_Fill", 0.01, 0.24, M.pixel_bright, (-BAR_W / 2, -0.01, 0), score)
keyframe(fill, "scale", 1, (0.001, 1, 0.24))
steps = [(tl.word(7, "Two eyes") + 0.4, 0.35), (tl.word(7, "a nose") + 0.4, 0.55),
         (tl.word(7, "a mouth") + 0.4, 0.75), (tl.word(7, "right spots"), 0.9), (tl.word(7, "Face:"), 0.98)]
for k, (t_step, share) in enumerate(steps):
    w = BAR_W * share
    move_to(fill, "scale", F(t_step), F(t_step) + 8, (w, 1, 0.24))
    move_to(fill, "location", F(t_step), F(t_step) + 8, (-BAR_W / 2 + w / 2, -0.01, 0))
    t_next = steps[k + 1][0] if k + 1 < len(steps) else tl.start(8) - 0.1
    value_text = create_text(f"Score_{k}", f"{round(share * 100)}%", (BAR_W / 2 + 0.25, -0.02, -0.11), 0.3,
                             M.text_white, score, align_x="LEFT", align_y="BOTTOM_BASELINE")
    visible_between(value_text, F(t_step) + 4, F(t_next) + 4)

t_face = tl.word(7, "Face:")
phone2, box2, tag2 = build_phone("Phone", tuple(FACE_C))
hidden_until(phone2, F(t_face - 0.2))
pop_in(phone2, F(t_face - 0.2), 1.0, duration=10)
lock_on(box2, tag2, F(t_face) + 4)
pulse(head, F(t_face), 1.06, 12)

# =============================================================================
# Beat 8: recap strip, title card, collapse into a point of light
# =============================================================================
t8 = tl.start(8)
pop_out(score, F(t8 - 0.1), 8)
RECAP_Z = -2.35
recap = [create_rect("Recap_Edge", 0.05, 0.6, M.line, (-3.3, 0, RECAP_Z)),
         create_polyline("Recap_Corner", [[(-0.25, 0.3), (-0.25, -0.25), (0.3, -0.25)]], M.line, 0.03,
                         (-1.1, 0, RECAP_Z)),
         create_polyline("Recap_Eye", FACE_PARTS["EyeL"][0], M.line, 0.02, (1.1, 0, RECAP_Z)),
         create_polyline("Recap_Face", [[(x * 0.22, z * 0.22) for x, z in s] for s in FACE_STROKES], M.line,
                         0.02, (3.3, 0, RECAP_Z))]
recap_sizes = [(0.05, 1, 0.6), (1, 1, 1), (1.4, 1.4, 1.4), (1, 1, 1)]
arrows = [create_text(f"Recap_Arrow_{k}", "→", (x, -0.02, RECAP_Z), 0.32, M.caption)
          for k, x in enumerate((-2.2, 0, 2.2))]
recap_times = [tl.word(8, "edges"), tl.word(8, "stacked"), tl.word(8, "smartly"), tl.word(8, "layer by layer")]
for k, (obj, size, t_obj) in enumerate(zip(recap, recap_sizes, recap_times)):
    pop_in(obj, F(t_obj), size, duration=8)
    if k:
        pop_in(arrows[k - 1], F(t_obj) - 3, 1.0, duration=6)
for k, (obj, size) in enumerate(zip(recap, recap_sizes)):
    f = F(tl.word(8, "layer by layer")) + 8 + k * 4
    keyframe(obj, "scale", f, size)
    keyframe(obj, "scale", f + 5, tuple(s * 1.3 for s in size))
    keyframe(obj, "scale", f + 10, size)

t_title = tl.word(8, "AI/ML")
for obj, size in zip(recap + arrows, recap_sizes + [(1, 1, 1)] * 3):
    keyframe(obj, "scale", F(t_title - 0.4), size)
    keyframe(obj, "scale", F(t_title - 0.4) + 6, (0, 0, 0))

TITLE_TOP, TITLE_SCALE = Vector((0, 0, 0.78)), 0.55
face_pieces = [(phone2, Vector(FACE_C), 1.0), (head, Vector(FACE_C), 1.0)]
for name, (part, _) in parts.items():
    _, (ox, oz) = FACE_PARTS[name]
    face_pieces.append((part, Vector((FACE_C.x + ox, -0.01, FACE_C.z + oz)), 1.0))
for obj, home, size in face_pieces:                      # the whole phone rises above the title
    target = TITLE_TOP + (home - FACE_C) * TITLE_SCALE
    move_to(obj, "location", F(t_title - 0.3), F(t_title + 0.4), tuple(target))
    move_to(obj, "scale", F(t_title - 0.3), F(t_title + 0.4), (size * TITLE_SCALE,) * 3)

TITLE_BASELINE, TITLE_SIZE = -1.55, 0.8
letters, cursor = [], 0.0
for ch in "AI/ML Explainer":
    if ch == " ":
        cursor += TITLE_SIZE * 0.28
        continue
    letter = create_text(f"Title_{len(letters)}", ch, (0, 0, TITLE_BASELINE), TITLE_SIZE, M.title,
                         align_y="BOTTOM_BASELINE")
    letter.data.extrude = 0.04
    width = max(measure(letter).x, TITLE_SIZE * 0.18)
    letter["center_x"] = cursor + width / 2
    cursor += width + TITLE_SIZE * 0.05
    letters.append(letter)
for i, letter in enumerate(letters):
    letter.location.x = letter["center_x"] - cursor / 2
    frame = F(t_title) + i * 2
    final = tuple(letter.location)
    keyframe(letter, "location", frame - 1, (final[0], final[1], final[2] - 0.5))
    keyframe(letter, "location", frame + 9, final)
    pop_in(letter, frame, 1.0, duration=9)
tagline = create_text("Tagline", "AI, explained visually", (0, 0, TITLE_BASELINE - 0.68), 0.28, M.tagline)
pop_in(tagline, F(t_title + 0.9), 1.0, duration=12)

END_LINE_Z, END_LINE_W = TITLE_BASELINE - 0.22, cursor + 0.3
end_line = create_rect("EndLine", 1, 0.022, M.end_line, (0, 0, END_LINE_Z))
keyframe(end_line, "scale", 1, (0, 1, 0))
keyframe(end_line, "scale", F(t_title + 0.5), (0, 1, 0))
keyframe(end_line, "scale", F(t_title + 0.5) + 1, (0.01, 1, 0.022))
move_to(end_line, "scale", F(t_title + 0.5) + 1, F(t_title + 1.2), (END_LINE_W, 1, 0.022))
glint = create_sphere("EndLine_Glint", 0.05, M.end_dot, (-END_LINE_W / 2, -0.02, END_LINE_Z))
hidden_until(glint, F(t_title + 1.3) + 1)
keyframe(glint, "scale", F(t_title + 1.3) + 1, (1, 1, 1))
with interpolation("LINEAR"):
    keyframe(glint, "location", F(t_title + 1.3), (-END_LINE_W / 2, -0.02, END_LINE_Z))
    keyframe(glint, "location", F(t_title + 2.1), (END_LINE_W / 2, -0.02, END_LINE_Z))
keyframe(glint, "scale", F(t_title + 2.1), (1, 1, 1))
keyframe(glint, "scale", F(t_title + 2.1) + 1, (0, 0, 0))
subscribe = create_text("Subscribe", "Subscribe for more 60-second explainers", (0, 0, TITLE_BASELINE - 1.2),
                        0.2, M.caption)
pop_in(subscribe, F(t_title + 1.5), 1.0, duration=12)

COLLAPSE, POINT = F(59.0), (0, -0.05, -0.55)            # last frame is black like frame 1: loops
for i, obj in enumerate(letters + [tagline, subscribe]):
    frame = COLLAPSE + i % 5
    keyframe(obj, "location", frame, tuple(obj.location))
    keyframe(obj, "scale", frame, (1, 1, 1))
    keyframe(obj, "location", END - 8, POINT)
    keyframe(obj, "scale", END - 8, (0, 0, 0))
move_to(end_line, "scale", COLLAPSE, END - 10, (0, 1, 0.022))
for obj, home, size in face_pieces:                      # explicit values: measure() re-evaluated obj.scale
    keyframe(obj, "location", COLLAPSE, tuple(TITLE_TOP + (home - FACE_C) * TITLE_SCALE))
    keyframe(obj, "scale", COLLAPSE, (size * TITLE_SCALE,) * 3)
    keyframe(obj, "location", END - 8, POINT)
    keyframe(obj, "scale", END - 8, (0, 0, 0))
end_point = create_sphere("EndPoint", 0.06, M.end_dot, POINT)
keyframe(end_point, "scale", 1, (0, 0, 0))
keyframe(end_point, "scale", END - 11, (0, 0, 0))
keyframe(end_point, "scale", END - 7, (1.6, 1.6, 1.6))
keyframe(end_point, "scale", END - 1, (0, 0, 0))

# =============================================================================
# Camera, labels, stars, markers
# =============================================================================
rig = CameraRig(scene, lens=50)
SHOTS = [  # (seconds, look_at, distance, orbit (x, z), leave room for a label)
    (0.0,                   (-1.5, 0, 0),     12.0, (1.4, 0.5), True),     # Part 1's edge image
    (t_but,                 (0, 0, 0),        14.4, (0.6, 0.2), True),     # edges vs. a face
    (t_you - 0.2,           (0.4, 0, 0),      14.0, (0.2, 0.1), True),
    (tl.end(1) + 0.35,      (3.0, 0, 0.2),    4.2,  (0.0, 0.0), True),     # dive into the phone
    (t2 - 0.05,             (3.0, 0, 0.2),    4.0,  (0.0, 0.0), True),
    (t2,                    (0, 0, -0.55),    14.4, (-0.8, 0.4), True),    # the deck of filters
    (t_vertical,            (0, 0, -0.6),     15.2, (0.4, 0.2), True),
    (tl.end(2),             (0, 0, -0.6),     14.9, (0.0, 0.0), True),
    (t3 + 0.2,              (0, 0, 0.3),      10.0, (0.6, 0.3), True),     # ReLU close-up
    (tl.end(3),             (0, 0, 0.3),      9.6,  (-0.3, 0.1), True),
    (t4 + 0.2,              (0.2, 0, -0.45),  13.2, (-0.5, 0.2), True),    # max pooling
    (tl.end(4),             (0.2, 0, -0.45),  12.8, (0.4, 0.0), True),
    (t5 + 0.2,              (-0.6, 0, -0.1),  15.2, (0.6, 0.3), True),     # layer 1 -> layer 2
    (tl.end(5),             (-0.6, 0, -0.1),  14.6, (-0.2, 0.1), True),
    (t6 + 0.5,              (-0.1, 0, -0.1),  15.9, (0.3, 0.2), True),     # layer 3
    (tl.end(6),             (-0.1, 0, -0.1),  15.6, (0.0, 0.0), True),
    (t7 + 0.4,              (0, 0, -0.4),     13.9, (0.6, 0.2), True),     # clues -> face
    (tl.end(7),             (0, 0, -0.4),     13.6, (0.0, 0.0), True),
    (t8 + 0.4,              (0, 0, -0.3),     12.8, (0.3, 0.1), False),    # recap strip
    (t_title - 0.3,         (0, 0, -0.3),     12.8, (0.0, 0.0), False),
    (t_title + 0.6,         (0, 0, -0.55),    13.3, (0.0, 0.0), False),    # title card, slow push-in
    (59.0,                  (0, 0, -0.55),    12.8, (0.0, 0.0), False),
    (tl.seconds,            (0, 0, -0.55),    11.6, (0.0, 0.0), False),
]
for seconds, look_at, distance, orbit, label_space in SHOTS:
    rig.shot(min(F(seconds), END), look_at, distance, orbit, label_space)

LABELS = [  # (text, seconds in, seconds out)
    ("Part 2: edges → face",   0.5,                tl.end(1) + 0.1),
    ("Many filters",           t2 + 0.3,           tl.end(2) + 0.2),
    ("ReLU: keep the strong",  t3 + 0.3,           tl.end(3) + 0.2),
    ("Max pooling",            t4 + 0.3,           tl.end(4) + 0.2),
    ("Layer 2: shapes",        t5 + 0.3,           tl.end(5) + 0.2),
    ("Layer 3: face parts",    t6 + 0.2,           tl.end(6) + 0.2),
    ("Clues → decision",       t7 + 0.3,           t_face - 0.15),
]
for text, t_in, t_out in LABELS:
    rig.label(text, F(t_in), F(t_out), M.label, M.underline)

add_starfield(END, M.star, count=26, radius=(0.025, 0.05))
add_beat_markers(scene, tl, extra=[("easter egg", EGG_FRAME)])
scene.frame_set(1)
print(f"Episode 02 built: {END} frames, beats at {[F(b.start) for b in tl.beats.values()]}, "
      f"easter egg at frame {EGG_FRAME}")
