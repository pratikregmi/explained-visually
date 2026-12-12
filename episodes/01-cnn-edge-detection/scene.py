"""
Episode 01: How your phone finds faces (CNN edge detection), 60 s
====================================================================
Every cue is timed from voiceover/timings.json (``explainer voice 01``), so the
picture always shows what the narrator is saying.

    explainer stills 01        review PNGs at each beat's midpoint
    explainer render 01        full MP4 with the voice-over

STORY (beats from script.md)
  1  A phone spots a face (detection box locks on); we dive into the photo and
     the face squashes into one vertical edge line.
  2  The edge splits a 6x6 image: dark pixels are 0, bright pixels are 1.
  3  A magenta 3x3 filter with weights -1 0 +1 appears and lands on the image.
  4  Close-up: nine "weight x pixel" products fly together into a 3.
  5  The filter slides, the 4x4 feature map fills cell by cell (0 3 3 0) and
     its bright stripe lines up with the edge: "edge found!".
  6  Inside the phone's AI chip: feature map -> corners/curves -> eye/nose -> face.
  7  The filter's numbers flicker as training images stream past (easter egg).
  8  Back to the phone: the face is found again; title card with a light sweep and a
     subscribe line; everything collapses into one point of light, then black.

EASTER EGG: 4 frames in beat 7, a pixel-art cat whose feature map reads "HI".
"""

import math
import os
import random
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

random.seed(11)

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
    """Materials used in this episode.

    Clean look (Standard view transform, bloom threshold 1.0): panels, cells and text stay at
    strength <= 1 so they keep their exact colour and stay sharp; only lines, accents and the
    edge go above 1, so only they get a soft halo.
    """
    line = emission_material("Line", palette.CYAN, 1.8)
    line_dim = emission_material("LineDim", palette.CYAN, 0.75)
    edge = emission_material("Edge", palette.WHITE, 2.5, brightness_from_object_color=True)
    pixel_dark = emission_material("PixelDark", palette.NAVY, 1.5)
    pixel_bright = emission_material("PixelBright", palette.CYAN, 0.85)
    screen = emission_material("Screen", (0.01, 0.02, 0.05, 1), 1.0)
    text_white = emission_material("TextWhite", palette.WHITE, 0.95)
    text_ink = emission_material("TextInk", palette.INK, 1)
    filter_frame = emission_material("FilterFrame", palette.MAGENTA, 1.5)
    weight_neg = emission_material("WeightNeg", palette.MAGENTA, 1.0)
    weight_zero = emission_material("WeightZero", palette.SOFT_GREY, 1.0)
    weight_pos = emission_material("WeightPos", palette.CYAN, 1.0)
    tint_neg = emission_material("TintNeg", palette.MAGENTA, 0.16)
    tint_pos = emission_material("TintPos", palette.CYAN, 0.16)
    accent = emission_material("Accent", palette.MAGENTA, 1.6)
    accent_text = emission_material("AccentText", palette.MAGENTA, 1.0)
    caption = emission_material("Caption", palette.SOFT_GREY, 0.9)
    sum_text = emission_material("SumText", palette.WHITE, 1.2)
    label = emission_material("Label", palette.WHITE, 0.95)
    underline = emission_material("Underline", palette.MAGENTA, 1.4)
    hardware = emission_material("Hardware", palette.STEEL, 0.9)
    pulse_dot = emission_material("PulseDot", palette.MAGENTA, 6)
    title = emission_material("Title", palette.WHITE, 1.0)
    tagline = emission_material("Tagline", palette.CYAN, 1.0)
    end_line = emission_material("EndLine", palette.CYAN, 2.2)
    end_dot = emission_material("EndDot", palette.WHITE, 8)
    star = emission_material("Star", palette.STAR, 0.45)
    thumb = emission_material("Thumb", (0.85, 0.92, 1, 1), 0.8)
    egg = emission_material("Egg", palette.MAGENTA, 1.0)


WEIGHT_MATERIAL = {-1: M.weight_neg, 0: M.weight_zero, 1: M.weight_pos}
WEIGHT_TEXT = {-1: "-1", 0: "0", 1: "+1"}

# =============================================================================
# Layout: the worked example
# =============================================================================
PITCH, CELL = 0.6, 0.54
IMAGE = [[0, 0, 0, 1, 1, 1] for _ in range(6)]          # dark left half, bright right half
WEIGHTS = [-1, 0, 1]                                    # vertical-edge filter, same in each row
FEATURE_MAP = [[sum(WEIGHTS[j] * IMAGE[r + i][c + j] for i in range(3) for j in range(3))
                for c in range(4)] for r in range(4)]   # rows of 0 3 3 0
INPUT_CENTER, OUTPUT_CENTER = Vector((-2.4, 0, 0)), Vector((2.6, 0, 0))

FACE_STROKES = [ellipse_points(0, 0, 1.15, 1.45),       # head, 2.9 tall
                ellipse_points(-0.45, 0.35, 0.22, 0.13, 24),
                ellipse_points(0.45, 0.35, 0.22, 0.13, 24),
                [(0.0, 0.2), (-0.14, -0.28), (0.1, -0.32)],
                arc_points(0, -0.35, 0.55, 200, 340)]


def input_cell_xz(r, c):
    return (c - 2.5) * PITCH, (2.5 - r) * PITCH


def output_cell_xz(r, c):
    return (c - 1.5) * PITCH, (1.5 - r) * PITCH


def filter_position(r, c):
    """World centre of the filter when it computes output cell (r, c)."""
    x, z = input_cell_xz(r + 1, c + 1)
    return Vector((INPUT_CENTER.x + x, -0.04, INPUT_CENTER.z + z))


def output_cell_world(r, c):
    x, z = output_cell_xz(r, c)
    return Vector((OUTPUT_CENTER.x + x, -0.05, OUTPUT_CENTER.z + z))


# =============================================================================
# Builders
# =============================================================================
def build_phone():
    """Phone with a screen, lens, button and a face-detection box (child objects)."""
    phone = create_empty("Phone", INPUT_CENTER)
    create_polyline("Phone_Body", [rounded_rect_points(1.8, 3.5, 0.25)], M.line_dim, 0.03, parent=phone)
    create_rect("Phone_Screen", 1.6, 3.1, M.screen, (0, 0.04, 0), phone)
    create_polyline("Phone_Lens", [ellipse_points(0, 1.64, 0.05, 0.05, 16)], M.line_dim, 0.015, parent=phone)
    create_rect("Phone_Button", 0.04, 0.5, M.line_dim, (0.93, 0, 0.6), phone)
    box = create_polyline("Phone_FaceBox", corner_brackets(1.45, 1.8, 0.28), M.accent, 0.025, parent=phone)
    tag = create_text("Phone_FaceTag", "FACE 98%", (0, -0.02, 1.1), 0.16, M.accent_text, phone)
    return phone, box, tag


def lock_on(box, tag, frame):
    """Detection box snaps onto the face, then its tag appears."""
    trace_stroke(box, frame, frame + 8)
    keyframe(box, "scale", frame, (1.35, 1.35, 1.35))
    keyframe(box, "scale", frame + 10, (1, 1, 1))
    pop_in(tag, frame + 8, 1.0, duration=8)


def build_filter():
    """Magenta 3x3 frame with weight labels and column tints (children of an empty)."""
    flt = create_empty("Filter", tuple(OUTPUT_CENTER + Vector((0, -0.04, 0))))
    for i in range(4):
        offset = (i - 1.5) * PITCH
        create_rect(f"Filter_V{i}", 0.05, 3 * PITCH + 0.05, M.filter_frame, (offset, 0, 0), flt)
        create_rect(f"Filter_H{i}", 3 * PITCH + 0.05, 0.05, M.filter_frame, (0, 0, offset), flt)
    weights, tints = {}, {}
    for i in range(3):
        for j in range(3):
            pos = ((j - 1) * PITCH, -0.01, (1 - i) * PITCH)
            weights[i, j] = create_text(f"Weight_{i}{j}", WEIGHT_TEXT[WEIGHTS[j]], pos, 0.3,
                                        WEIGHT_MATERIAL[WEIGHTS[j]], flt)
            if WEIGHTS[j]:
                tints[i, j] = create_rect(f"Tint_{i}{j}", CELL, CELL, M.tint_neg if WEIGHTS[j] < 0 else M.tint_pos,
                                          (pos[0], 0.01, pos[2]), flt)
                keyframe(tints[i, j], "scale", 1, (0, 0, 0))
    return flt, weights, tints


# =============================================================================
# Beat 1: a phone spots a face -> the face becomes an edge
# =============================================================================
input_grid = create_empty("InputImage", INPUT_CENTER)
phone, face_box, face_tag = build_phone()
face = create_polyline("Face", FACE_STROKES, M.line, 0.035, location=tuple(INPUT_CENTER))

t_spots, t_spoiler, t_finding = tl.word(1, "spot"), tl.word(1, "secret"), tl.word(1, "edges")
pop_in(phone, F(0.1), 1.0, duration=12)
keyframe(phone, "rotation_euler", 1, (0, 0, math.radians(-24)))       # 3D turn toward camera
keyframe(phone, "rotation_euler", F(2.4), (0, 0, 0))
keyframe(face, "scale", 1, (0.5, 0.5, 0.5))
keyframe(face, "rotation_euler", 1, (0, 0, math.radians(-24)))
keyframe(face, "rotation_euler", F(2.4), (0, 0, 0))
trace_stroke(face, F(0.35), F(t_spots))
keyframe(face_box.data, "bevel_factor_end", 1, 0.0)
keyframe(face_tag, "scale", 1, (0, 0, 0))
lock_on(face_box, face_tag, F(t_spots))

pop_out(phone, F(t_spoiler), 8)                                       # dive into the photo
move_to(face, "scale", F(t_spoiler), F(t_spoiler + 0.6), (1, 1, 1))
keyframe(face, "scale", F(t_finding), (1, 1, 1))
keyframe(face, "scale", F(t_finding + 0.55), (0.03, 1, 3.6 / 2.9))   # squash into a vertical line
keyframe(face, "scale", F(t_finding + 0.55) + 1, (0, 0, 0))

edge_line = create_rect("EdgeLine", 0.055, 3.6, M.edge, (0, -0.015, 0), input_grid)
edge_line.color = (0.6, 0, 0, 1)
keyframe(edge_line, "color", 1, (0.6, 0, 0, 1))
keyframe(edge_line, "scale", F(t_finding + 0.25), (0.055, 1, 0))
keyframe(edge_line, "scale", F(t_finding + 0.55), (0.055, 1, 3.6))

# =============================================================================
# Beat 2: an image is a grid of numbers
# =============================================================================
pixel_numbers = {}
t_dark, t_bright = tl.word(2, "Dark pixels"), tl.word(2, "Bright pixels")
for r in range(6):
    for c in range(6):
        x, z = input_cell_xz(r, c)
        bright = IMAGE[r][c]
        cell = create_rect(f"Pixel_{r}{c}", CELL, CELL, M.pixel_bright if bright else M.pixel_dark, (x, 0, z), input_grid)
        distance_from_edge = abs(c - 2.5) - 0.5
        pop_in(cell, F(tl.start(2) + 0.05 + distance_from_edge * 0.25 + r * 0.03), (CELL, 1, CELL), duration=8)
        number = create_text(f"PixelValue_{r}{c}", str(bright), (x, -0.02, z), 0.3,
                             M.text_ink if bright else M.text_white, input_grid)
        pop_in(number, F((t_bright if bright else t_dark) + (r * 3 + c % 3) * 0.035), 1.0, duration=7)
        pixel_numbers[r, c] = number

# callout: one pixel, highlighted with a magenta square and a tag
t_grid = tl.word(2, "grid of numbers")
x, z = input_cell_xz(0, 5)
pixel_ring = create_polyline("PixelCallout", [rounded_rect_points(CELL + 0.1, CELL + 0.1, 0.06)],
                             M.accent, 0.02, location=(x, -0.03, z), parent=input_grid)
keyframe(pixel_ring.data, "bevel_factor_end", 1, 0.0)
trace_stroke(pixel_ring, F(t_grid), F(t_grid) + 10)
pixel_tag = create_text("PixelCalloutTag", "1 pixel", (x + 0.48, -0.03, z - 0.07), 0.2, M.accent_text,
                        input_grid, align_x="LEFT", align_y="BOTTOM_BASELINE")
pop_in(pixel_tag, F(t_grid) + 6, 1.0, duration=8)
pop_out(pixel_ring, F(tl.end(2)), 6)
pop_out(pixel_tag, F(tl.end(2)), 6)

# =============================================================================
# Beat 3: the 3x3 filter
# =============================================================================
flt, weight_labels, column_tints = build_filter()
t_filter = tl.word(3, "three-by-three")
pop_in(flt, F(t_filter), 1.0, duration=12)
for (i, j), tint in column_tints.items():
    t_column = tl.word(3, "minus one" if WEIGHTS[j] < 0 else "plus one")
    pop_in(tint, F(t_column) + i * 2, (CELL, 1, CELL), duration=8)
for i in range(3):
    pulse(weight_labels[i, 0], F(tl.word(3, "minus one")) + i * 2, 1.45, 14)
    pulse(weight_labels[i, 2], F(tl.word(3, "plus one")) + i * 2, 1.45, 14)

t_land_from, t_land_to = tl.end(3) - 0.25, tl.end(3) + 0.4          # filter flies onto the image
for obj in list(weight_labels.values()) + list(column_tints.values()):
    pop_out(obj, F(t_land_from) - 4, 6)
move_to(flt, "location", F(t_land_from), F(t_land_to), tuple(filter_position(0, 0)))


def slide_filter(r, c, t_arrive, travel=0.25):
    move_to(flt, "location", F(t_arrive - travel), F(t_arrive), tuple(filter_position(r, c)))


# =============================================================================
# Beat 4: multiply and sum (close-up)
# =============================================================================
feature_map = create_empty("FeatureMap", tuple(OUTPUT_CENTER))
lit_cells = []
for r in range(4):
    for c in range(4):
        x, z = output_cell_xz(r, c)
        pop_in(create_rect(f"MapCell_{r}{c}", CELL, CELL, M.pixel_dark, (x, 0, z), feature_map),
               F(tl.start(4)) + r * 4 + c, (CELL, 1, CELL), duration=8)


def fill_map_cell(r, c, t):
    """Write the filter's result into the feature map (bright cyan for 3)."""
    x, z = output_cell_xz(r, c)
    value = FEATURE_MAP[r][c]
    if value:
        lit = create_rect(f"MapLit_{r}{c}", CELL, CELL, M.pixel_bright, (x, -0.01, z), feature_map)
        pop_in(lit, F(t), (CELL, 1, CELL), duration=6)
        lit_cells.append(lit)
    number = create_text(f"MapValue_{r}{c}", str(value), (x, -0.02, z), 0.3,
                         M.text_ink if value else M.text_white, feature_map)
    pop_in(number, F(t), 1.0, duration=8)


fill_map_cell(0, 0, tl.start(4) + 0.45)                 # first stop: flat area -> 0
slide_filter(0, 1, tl.start(4) + 1.0, 0.35)             # next stop straddles the edge

t_multiply, t_add, t_one = tl.word(4, "multiply"), tl.word(4, "add them"), tl.word(4, "One number")
SUM_POSITION = Vector((0.2, -0.05, 1.3))
for i in range(3):
    for j in range(3):
        k = i * 3 + j
        r, c = i, j + 1                                  # pixel under this filter cell
        pixel = pixel_numbers[r, c]
        pop_out(pixel, F(t_multiply) + k * 2, 4)
        home = filter_position(0, 1) + Vector(((j - 1) * PITCH, -0.03, (1 - i) * PITCH))
        product = create_text(f"Product_{k}", f"{WEIGHT_TEXT[WEIGHTS[j]]}×{IMAGE[r][c]}", tuple(home),
                              0.18, M.text_ink if IMAGE[r][c] else WEIGHT_MATERIAL[WEIGHTS[j]])
        pop_in(product, F(t_multiply) + k * 2 + 2, 1.0, duration=8)
        f0 = F(t_add) + k                                # all nine fly into the sum
        keyframe(product, "location", f0, tuple(home))
        keyframe(product, "scale", f0, (1, 1, 1))
        keyframe(product, "location", f0 + 12, tuple(SUM_POSITION))
        keyframe(product, "scale", f0 + 12, (0.4, 0.4, 0.4))
        keyframe(product, "scale", f0 + 13, (0, 0, 0))
        pop_in(pixel, f0 + 16, 1.0, duration=6)

sum_value = create_text("SumValue", "3", tuple(SUM_POSITION), 0.75, M.sum_text)
sum_caption = create_text("SumCaption", "sum", tuple(SUM_POSITION + Vector((0, 0, 0.62))), 0.2, M.caption)
pop_in(sum_value, F(t_one) - 3, 1.0, duration=10)
pop_in(sum_caption, F(t_one), 1.0, duration=8)
t_fly_from, t_fly_to = tl.end(4) - 0.2, tl.end(4) + 0.45
pop_out(sum_caption, F(t_fly_from), 5)
move_to(sum_value, "location", F(t_fly_from), F(t_fly_to), tuple(output_cell_world(0, 1)))
move_to(sum_value, "scale", F(t_fly_from), F(t_fly_to), (0.4, 0.4, 0.4))
keyframe(sum_value, "scale", F(t_fly_to) + 1, (0, 0, 0))
fill_map_cell(0, 1, t_fly_to)

# =============================================================================
# Beat 5: the feature map fills in, cell by cell
# =============================================================================
stops = [(0, 2, tl.start(5) + 0.15, 0.3),
         (0, 3, tl.word(5, "give zero"), 0.35),
         (1, 0, tl.word(5, "where dark") - 0.25, 0.4),
         (1, 1, tl.word(5, "jumps"), 0.35)]
remaining = [(r, c) for r in range(4) for c in range(4)][6:]
t_a, t_b = tl.word(5, "Slide it") + 0.1, tl.word(5, "right where") + 0.25
for k, (r, c) in enumerate(remaining):
    stops.append((r, c, t_a + (t_b - t_a) * k / (len(remaining) - 1), 0.18))
for r, c, t, travel in stops:
    slide_filter(r, c, t, travel)
    fill_map_cell(r, c, t)

t_edge = tl.word(5, "edge is")
flash(edge_line, F(t_edge), peak=1.6, rest=0.6, rise=3, fall=18)
for k, lit in enumerate(lit_cells):
    pulse(lit, F(t_edge) + (k % 4), 1.12, 14)
found_tag = create_text("EdgeFoundTag", "edge found!", (0, -0.03, -1.62), 0.24, M.accent_text, feature_map,
                        align_y="BOTTOM_BASELINE")
pop_in(found_tag, F(t_edge), 1.0, duration=10)

# =============================================================================
# Beat 6: inside the phone's AI chip, layers build shapes
# =============================================================================
t6 = tl.start(6)
pop_out(input_grid, F(t6 - 0.15), 12)
pop_out(flt, F(t6 - 0.15), 10)
pop_out(found_tag, F(t6 - 0.15), 6)
PANEL_X, PANEL = [-4.5, -1.5, 1.5, 4.5], 2.2
move_to(feature_map, "location", F(t6), F(t6 + 0.9), (PANEL_X[0], 0, 0))
move_to(feature_map, "scale", F(t6), F(t6 + 0.9), (0.7, 0.7, 0.7))

chip = create_empty("Chip", (0, 0.05, 0))
chip_outline = create_polyline("Chip_Outline", [rounded_rect_points(12.6, 3.0, 0.3)], M.hardware, 0.035, parent=chip)
keyframe(chip_outline.data, "bevel_factor_end", 1, 0.0)
trace_stroke(chip_outline, F(t6 + 0.1), F(t6 + 1.0))
chip_parts = [chip_outline]
for side in (-1, 1):                                        # contact pins along top and bottom
    for k in range(21):
        x = -5.8 + k * 0.58
        pin = create_rect(f"Chip_Pin_{side}_{k}", 0.12, 0.22, M.hardware, (x, 0, side * 1.61), chip)
        pop_in(pin, F(t6 + 0.3) + k, (0.12, 1, 0.22), duration=6)
        chip_parts.append(pin)
chip_tag = create_text("Chip_Tag", "phone's AI chip", (-5.2, -0.02, -1.36), 0.2, M.caption, chip,
                       align_x="LEFT", align_y="BOTTOM_BASELINE")
pop_in(chip_tag, F(t6 + 0.8), 1.0, duration=8)
chip_parts.append(chip_tag)

LAYER_ICONS = [
    None,                                                          # layer 1 is the feature map itself
    [[(-0.75, 0.75), (-0.75, 0.05), (-0.05, 0.05)], arc_points(0.8, -0.8, 0.9, 90, 180)],   # corner + curve
    [arc_points(0, 0.05, 0.62, 40, 140), arc_points(0, 0.75, 0.62, 220, 320),               # eye + nose
     ellipse_points(0, 0.4, 0.1, 0.1, 16), [(0.05, 0.0), (-0.18, -0.55), (0.15, -0.6)]],
    [[(x * 0.55, z * 0.55) for x, z in stroke] for stroke in FACE_STROKES],                 # face
]
layer_times = [t6 + 0.45, tl.word(6, "corners"), tl.word(6, "eyes"), tl.word(6, "Faces")]
layer_parts = []
for p, (px, t_layer) in enumerate(zip(PANEL_X, layer_times)):
    panel = create_empty(f"Layer_{p}", (px, 0.02, 0))
    for sign in (-1, 1):
        create_rect(f"Layer_{p}_V{sign}", 0.04, PANEL, M.hardware, (sign * PANEL / 2, 0, 0), panel)
        create_rect(f"Layer_{p}_H{sign}", PANEL + 0.04, 0.04, M.hardware, (0, 0, sign * PANEL / 2), panel)
    pop_in(panel, F(t_layer), 1.0, duration=10)
    layer_parts.append(panel)
    if LAYER_ICONS[p]:
        icon = create_polyline(f"Layer_{p}_Icon", LAYER_ICONS[p], M.line, 0.035, location=(px, -0.02, 0))
        keyframe(icon.data, "bevel_factor_end", 1, 0.0)
        trace_stroke(icon, F(t_layer + 0.1), F(t_layer + 1.0))
        layer_parts.append(icon)
    if p:                                                          # signal hops to the next layer
        x0, x1 = PANEL_X[p - 1] + PANEL / 2 + 0.1, px - PANEL / 2 - 0.1
        link = create_rect(f"Layer_{p}_Link", x1 - x0, 0.04, M.hardware, ((x0 + x1) / 2, 0.02, 0))
        pop_in(link, F(t_layer - 0.45), (x1 - x0, 1, 0.04), duration=6)
        layer_parts.append(link)
        dot = create_sphere(f"Layer_{p}_Signal", 0.07, M.pulse_dot, (x0, -0.05, 0))
        keyframe(dot, "scale", F(t_layer - 0.35) - 1, (0, 0, 0))
        keyframe(dot, "scale", F(t_layer - 0.35), (1, 1, 1))
        keyframe(dot, "location", F(t_layer - 0.35), (x0, -0.05, 0))
        keyframe(dot, "location", F(t_layer), (x1, -0.05, 0))
        keyframe(dot, "scale", F(t_layer), (1, 1, 1))
        keyframe(dot, "scale", F(t_layer) + 1, (0, 0, 0))

# =============================================================================
# Beat 7: nobody programs the filters, they are learned from examples
# =============================================================================
t7 = tl.start(7)
for obj in layer_parts + [chip, feature_map]:
    pop_out(obj, F(t7 - 0.25), 8)

FILTER_CENTER = Vector((0, -0.04, 0.35))
keyframe(flt, "location", F(t7) - 2, tuple(flt.location))           # hidden: jump to centre
keyframe(flt, "location", F(t7) - 1, tuple(FILTER_CENTER))
pop_in(flt, F(t7 + 0.1), 1.35, duration=12)
for label in weight_labels.values():
    pop_in(label, F(t7 + 0.1), 1.0, duration=8)

# weights flicker through random values, then settle back on -1 0 +1
flicker_from, flicker_to = F(t7 + 0.6), F(tl.word(7, "examples", at_end=True) + 0.1)
flicker_frames = list(range(flicker_from, flicker_to, 3))
VARIANTS = 4
with interpolation("CONSTANT"):
    for (i, j), label in weight_labels.items():
        keyframe(label, "scale", flicker_from - 1, (1, 1, 1))
        keyframe(label, "scale", flicker_from, (0, 0, 0))
        keyframe(label, "scale", flicker_to, (1, 1, 1))
        variants = []
        for v in range(VARIANTS):
            value = random.choice([-1, 1]) * random.randint(1, 12) / 10
            body = ("-" if value < 0 else "") + (f"{abs(value):.1f}".lstrip("0") if abs(value) < 1 else f"{abs(value):.1f}")
            variant = create_text(f"WeightVariant_{i}{j}_{v}", body, ((j - 1) * PITCH, -0.01, (1 - i) * PITCH),
                                  0.22, M.weight_pos if value > 0 else M.weight_neg, flt)
            keyframe(variant, "scale", 1, (0, 0, 0))
            variants.append(variant)
        offset = random.randint(0, VARIANTS - 1)
        for step, frame in enumerate(flicker_frames):
            current = variants[(step + offset) % VARIANTS]
            if step:
                keyframe(variants[(step - 1 + offset) % VARIANTS], "scale", frame, (0, 0, 0))
            keyframe(current, "scale", frame, (1, 1, 1))
        keyframe(variants[(len(flicker_frames) - 1 + offset) % VARIANTS], "scale", flicker_to, (0, 0, 0))

TRAINING_IMAGES = [
    ["..##..", "..##..", "..##..", "..##..", "..##..", "..##.."],
    ["......", ".#..#.", "......", "#....#", ".####.", "......"],
    ["#.....", ".#....", "..#...", "...#..", "....#.", ".....#"],
    [".####.", "#....#", "#....#", "#....#", "#....#", ".####."],
    ["......", "......", "######", "######", "......", "......"],
    None,                                                       # easter-egg slot
    ["######", "#.....", "#.....", "#.....", "#.....", "#....."],
    ["......", "..##..", ".####.", "######", "......", "......"],
    ["#....#", ".#..#.", "..##..", "..##..", ".#..#.", "#....#"],
    ["#.#.#.", ".#.#.#", "#.#.#.", ".#.#.#", "#.#.#.", ".#.#.#"],
]
CAT = ["#......#", "##....##", "########", "#.####.#", "########", "###..###", ".######.", "..####.."]
HI = ["#.#.###", "#.#..#.", "###..#.", "#.#..#.", "#.#.###"]
STREAM_Z = -1.85
stream = create_empty("TrainingStream", (0, 0.05, STREAM_Z))
slot_x, x = [], 0.0
for k, pattern in enumerate(TRAINING_IMAGES):
    slot_x.append(x)
    wide = pattern is None or (k + 1 < len(TRAINING_IMAGES) and TRAINING_IMAGES[k + 1] is None)
    x += 1.9 if wide else 1.3
for k, pattern in enumerate(TRAINING_IMAGES):
    if pattern:
        create_pixel_grid(f"Example_{k}", pattern, 0.13, M.thumb, M.pixel_dark, (slot_x[k], 0, 0), stream)
egg_cat = create_pixel_grid("EasterEgg_Cat", CAT, 0.09, M.egg, M.pixel_dark, (slot_x[5] - 0.42, 0, 0), stream)
egg_hi = create_pixel_grid("EasterEgg_HI", HI, 0.09, M.pixel_bright, M.pixel_dark, (slot_x[5] + 0.45, 0, 0), stream)

stream_from, stream_to = t7 + 0.2, tl.end(7) + 0.5
x_from, x_to = 5.6, -5.6 - slot_x[-1]
pop_in(stream, F(t7), 1.0, duration=6)
with interpolation("LINEAR"):
    keyframe(stream, "location", F(stream_from), (x_from, 0.05, STREAM_Z))
    keyframe(stream, "location", F(stream_to), (x_to, 0.05, STREAM_Z))
t_egg = stream_from + (x_from + slot_x[5] - 1.6) / (x_from - x_to) * (stream_to - stream_from)
EGG_FRAME = F(t_egg)                                    # its slot passes just right of centre
for obj in (egg_cat, egg_hi):
    visible_between(obj, EGG_FRAME, EGG_FRAME + 4)

examples_tag = create_text("ExamplesTag", "training examples", (-4.0, -0.03, STREAM_Z + 0.62), 0.22,
                           M.caption, align_x="LEFT", align_y="BOTTOM_BASELINE")
pop_in(examples_tag, F(t7 + 0.5), 1.0, duration=8)
pop_out(examples_tag, F(tl.end(7)), 6)

# =============================================================================
# Beat 8: back to the phone, title card, collapse to black
# =============================================================================
t8 = tl.start(8)
pop_out(flt, F(t8 - 0.2), 8)
pop_out(stream, F(t8 - 0.1), 8)

PHONE_HOME = (0, 0, 0.3)
for obj in (phone, face):                               # hidden: move to centre stage
    keyframe(obj, "location", F(t8) - 2, tuple(obj.location))
    keyframe(obj, "location", F(t8) - 1, PHONE_HOME)
pop_in(phone, F(t8 + 0.1), 1.0, duration=12)
pop_in(face, F(t8 + 0.1), 0.5, duration=12)
keyframe(face.data, "bevel_factor_end", F(t8) - 2, 1.0)
keyframe(face.data, "bevel_factor_end", F(t8) - 1, 0.0)
trace_stroke(face, F(t8 + 0.2), F(tl.word(8, "finds")))
keyframe(face_box.data, "bevel_factor_end", F(t8) - 2, 1.0)
keyframe(face_box.data, "bevel_factor_end", F(t8) - 1, 0.0)
keyframe(face_tag, "scale", F(t8) - 1, (0, 0, 0))
lock_on(face_box, face_tag, F(tl.word(8, "finds", at_end=True)))
pulse(face, F(tl.word(8, "change")), 1.1, 14)

t_title = tl.word(8, "AI/ML")
TITLE_TOP, PHONE_TITLE_SCALE = (0, 0, 0.78), 0.55
move_to(phone, "location", F(t_title - 0.3), F(t_title + 0.4), TITLE_TOP)
move_to(phone, "scale", F(t_title - 0.3), F(t_title + 0.4), (PHONE_TITLE_SCALE,) * 3)
move_to(face, "location", F(t_title - 0.3), F(t_title + 0.4), TITLE_TOP)
move_to(face, "scale", F(t_title - 0.3), F(t_title + 0.4), (PHONE_TITLE_SCALE / 2,) * 3)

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

# a thin line of light sweeps out from the centre under the title
END_LINE_Z, END_LINE_W = TITLE_BASELINE - 0.22, cursor + 0.3
end_line = create_rect("EndLine", 1, 0.022, M.end_line, (0, 0, END_LINE_Z))
keyframe(end_line, "scale", 1, (0, 1, 0))
keyframe(end_line, "scale", F(t_title + 0.5), (0, 1, 0))
keyframe(end_line, "scale", F(t_title + 0.5) + 1, (0.01, 1, 0.022))
move_to(end_line, "scale", F(t_title + 0.5) + 1, F(t_title + 1.2), (END_LINE_W, 1, 0.022))
glint = create_sphere("EndLine_Glint", 0.05, M.end_dot, (-END_LINE_W / 2, -0.02, END_LINE_Z))
keyframe(glint, "scale", 1, (0, 0, 0))                    # a glint runs along the line once
keyframe(glint, "scale", F(t_title + 1.3), (0, 0, 0))
keyframe(glint, "scale", F(t_title + 1.3) + 1, (1, 1, 1))
with interpolation("LINEAR"):
    keyframe(glint, "location", F(t_title + 1.3), (-END_LINE_W / 2, -0.02, END_LINE_Z))
    keyframe(glint, "location", F(t_title + 2.1), (END_LINE_W / 2, -0.02, END_LINE_Z))
keyframe(glint, "scale", F(t_title + 2.1), (1, 1, 1))
keyframe(glint, "scale", F(t_title + 2.1) + 1, (0, 0, 0))

subscribe = create_text("Subscribe", "Subscribe for more 60-second explainers", (0, 0, TITLE_BASELINE - 1.2),
                        0.2, M.caption)
pop_in(subscribe, F(t_title + 1.5), 1.0, duration=12)

# collapse: everything is pulled into one point of light, which flares and fades to black
COLLAPSE, POINT = F(59.0), (0, -0.05, -0.55)            # last frame is black like frame 1: loops
for i, obj in enumerate(letters + [tagline, subscribe]):
    frame = COLLAPSE + i % 5
    keyframe(obj, "location", frame, tuple(obj.location))
    keyframe(obj, "scale", frame, tuple(obj.scale))
    keyframe(obj, "location", END - 8, POINT)
    keyframe(obj, "scale", END - 8, (0, 0, 0))
move_to(end_line, "scale", COLLAPSE, END - 10, (0, 1, 0.022))
for obj, size in ((phone, PHONE_TITLE_SCALE), (face, PHONE_TITLE_SCALE / 2)):
    keyframe(obj, "scale", COLLAPSE, (size, size, size))   # explicit: measure() above re-evaluated obj.scale
    keyframe(obj, "location", COLLAPSE, TITLE_TOP)
    keyframe(obj, "scale", END - 8, (0, 0, 0))
    keyframe(obj, "location", END - 8, POINT)
end_point = create_sphere("EndPoint", 0.06, M.end_dot, POINT)
keyframe(end_point, "scale", 1, (0, 0, 0))
keyframe(end_point, "scale", END - 11, (0, 0, 0))
keyframe(end_point, "scale", END - 7, (1.6, 1.6, 1.6))
keyframe(end_point, "scale", END - 1, (0, 0, 0))

# =============================================================================
# Camera, labels, stars, markers
# =============================================================================
rig = CameraRig(scene, lens=50)
IN, MID = tuple(INPUT_CENTER), (-0.15, 0, 0)
SHOTS = [  # (seconds, look_at, distance, orbit (x, z), leave room for a label)
    (0.0,                   IN,               13.4, (1.6, 0.5), True),     # the phone, at an angle
    (2.4,                   IN,               12.9, (0.5, 0.2), True),
    (t_spoiler,             IN,               12.7, (0.3, 0.1), True),
    (t_spoiler + 0.7,       IN,               12.0, (0.0, 0.0), True),     # into the photo
    (tl.end(1) + 0.3,       IN,               13.4, (-0.8, 0.3), True),    # the pixel grid
    (tl.end(2),             IN,               13.0, (0.6, 0.0), True),
    (tl.start(3) + 0.9,     MID,              12.8, (0.6, 0.25), True),    # room for the filter
    (tl.start(4) + 0.7,     MID,              12.8, (0.2, 0.1), True),
    (t_multiply,            (-1.75, 0, 0.9),  7.4,  (0.5, 0.2), True),     # close-up: multiply & sum
    (tl.end(4) - 0.35,      (-1.55, 0, 0.9),  7.6,  (0.2, 0.1), True),
    (tl.start(5) + 0.7,     MID,              12.8, (-0.6, 0.2), True),    # follow the sum to the map
    (tl.end(5),             MID,              12.2, (0.6, 0.0), True),
    (t6 + 1.0,              (-2.8, 0, 0),     12.5, (0.6, 0.3), True),     # inside the chip, layer 1-2
    (tl.word(6, "eyes"),    (0, 0, 0),        14.5, (0.0, 0.2), True),
    (tl.word(6, "Faces") + 0.3, (0, 0, 0),    19.0, (0.0, 0.0), True),     # the whole chip
    (tl.end(6),             (0, 0, 0),        18.4, (0.0, 0.0), True),
    (t7 + 0.3,              (0, 0, -0.6),     13.0, (0.0, 0.2), True),
    (tl.end(7),             (0, 0, -0.6),     12.6, (0.4, 0.0), True),
    (t8 + 0.4,              (0, 0, 0.3),      11.0, (0.8, 0.3), False),    # the phone again
    (t_title - 0.3,         (0, 0, 0.3),      11.2, (0.3, 0.1), False),
    (t_title + 0.6,         (0, 0, -0.55),    13.3, (0.0, 0.0), False),    # title card, slow push-in
    (59.0,                  (0, 0, -0.55),    12.8, (0.0, 0.0), False),
    (tl.seconds,            (0, 0, -0.55),    11.6, (0.0, 0.0), False),
]
for seconds, look_at, distance, orbit, label_space in SHOTS:
    rig.shot(min(F(seconds), END), look_at, distance, orbit, label_space)

LABELS = [  # (text, seconds in, seconds out)
    ("Face detection",         0.5,                       t_spoiler - 0.1),
    ("Edges first",            t_finding,                 tl.end(1) + 0.3),
    ("Image = numbers",        tl.start(2) + 0.35,        tl.end(2) + 0.2),
    ("3×3 filter",             t_filter,                  tl.word(3, "This one") - 0.2),
    ("Vertical edge detector", tl.word(3, "This one"),    tl.end(3) + 0.2),
    ("Multiply, then sum",     t_multiply - 0.2,          tl.end(4) + 0.2),
    ("Feature map",            tl.start(5) + 0.3,         tl.end(5) + 0.2),
    ("Edges → shapes → faces", t6 + 0.5,                  tl.end(6) + 0.2),
    ("Learned from data",      tl.word(7, "learns"),      tl.end(7) + 0.2),
]
for text, t_in, t_out in LABELS:
    rig.label(text, F(t_in), F(t_out), M.label, M.underline)

add_starfield(END, M.star, count=26, radius=(0.025, 0.05))
add_beat_markers(scene, tl, extra=[("easter egg", EGG_FRAME)])
scene.frame_set(1)
print(f"Episode 01 built: {END} frames, beats at {[F(b.start) for b in tl.beats.values()]}, "
      f"easter egg at frame {EGG_FRAME}")
