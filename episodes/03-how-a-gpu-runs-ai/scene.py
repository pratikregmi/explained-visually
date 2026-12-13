"""
Episode 03: How a GPU runs AI (70 s: 4 × 15 s segments + 10 s outro)
=====================================================================
First episode in the 70 s + Shorts format. One scene, two layouts:

    explainer render 03               16:9 YouTube video
    explainer render 03 --vertical    9:16 version (same timing) -> explainer shorts 03

Every segment (0-15, 15-30, 30-45, 45-60 s) starts on a clean stage with its own hook and is
cleared in its last 0.3 s, so the Shorts cut cleanly. Layout values use pick(landscape, portrait).

STORY
  1  CPU vs GPU: one chef (a big core) makes burgers one by one; a grid of 1,000 cores does all at once.
  2  Inside a graphics card: fans and shroud lift off, the chip, zoom into its cores, one core = x and +.
  3  A neural network layer is inputs x weights, summed; millions of them split across the cores, one step.
  4  Memory: far memory starves the cores; fast memory (HBM) next to the chip keeps every core busy.
  5  Outro: the card glows, title card, subscribe, next: how ChatGPT reads your words; collapse.

EASTER EGG: 4 frames in segment 1, a pixel cat sits on the GPU's core grid.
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
from explainer_kit.formats import PORTRAIT, pick, resolution          # noqa: E402
from explainer_kit.materials import emission_material                 # noqa: E402
from explainer_kit.scene import (add_beat_markers, add_glow, add_starfield,  # noqa: E402
                                 add_voiceover, configure_render, configure_video_output,
                                 reset_scene)
from explainer_kit.shapes import (arc_points, create_empty, create_pixel_grid,  # noqa: E402
                                  create_polyline, create_rect, create_sphere, create_text,
                                  ellipse_points, measure, rounded_rect_points)
from explainer_kit.timeline import Timeline                           # noqa: E402

# =============================================================================
# Setup
# =============================================================================
tl = Timeline.from_episode(str(EPISODE_DIR))
F = tl.frame
END = tl.end_frame
video = tl.config.get("video", {})

scene = reset_scene()
configure_render(scene, tl.fps, END, resolution(video))
configure_video_output(scene, str(REPO_ROOT / "renders" / EPISODE_DIR.name / f"{EPISODE_DIR.name}_"))
add_glow(scene, strength=0.3, size=0.35, threshold=1.0)
add_voiceover(scene, tl.audio_path)


class M:
    """Clean look: panels/text <= 1, lines and accents above 1 get a soft halo."""
    line = emission_material("Line", palette.CYAN, 1.8)
    line_dim = emission_material("LineDim", palette.CYAN, 0.75)
    pixel_dark = emission_material("PixelDark", palette.NAVY, 1.5)
    pixel_mid = emission_material("PixelMid", palette.CYAN, 0.35)
    screen = emission_material("Screen", (0.01, 0.02, 0.05, 1), 1.0)
    core = emission_material("Core", palette.CYAN, 1.0, brightness_from_object_color=True)
    core_idle = emission_material("CoreIdle", palette.STEEL, 0.3)
    text_white = emission_material("TextWhite", palette.WHITE, 0.95)
    text_ink = emission_material("TextInk", palette.INK, 1)
    accent = emission_material("Accent", palette.MAGENTA, 1.6)
    accent_text = emission_material("AccentText", palette.MAGENTA, 1.0)
    caption = emission_material("Caption", palette.SOFT_GREY, 0.9)
    tagline = emission_material("Tagline", palette.CYAN, 1.0)
    label = emission_material("Label", palette.WHITE, 0.95)
    underline = emission_material("Underline", palette.MAGENTA, 1.4)
    hardware = emission_material("Hardware", palette.STEEL, 0.9)
    gold = emission_material("Gold", (1.0, 0.72, 0.22, 1), 0.9)
    burger = emission_material("Burger", (1.0, 0.62, 0.18, 1), 1.4)
    packet = emission_material("Packet", palette.MAGENTA, 4)
    title = emission_material("Title", palette.WHITE, 1.0)
    end_line = emission_material("EndLine", palette.CYAN, 2.2)
    end_dot = emission_material("EndDot", palette.WHITE, 8)
    star = emission_material("Star", palette.STAR, 0.45)
    egg = emission_material("Egg", palette.MAGENTA, 1.0)


def xz(landscape, portrait):
    x, z = pick(landscape, portrait)
    return (x, 0.0, z)


def hidden_until(obj, frame):
    keyframe(obj, "scale", 1, (0, 0, 0))
    keyframe(obj, "scale", frame - 1, (0, 0, 0))


def clear_at(objs, boundary):
    """Clear the stage in the last 0.3 s of a segment, so the next Short starts clean."""
    for obj in objs:
        pop_out(obj, F(boundary - 0.3), 7)


def set_brightness(obj, frame, value):
    keyframe(obj, "color", frame, (value, 0, 0, 1))


def core_grid(name, cols, rows, pitch, location, parent=None, material=None, gap=0.22):
    return create_pixel_grid(name, ["#" * cols] * rows, pitch, material or M.core, None, location, parent, gap=gap)


def text(name, body, location, size, material, **kw):
    return create_text(name, body, location, size, material, **kw)


rig = CameraRig(scene, lens=50)
SHOTS, LABELS = [], []
LABEL_SPACE = not PORTRAIT          # portrait labels sit above the content without shifting the camera

# =============================================================================
# Segment 1 (0-15 s): CPU vs GPU, one chef vs a thousand cooks
# =============================================================================
seg1 = []
hook = text("Hook1", pick("Why does AI need a GPU?", "Why does AI\nneed a GPU?"), xz((0, 0.1), (0, 0.4)),
            pick(0.62, 0.52), M.text_white)
keyframe(hook, "scale", 1, (1, 1, 1))                   # on screen from the very first frame (Short hook)
t_chef, t_onebyone = tl.word(1, "one genius chef"), tl.word(1, "one by one")
pop_out(hook, F(t_chef) - 8, 7)

CPU_X, CPU_Z = pick((-3.2, 0.1), (0.0, 1.5))
CPU_S = pick(1.3, 0.85)
cpu = create_empty("CPU", (CPU_X, 0, CPU_Z))
create_rect("CPU_Fill", 1.2, 1.2, M.screen, (0, 0.03, 0), cpu)
cpu_frame = create_polyline("CPU_Frame", [rounded_rect_points(1.2, 1.2, 0.12)], M.hardware, 0.03, parent=cpu)
for k in range(5):                                       # pins around the big core
    for side in (-1, 1):
        create_rect(f"CPU_Pin_{side}_{k}", 0.08, 0.16, M.hardware, ((k - 2) * 0.22, 0, side * 0.7), cpu)
pop_in(cpu, F(t_chef - 0.2), CPU_S, duration=10)
cpu_title = text("CPU_Title", "CPU", xz((CPU_X, 1.75), (0, 2.58)), pick(0.4, 0.36), M.text_white)
cpu_title2 = text("CPU_Title2", "CPU: one by one", xz((CPU_X, 1.75), (0, 2.58)), pick(0.4, 0.36), M.text_white)
pop_in(cpu_title, F(t_chef - 0.1), 1.0, duration=8)
keyframe(cpu_title, "scale", F(t_onebyone) - 1, (1, 1, 1))
keyframe(cpu_title, "scale", F(t_onebyone), (0, 0, 0))
hidden_until(cpu_title2, F(t_onebyone))
pop_in(cpu_title2, F(t_onebyone), 1.0, duration=8)
seg1 += [cpu, cpu_title2]

BURGER = [arc_points(0, -0.02, 0.24, 0, 180, 12), [(-0.25, -0.1), (0.25, -0.1)], [(-0.23, -0.2), (0.23, -0.2)]]
t0, GAP, TRAVEL, X_IN, X_OUT = t_chef + 0.15, 0.75, 2.2, CPU_X - 2.3, CPU_X + 1.6
COUNT_Z = pick(-1.2, 0.58)
done_texts, k = [], 0
while t0 + k * GAP + TRAVEL < 14.55:
    b = create_polyline(f"Burger_{k}", BURGER, M.burger, 0.025, (X_IN, -0.08, CPU_Z + 0.05))
    b_size = pick(1.3, 1.0)
    f_in, f_out = F(t0 + k * GAP), F(t0 + k * GAP + TRAVEL)
    hidden_until(b, f_in)
    pop_in(b, f_in, b_size, duration=5)
    with interpolation("LINEAR"):
        keyframe(b, "location", f_in, (X_IN, -0.08, CPU_Z + 0.05))
        keyframe(b, "location", f_out, (X_OUT, -0.08, CPU_Z + 0.05))
    pop_out(b, f_out - 5, 5)
    f_cook = f_in + round((f_out - f_in) * 2.3 / 3.9)
    pulse(cpu_frame, f_cook, 1.12, 8)
    done = text(f"CPU_Done_{k}", f"{k + 1} done", xz((CPU_X, COUNT_Z), (0, COUNT_Z)), pick(0.32, 0.26), M.caption)
    done_texts.append((done, f_cook + 6))
    k += 1
for i, (done, f) in enumerate(done_texts):
    f_next = done_texts[i + 1][1] if i + 1 < len(done_texts) else F(14.7)
    visible_between(done, f, f_next)

t_now, t_all = tl.word(1, "Now picture"), tl.word(1, "all at once")
GPU_X, GPU_Z = pick((2.2, -0.05), (0.0, -1.45))
COLS, ROWS, PITCH = 40, 25, pick(0.11, 0.09)
gpu = create_empty("GPU", (GPU_X, 0, GPU_Z))
chunks = []
for i in range(5):                                       # 5 bands of 5 rows pop in as a wave
    band = core_grid(f"GPU_Cores_{i}", COLS, 5, PITCH, (0, 0, (2 - i) * 5 * PITCH), gpu)
    band.color = (0.28, 0, 0, 1)
    set_brightness(band, 1, 0.28)
    pop_in(band, F(t_now) + i * 3, 1.0, duration=8)
    chunks.append(band)
gpu_title = text("GPU_Title", "GPU", xz((GPU_X, 1.75), (0, 0.05)), pick(0.4, 0.36), M.text_white)
gpu_title2 = text("GPU_Title2", "GPU: all at once", xz((GPU_X, 1.75), (0, 0.05)), pick(0.4, 0.36), M.text_white)
pop_in(gpu_title, F(t_now), 1.0, duration=8)
keyframe(gpu_title, "scale", F(t_all) - 1, (1, 1, 1))
keyframe(gpu_title, "scale", F(t_all), (0, 0, 0))
hidden_until(gpu_title2, F(t_all))
pop_in(gpu_title2, F(t_all), 1.0, duration=8)
for i, band in enumerate(chunks):                        # every core flips its burger at once
    set_brightness(band, F(t_all) - 2, 0.28)
    set_brightness(band, F(t_all) + 1, 1.25)
    set_brightness(band, F(t_all) + 14, 0.85)
plate = create_rect("GPU_Plate", 2.3, 0.62, M.screen, (GPU_X, -0.12, GPU_Z))
gpu_done = text("GPU_Done", "1,000 done", (GPU_X, -0.14, GPU_Z), 0.34, M.tagline)
for obj, size in ((plate, (2.3, 1, 0.62)), (gpu_done, 1.0)):
    hidden_until(obj, F(t_all + 0.35))
    pop_in(obj, F(t_all + 0.35), size, duration=8)
CAT = ["#......#", "##....##", "########", "#.####.#", "########", "###..###", ".######.", "..####.."]
egg = create_pixel_grid("EasterEgg_Cat", CAT, 0.05, M.egg, None, (GPU_X + pick(1.75, 1.45), -0.1, GPU_Z - pick(0.95, 0.75)))
EGG_FRAME = F(t_all + 1.0)
visible_between(egg, EGG_FRAME, EGG_FRAME + 4)
seg1 += [gpu, gpu_title2, plate, gpu_done]
clear_at(seg1, 15.0)
LABELS.append(("CPU vs GPU", t_chef, 14.75))
SHOTS += [(0.0, pick((0, 0, 0.1), (0, 0, 0.3)), pick(11.5, 11.5), (0.8, 0.3)),
          (t_chef, pick((-0.5, 0, 0.45), (0, 0, 0.1)), pick(14.0, 12.3), (0.5, 0.2)),
          (14.96, pick((-0.5, 0, 0.45), (0, 0, 0.1)), pick(13.7, 12.0), (-0.3, 0.1))]

# =============================================================================
# Segment 2 (15-30 s): inside a graphics card
# =============================================================================
S2 = tl.start(2)


def build_card(prefix, with_shroud=True):
    """Graphics card in landscape orientation: board, connector, bracket, chip, memory, shroud + fans."""
    card = create_empty(prefix)
    create_polyline(f"{prefix}_Board", [rounded_rect_points(7.0, 2.6, 0.12)], M.hardware, 0.03, parent=card)
    create_rect(f"{prefix}_BoardFill", 7.0, 2.6, M.screen, (0, 0.06, 0), card)
    for i in range(14):                                  # gold PCIe fingers along the bottom edge
        create_rect(f"{prefix}_Pin_{i}", 0.1, 0.22, M.gold, (-2.9 + i * 0.17, 0, -1.41), card)
    create_rect(f"{prefix}_Bracket", 0.12, 3.0, M.hardware, (3.62, 0, 0.1), card)
    chip = create_empty(f"{prefix}_Chip", (0, -0.01, 0), card)
    create_polyline(f"{prefix}_ChipFrame", [rounded_rect_points(1.5, 1.5, 0.08)], M.line, 0.025, parent=chip)
    create_rect(f"{prefix}_ChipFill", 1.5, 1.5, M.screen, (0, 0.02, 0), chip)
    cores = core_grid(f"{prefix}_ChipCores", 16, 16, 0.082, (0, -0.005, 0), chip)
    memory = []
    for i, (x, z) in enumerate(((-1.25, 0.45), (-1.25, -0.45), (1.25, 0.45), (1.25, -0.45),
                                (-0.45, 1.0), (0.45, 1.0))):
        m = create_rect(f"{prefix}_Mem_{i}", 0.5 if abs(z) < 0.9 else 0.6, 0.6 if abs(z) < 0.9 else 0.35,
                        M.pixel_mid, (x, -0.01, z), card)
        memory.append(m)
    shroud = None
    if with_shroud:
        shroud = create_empty(f"{prefix}_Shroud", (0, -0.05, 0), card)
        create_polyline(f"{prefix}_ShroudFrame", [rounded_rect_points(6.6, 2.3, 0.35)], M.line_dim, 0.025,
                        parent=shroud)
        create_rect(f"{prefix}_ShroudFill", 6.6, 2.3, M.screen, (0, 0.01, 0), shroud)
        for side in (-1, 1):
            fan = create_empty(f"{prefix}_Fan_{side}", (side * 1.7, -0.02, 0), shroud)
            blades = [ellipse_points(0, 0, 0.88, 0.88), ellipse_points(0, 0, 0.16, 0.16, 16)]
            for b in range(7):
                a = 2 * math.pi * b / 7
                blades.append([(r * math.cos(a + r * 1.1), r * math.sin(a + r * 1.1))
                               for r in (0.18, 0.4, 0.6, 0.8)])
            create_polyline(f"{prefix}_FanBlades_{side}", blades, M.line, 0.02, parent=fan)
            with interpolation("LINEAR"):                # fans spin the whole time
                keyframe(fan, "rotation_euler", 1, (0, 0, 0))
                keyframe(fan, "rotation_euler", END, (0, -side * END / 30 * 2 * math.pi * 0.6, 0))
    return card, chip, cores, memory, shroud


CARD_SCALE = pick(1.0, 0.68)
CARD_LOC = xz((0, 0.05), (0, 0.3))
card, chip, chip_cores, memory, shroud = build_card("Card")
card.location = CARD_LOC
card.rotation_euler = (0, pick(0, math.pi / 2), 0)       # portrait: the card stands upright
chip_cores.color = (0.3, 0, 0, 1)
set_brightness(chip_cores, 1, 0.3)
hidden_until(card, F(15.0) + 1)
pop_in(card, F(15.0) + 1, CARD_SCALE, duration=10)      # pops in right at the segment start
for obj in [chip] + memory:
    hidden_until(obj, F(tl.word(2, "Under the fan")) + 6)
    pop_in(obj, F(tl.word(2, "Under the fan")) + 6, obj.scale.copy() if obj in memory else 1.0, duration=8)
t_under = tl.word(2, "Under the fan")
lift = (0, -0.05, 3.2)                                    # "up" in the card's own (rotated) frame
move_to(shroud, "location", F(t_under), F(t_under + 0.7), lift)
pop_out(shroud, F(t_under + 0.45), 8)
pulse(chip, F(tl.word(2, "one chip")), 1.15, 12)
chip_tag = text("ChipTag", "the GPU chip", xz((0, -1.05), (0, -0.9)), pick(0.2, 0.15), M.caption)
pop_in(chip_tag, F(tl.word(2, "one chip")), 1.0, duration=8)
t_zoom, t_thousands = tl.word(2, "Zoom in"), tl.word(2, "thousands")
pop_out(chip_tag, F(t_zoom), 6)
set_brightness(chip_cores, F(t_thousands) - 2, 0.3)
set_brightness(chip_cores, F(t_thousands) + 2, 1.1)
set_brightness(chip_cores, F(t_thousands) + 16, 0.55)

t_each = tl.word(2, "Each one")
CHIP_W = Vector(CARD_LOC)                                 # chip centre in the world
BIG_Y = -1.5
big_core = create_empty("BigCore", (CHIP_W.x, BIG_Y, CHIP_W.z))
big_size = pick(0.62, 0.5)
create_rect("BigCore_Fill", big_size, big_size, M.screen, (0, 0.01, 0), big_core)
create_polyline("BigCore_Frame", [rounded_rect_points(big_size, big_size, 0.05)], M.line, 0.012, parent=big_core)
times = text("BigCore_Times", "×", (-big_size * 0.22, -0.01, 0), big_size * 0.42, M.accent_text, parent=big_core)
plus = text("BigCore_Plus", "+", (big_size * 0.22, -0.01, 0), big_size * 0.42, M.tagline, parent=big_core)
hidden_until(big_core, F(t_each))
pop_in(big_core, F(t_each), 1.0, duration=10)
pulse(times, F(tl.word(2, "multiply")), 1.5, 12)
pulse(plus, F(tl.word(2, "add")), 1.5, 12)
core_tag = text("BigCore_Tag", "1 core = multiply + add", (CHIP_W.x, BIG_Y, CHIP_W.z - big_size * 0.8),
                pick(0.07, 0.05), M.text_white)
hidden_until(core_tag, F(tl.word(2, "multiply")))
pop_in(core_tag, F(tl.word(2, "multiply")), 1.0, duration=8)
clear_at([card, big_core, core_tag], 30.0)
LABELS.append(("Inside a graphics card", S2 - 0.25, 29.75))
SHOTS += [(15.0, (0, 0, 0.05) if not PORTRAIT else (0, 0, 0.3), pick(12.4, 11.2), (0.5, 0.3)),
          (t_under, (0, 0, 0.05) if not PORTRAIT else (0, 0, 0.3), pick(11.6, 10.4), (0.3, 0.2)),
          (t_zoom - 0.1, tuple(CHIP_W), pick(10.0, 9.8), (0.2, 0.1)),
          (t_zoom + 0.9, tuple(CHIP_W), pick(5.6, 3.9), (0.15, 0.05)),
          (t_each, tuple(CHIP_W), pick(5.4, 3.7), (0.1, 0.05)),
          (29.96, tuple(CHIP_W), pick(5.2, 3.6), (-0.1, 0.0))]

# =============================================================================
# Segment 3 (30-45 s): a layer is multiply + add, split across every core
# =============================================================================
S3 = tl.start(3)
t_layer, t_weights, t_added = tl.word(3, "neural network layer"), tl.word(3, "inputs times"), tl.word(3, "added up")
hook3 = text("Hook3", pick("Why is that perfect for AI?", "Why is that\nperfect for AI?"), xz((0, 0.1), (0, 0.5)),
             pick(0.55, 0.48), M.text_white)
hidden_until(hook3, F(30.0) + 2)
pop_in(hook3, F(30.0) + 2, 1.0, duration=8)
pop_out(hook3, F(t_layer) - 8, 7)

IN_POS = [xz((-2.2, 1.35 - 0.9 * i), (-1.5 + i, 1.7)) for i in range(4)]
OUT_POS = [xz((2.2, 0.9 - 0.9 * j), (-1.0 + j, -0.7)) for j in range(3)]
layer = create_empty("Layer")
nodes = []
for i, p in enumerate(IN_POS):
    n = create_polyline(f"In_{i}", [ellipse_points(0, 0, 0.22, 0.22, 24)], M.line, 0.025, p, layer)
    nodes.append(n)
outs = []
for j, p in enumerate(OUT_POS):
    n = create_polyline(f"Out_{j}", [ellipse_points(0, 0, 0.28, 0.28, 28)], M.line, 0.03, p, layer)
    outs.append(n)
links = []
for i, a in enumerate(IN_POS):
    for j, b in enumerate(OUT_POS):
        va, vb = Vector(a), Vector(b)
        d = (vb - va).normalized()
        pa, pb = va + d * 0.25, vb - d * 0.31
        link = create_polyline(f"Link_{i}{j}", [[(pa.x, pa.z), (pb.x, pb.z)]], M.line_dim, 0.01, (0, 0.01, 0), layer)
        keyframe(link.data, "bevel_factor_end", 1, 0.0)
        trace_stroke(link, F(t_layer) + (i * 3 + j), F(t_layer) + (i * 3 + j) + 10)
        links.append((link, pa, pb))
hidden_until(layer, F(t_layer) - 2)
pop_in(layer, F(t_layer) - 2, 1.0, duration=8)
for k, (link, pa, pb) in enumerate(links[::3]):          # x w tags on a few connections
    mid = (pa + pb) / 2
    tag = text(f"WeightTag_{k}", "× w", (mid.x, -0.03, mid.z + 0.12), pick(0.16, 0.14), M.accent_text, parent=layer)
    hidden_until(tag, F(t_weights) + k * 3)
    pop_in(tag, F(t_weights) + k * 3, 1.0, duration=8)
for k, (link, pa, pb) in enumerate(links):               # values flow along every connection
    dot = create_sphere(f"Flow_{k}", 0.045, M.packet, (pa.x, -0.04, pa.z), layer, segments=8)
    f0 = F(t_weights + 0.3) + (k % 4) * 2
    hidden_until(dot, f0)
    keyframe(dot, "scale", f0, (1, 1, 1))
    with interpolation("LINEAR"):
        keyframe(dot, "location", f0, (pa.x, -0.04, pa.z))
        keyframe(dot, "location", f0 + 16, (pb.x, -0.04, pb.z))
    keyframe(dot, "scale", f0 + 16, (1, 1, 1))
    keyframe(dot, "scale", f0 + 17, (0, 0, 0))
for j, (o, p) in enumerate(zip(outs, OUT_POS)):
    plus_sign = text(f"OutPlus_{j}", "+", (p[0], -0.03, p[2]), 0.3, M.tagline, parent=layer)
    hidden_until(plus_sign, F(t_added) + j * 3)
    pop_in(plus_sign, F(t_added) + j * 3, 1.0, duration=8)
    pulse(o, F(t_added) + j * 3, 1.25, 12)
t_millions, t_split, t_every, t_go = (tl.word(3, "Millions"), tl.word(3, "Split the work"),
                                      tl.word(3, "every core"), tl.word(3, "one go"))
pop_out(layer, F(t_millions) - 4, 7)

MAT_X, MAT_Z = pick((-2.4, 0.0), (0.0, 1.75))
CORE_X, CORE_Z = pick((2.4, 0.0), (0.0, -0.7))
CELL = pick(0.32, 0.24)
CORE_P = pick(0.62, 0.5)
matrix_tag = text("MatrixTag", "millions of × and +", xz((MAT_X, MAT_Z + 4 * CELL + 0.3), (0, MAT_Z + 4 * CELL + 0.25)),
                  pick(0.22, 0.2), M.caption)
hidden_until(matrix_tag, F(t_millions))
pop_in(matrix_tag, F(t_millions), 1.0, duration=8)
pop_out(matrix_tag, F(t_split + 0.9), 7)
tiles, cores3 = [], []
for r in range(4):
    for c in range(4):
        tx, tz = MAT_X + (c - 1.5) * 2 * CELL, MAT_Z + (1.5 - r) * 2 * CELL
        tile = create_pixel_grid(f"Tile_{r}{c}", ["##", "##"], CELL, M.pixel_mid, None, (tx, 0, tz), gap=0.12)
        hidden_until(tile, F(t_millions) + r * 2 + c)
        pop_in(tile, F(t_millions) + r * 2 + c, 1.0, duration=6)
        cx, cz = CORE_X + (c - 1.5) * CORE_P, CORE_Z + (1.5 - r) * CORE_P
        core = create_rect(f"Core3_{r}{c}", CORE_P * 0.82, CORE_P * 0.82, M.core, (cx, 0, cz))
        core.color = (0.25, 0, 0, 1)
        set_brightness(core, 1, 0.25)
        hidden_until(core, F(t_millions + 0.3) + r * 2 + c)
        pop_in(core, F(t_millions + 0.3) + r * 2 + c, (CORE_P * 0.82, 1, CORE_P * 0.82), duration=6)
        f0 = F(t_split) + (r * 4 + c) * 1
        keyframe(tile, "location", f0, (tx, 0, tz))
        keyframe(tile, "scale", f0, (1, 1, 1))
        keyframe(tile, "location", f0 + 14, (cx, -0.02, cz))
        keyframe(tile, "scale", f0 + 14, (0.6, 0.6, 0.6))
        keyframe(tile, "scale", f0 + 15, (0, 0, 0))
        tiles.append(tile)
        cores3.append(core)
cores_tag = text("CoresTag", "GPU cores", xz((CORE_X, CORE_Z + 2 * CORE_P + 0.3), (0, CORE_Z + 2 * CORE_P + 0.22)),
                 pick(0.22, 0.2), M.caption)
hidden_until(cores_tag, F(t_millions + 0.3))
pop_in(cores_tag, F(t_millions + 0.3), 1.0, duration=8)
for k, core in enumerate(cores3):
    pulse(core, F(t_every) + k % 4, 1.1, 8)
    set_brightness(core, F(t_go) - 2, 0.25)
    set_brightness(core, F(t_go) + 1, 1.3)
    set_brightness(core, F(t_go) + 14, 0.9)
step_y = CORE_Z - 2 * CORE_P - pick(0.35, 0.3)
gpu_step = text("GPU_Step", "GPU: 1 step", xz((CORE_X, step_y), (0, step_y)), pick(0.3, 0.26), M.tagline)
cpu_steps = text("CPU_Steps", "CPU: 1,000,000 steps", xz((CORE_X, step_y - 0.42), (0, step_y - 0.36)),
                 pick(0.22, 0.2), M.caption)
for obj, d in ((gpu_step, 0.2), (cpu_steps, 0.6)):
    hidden_until(obj, F(t_go + d))
    pop_in(obj, F(t_go + d), 1.0, duration=8)
clear_at([cores_tag, gpu_step, cpu_steps] + cores3, 45.0)
LABELS.append(("Layer = multiply + add", t_layer - 0.1, 44.75))
SHOTS += [(30.0, pick((0, 0, 0.1), (0, 0, 0.4)), pick(12.0, 11.0), (0.6, 0.2)),
          (t_layer, pick((0, 0, 0.0), (0, 0, 0.5)), pick(10.2, 10.2), (0.4, 0.2)),
          (t_millions - 0.2, pick((0, 0, 0.0), (0, 0, 0.5)), pick(10.0, 10.0), (0.2, 0.1)),
          (t_millions + 0.4, pick((0, 0, -0.15), (0, 0, 0.35)), pick(11.4, 11.6), (-0.4, 0.1)),
          (t_go - 0.3, pick((0.3, 0, -0.3), (0, 0, 0.2)), pick(11.0, 11.4), (0.2, 0.1)),
          (44.96, pick((1.2, 0, -0.45), (0, 0, 0.1)), pick(10.4, 11.2), (0.3, 0.0))]

# =============================================================================
# Segment 4 (45-60 s): memory feeds the cores
# =============================================================================
S4 = tl.start(4)
hook4 = text("Hook4", pick("A GPU's biggest secret...", "A GPU's\nbiggest secret..."), xz((0, 0.1), (0, 0.5)),
             pick(0.58, 0.5), M.text_white)
hidden_until(hook4, F(45.0) + 2)
pop_in(hook4, F(45.0) + 2, 1.0, duration=8)
t_cores, t_memory = tl.word(4, "not the cores"), tl.word(4, "the memory")
pop_out(hook4, F(t_cores) - 6, 7)

CHIP4 = Vector(xz((1.3, -0.1), (0, -0.8)))
CW, CH = pick((3.0, 2.2), (3.0, 2.0))
chip4 = create_empty("Chip4", tuple(CHIP4))
create_rect("Chip4_Fill", CW, CH, M.screen, (0, 0.03, 0), chip4)
create_polyline("Chip4_Frame", [rounded_rect_points(CW, CH, 0.1)], M.line, 0.025, parent=chip4)
grid_cols, grid_rows, gp = 14, 10, pick(0.19, 0.18)
idle = core_grid("Chip4_Idle", grid_cols, grid_rows, gp, (0, 0, 0), chip4, material=M.core_idle)
busy = core_grid("Chip4_Busy", grid_cols, grid_rows, gp, (0, -0.005, 0), chip4)
busy.color = (0.0, 0, 0, 1)
set_brightness(busy, 1, 0.0)
hidden_until(chip4, F(t_cores) - 4)
pop_in(chip4, F(t_cores) - 4, 1.0, duration=10)
set_brightness(busy, F(t_cores) + 2, 0.0)                 # a quick "it's not the cores" blink
set_brightness(busy, F(t_cores) + 6, 0.9)
set_brightness(busy, F(t_cores) + 14, 0.0)
chip4_tag = text("Chip4_Tag", "cores", xz((CHIP4.x, CHIP4.z + CH / 2 + 0.28), (CHIP4.x - CW / 2, CHIP4.z - CH / 2 - 0.3)),
                 0.2, M.caption, align_x=pick("CENTER", "LEFT"))
hidden_until(chip4_tag, F(t_cores))
pop_in(chip4_tag, F(t_cores), pick(1.0, 0.0), duration=8)   # landscape only

FAR = Vector(xz((-4.1, -0.1), (0, 2.35)))
far_mem = create_empty("FarMemory", tuple(FAR))
create_rect("FarMemory_Fill", pick(1.0, 1.6), pick(1.4, 0.8), M.pixel_mid, (0, 0, 0), far_mem)
create_polyline("FarMemory_Frame", [rounded_rect_points(pick(1.0, 1.6), pick(1.4, 0.8), 0.08)], M.hardware, 0.02,
                parent=far_mem)
far_tag = text("FarMemory_Tag", "memory", xz((FAR.x, FAR.z - 1.0), (FAR.x + 1.05, FAR.z)), 0.2, M.caption,
               align_x=pick("CENTER", "LEFT"))
hidden_until(far_mem, F(t_memory))
pop_in(far_mem, F(t_memory), 1.0, duration=10)
hidden_until(far_tag, F(t_memory) + 4)
pop_in(far_tag, F(t_memory) + 4, 1.0, duration=8)
A = Vector(xz((FAR.x + 0.55, FAR.z), (FAR.x, FAR.z - 0.45)))
B = Vector(xz((CHIP4.x - CW / 2 - 0.05, CHIP4.z), (CHIP4.x, CHIP4.z + CH / 2 + 0.05)))
bus_len = (B - A).length
thin_bus = create_rect("ThinBus", pick(bus_len, 0.03), pick(0.03, bus_len), M.hardware, tuple((A + B) / 2))
hidden_until(thin_bus, F(t_memory) + 6)
pop_in(thin_bus, F(t_memory) + 6, (pick(bus_len, 0.03), 1, pick(0.03, bus_len)), duration=8)
t_hungry, t_slowly, t_wait = tl.word(4, "hungry"), tl.word(4, "arrive slowly"), tl.word(4, "just wait")
slow_packets = []
for k in range(3):                                       # a slow trickle of numbers
    dot = create_sphere(f"SlowPacket_{k}", 0.06, M.packet, tuple(A - Vector((0, 0.05, 0))), segments=8)
    f0, f1 = F(t_slowly - 0.2 + k * 1.1), F(t_slowly - 0.2 + k * 1.1 + 2.6)
    hidden_until(dot, f0)
    keyframe(dot, "scale", f0, (1, 1, 1))
    with interpolation("LINEAR"):
        keyframe(dot, "location", f0, tuple(A + Vector((0, -0.05, 0))))
        keyframe(dot, "location", f1, tuple(B + Vector((0, -0.05, 0))))
    keyframe(dot, "scale", f1, (1, 1, 1))
    keyframe(dot, "scale", f1 + 1, (0, 0, 0))
    set_brightness(busy, f1, 0.0)                         # each arrival lights the cores for a moment
    set_brightness(busy, f1 + 2, 0.45)
    set_brightness(busy, f1 + 10, 0.0)
    slow_packets.append(dot)
wait_tag = text("WaitTag", "cores waiting...", xz((CHIP4.x, CHIP4.z - CH / 2 - 0.35), (0, CHIP4.z - CH / 2 - 0.35)),
                0.24, M.accent_text)
hidden_until(wait_tag, F(t_wait))
pop_in(wait_tag, F(t_wait), 1.0, duration=8)
pulse(chip4, F(t_hungry), 1.05, 10)

t_fast, t_next, t_nonstop = tl.word(4, "fast memory"), tl.word(4, "right next"), tl.word(4, "nonstop")
for obj in (far_mem, far_tag, thin_bus, wait_tag):
    pop_out(obj, F(t_fast) - 2, 7)
HBM = Vector(xz((CHIP4.x - CW / 2 - 0.55, CHIP4.z), (CHIP4.x, CHIP4.z + CH / 2 + 0.55)))
hbm = create_empty("HBM", tuple(HBM + pick(Vector((-3.0, 0, 0)), Vector((0, 0, 2.5)))))
for i in range(4):                                       # stacked memory dies
    off = (i - 1.5) * 0.09
    create_rect(f"HBM_Die_{i}", pick(0.7, 1.4), pick(1.4, 0.7), M.pixel_mid, (off, -0.01 * i, off), hbm)
create_polyline("HBM_Frame", [rounded_rect_points(pick(0.85, 1.55), pick(1.55, 0.85), 0.06)], M.line, 0.02, parent=hbm)
hidden_until(hbm, F(t_fast))
pop_in(hbm, F(t_fast), 1.0, duration=8)
move_to(hbm, "location", F(t_fast), F(t_next + 0.1), tuple(HBM))
hbm_tag = text("HBM_Tag", pick("fast memory (HBM)", "fast memory\n(HBM)"), xz((HBM.x - 0.6, HBM.z), (HBM.x + 0.9, HBM.z)), pick(0.22, 0.18), M.tagline,
               align_x=pick("RIGHT", "LEFT"))
hidden_until(hbm_tag, F(t_next + 0.1))
pop_in(hbm_tag, F(t_next + 0.1), 1.0, duration=8)
wide_bus = create_rect("WideBus", pick(0.2, 1.2), pick(1.2, 0.2), M.accent,
                       tuple((HBM + Vector(xz((CHIP4.x - CW / 2, CHIP4.z), (CHIP4.x, CHIP4.z + CH / 2)))) / 2 + Vector((0, 0.02, 0))))
hidden_until(wide_bus, F(t_next + 0.2))
pop_in(wide_bus, F(t_next + 0.2), (pick(0.2, 1.2), 1, pick(1.2, 0.2)), duration=6)
A2 = HBM + Vector(pick((0.3, 0, 0), (0, 0, -0.3)))
B2 = Vector(CHIP4) + Vector(pick((-CW / 2 + 0.2, 0, 0), (0, 0, CH / 2 - 0.2)))
fast_packets = []
for k in range(26):                                      # a fat, fast stream of numbers
    lane = (k % 5 - 2) * 0.22
    off = Vector(pick((0, -0.06, lane), (lane, -0.06, 0)))
    f0 = F(t_next + 0.3) + k * 3
    if f0 + 8 > F(59.6):
        break
    dot = create_sphere(f"FastPacket_{k}", 0.05, M.packet, tuple(A2 + off), segments=8)
    hidden_until(dot, f0)
    keyframe(dot, "scale", f0, (1, 1, 1))
    with interpolation("LINEAR"):
        keyframe(dot, "location", f0, tuple(A2 + off))
        keyframe(dot, "location", f0 + 8, tuple(B2 + off))
    keyframe(dot, "scale", f0 + 8, (1, 1, 1))
    keyframe(dot, "scale", f0 + 9, (0, 0, 0))
    fast_packets.append(dot)
set_brightness(busy, F(t_next + 0.3), 0.0)
set_brightness(busy, F(t_next + 0.6), 0.8)
set_brightness(busy, F(t_nonstop), 0.9)
set_brightness(busy, F(t_nonstop) + 4, 1.25)
set_brightness(busy, F(t_nonstop) + 14, 1.0)
busy_tag = text("BusyTag", "fast memory = busy cores",
                xz((CHIP4.x, CHIP4.z - CH / 2 - 0.4), (CHIP4.x, CHIP4.z - CH / 2 - 0.35)), pick(0.26, 0.22), M.text_white)
hidden_until(busy_tag, F(t_nonstop))
pop_in(busy_tag, F(t_nonstop), 1.0, duration=8)
clear_at([chip4, chip4_tag, hbm, hbm_tag, wide_bus, busy_tag], 60.0)
LABELS.append(("Memory feeds the cores", t_cores - 0.2, 59.75))
SHOTS += [(45.0, pick((0, 0, 0.1), (0, 0, 0.3)), pick(12.0, 11.0), (-0.6, 0.2)),
          (t_memory, pick((-1.3, 0, -0.1), (0, 0, 0.45)), pick(12.6, 11.8), (-0.3, 0.2)),
          (t_fast - 0.1, pick((-1.3, 0, -0.1), (0, 0, 0.45)), pick(12.4, 11.6), (0.0, 0.1)),
          (t_fast, pick((-0.4, 0, -0.1), (0, 0, 0.0)), pick(11.0, 10.6), (0.4, 0.1)),
          (59.96, pick((-0.2, 0, -0.1), (0, 0, 0.0)), pick(10.4, 10.2), (0.2, 0.0))]

# =============================================================================
# Outro (60-70 s): the card glows, title card, subscribe, next episode, collapse
# =============================================================================
S5 = tl.start(5)
card2, chip2, cores2, _, _ = build_card("EndCard", with_shroud=False)
END_CARD_LOC, END_CARD_S = Vector(xz((0, 1.05), (0, 1.75))), pick(0.62, 0.5)
card2.location = tuple(END_CARD_LOC)
cores2.color = (0.4, 0, 0, 1)
set_brightness(cores2, 1, 0.4)
hidden_until(card2, F(60.0) + 2)
pop_in(card2, F(60.0) + 2, END_CARD_S, duration=12)
t_once5, t_gpu5, t_sub, t_nexttime = (tl.word(5, "all at once"), tl.word(5, "That's a GPU"),
                                      tl.word(5, "Subscribe"), tl.word(5, "next time"))
set_brightness(cores2, F(t_once5) - 2, 0.4)
set_brightness(cores2, F(t_once5) + 2, 1.3)
set_brightness(cores2, F(t_once5) + 16, 0.9)

TITLE_BASELINE, TITLE_SIZE = pick(-0.55, 0.15), pick(0.62, 0.42)
letters, cursor = [], 0.0
for ch in "AI/ML Explainer":
    if ch == " ":
        cursor += TITLE_SIZE * 0.28
        continue
    letter = text(f"Title_{len(letters)}", ch, (0, 0, TITLE_BASELINE), TITLE_SIZE, M.title, align_y="BOTTOM_BASELINE")
    letter.data.extrude = 0.03
    width = max(measure(letter).x, TITLE_SIZE * 0.18)
    letter["center_x"] = cursor + width / 2
    cursor += width + TITLE_SIZE * 0.05
    letters.append(letter)
for i, letter in enumerate(letters):
    letter.location.x = letter["center_x"] - cursor / 2
    frame = F(t_gpu5) + i * 2
    final = tuple(letter.location)
    keyframe(letter, "scale", 1, (0, 0, 0))
    keyframe(letter, "location", frame - 1, (final[0], final[1], final[2] - 0.4))
    keyframe(letter, "location", frame + 9, final)
    pop_in(letter, frame, 1.0, duration=9)
tagline = text("Tagline", "AI, explained visually", (0, 0, TITLE_BASELINE - pick(0.55, 0.42)), pick(0.26, 0.22), M.tagline)
hidden_until(tagline, F(t_gpu5 + 0.8))
pop_in(tagline, F(t_gpu5 + 0.8), 1.0, duration=10)

SUB = Vector(xz((-2.0, TITLE_BASELINE - 1.35), (0, TITLE_BASELINE - 1.25)))
button = create_empty("Subscribe", tuple(SUB))
button_fill = create_rect("Subscribe_Fill", 1.9, 0.5, M.screen, (0, 0.02, 0), button)
create_polyline("Subscribe_Frame", [rounded_rect_points(1.9, 0.5, 0.25)], M.accent, 0.02, parent=button)
sub_text = text("Subscribe_Text", "Subscribe", (0, -0.01, 0), 0.24, M.text_white, parent=button)
pressed = create_rect("Subscribe_Pressed", 1.9, 0.5, M.accent_text, (0, 0.0, 0), button)
pressed_text = text("Subscribe_Done", "Subscribed", (0, -0.02, 0), 0.24, M.text_ink, parent=button)
hidden_until(button, F(t_sub) - 4)
pop_in(button, F(t_sub) - 4, 1.0, duration=8)
hidden_until(pressed, F(t_sub + 0.5))
keyframe(pressed, "scale", F(t_sub + 0.5), (1.9, 1, 0.5))
hidden_until(pressed_text, F(t_sub + 0.5))
keyframe(pressed_text, "scale", F(t_sub + 0.5), (1, 1, 1))
keyframe(sub_text, "scale", F(t_sub + 0.5) - 1, (1, 1, 1))
keyframe(sub_text, "scale", F(t_sub + 0.5), (0, 0, 0))
pulse(button, F(t_sub + 0.45), 0.9, 8)                    # the "press"
NEXT = Vector(xz((-0.75, TITLE_BASELINE - 1.42), (0, TITLE_BASELINE - 1.95)))
next_text = text("NextUp", pick("Next: how ChatGPT reads your words", "Next: how ChatGPT\nreads your words"),
                 tuple(NEXT), pick(0.24, 0.24), M.caption, align_x=pick("LEFT", "CENTER"), align_y=pick("BOTTOM_BASELINE", "CENTER"))
hidden_until(next_text, F(t_nexttime))
pop_in(next_text, F(t_nexttime), 1.0, duration=10)

COLLAPSE, POINT = F(69.2), (0, -0.05, TITLE_BASELINE - 0.3)
for i, obj in enumerate(letters + [tagline, button, next_text, card2]):
    size = END_CARD_S if obj is card2 else 1.0
    keyframe(obj, "location", COLLAPSE + i % 5, tuple(obj.location))
    keyframe(obj, "scale", COLLAPSE + i % 5, (size, size, size))
    keyframe(obj, "location", END - 6, POINT)
    keyframe(obj, "scale", END - 6, (0, 0, 0))
end_point = create_sphere("EndPoint", 0.06, M.end_dot, POINT)
hidden_until(end_point, END - 9)
keyframe(end_point, "scale", END - 5, (1.6, 1.6, 1.6))
keyframe(end_point, "scale", END, (0, 0, 0))
SHOTS += [(60.0, pick((0, 0, 0.0), (0, 0, 0.3)), pick(11.6, 11.0), (0.4, 0.2)),
          (t_gpu5, pick((0, 0, 0.0), (0, 0, 0.3)), pick(11.8, 11.0), (0.0, 0.0)),
          (69.2, pick((0, 0, 0.0), (0, 0, 0.3)), pick(11.2, 10.6), (0.0, 0.0)),
          (tl.seconds, pick((0, 0, 0.0), (0, 0, 0.3)), pick(10.8, 10.2), (0.0, 0.0))]

# =============================================================================
# Camera, labels, stars, markers
# =============================================================================
for seconds, look_at, distance, orbit in SHOTS:
    rig.shot(min(F(seconds), END), look_at, distance, orbit, LABEL_SPACE and seconds < 60)
for body, t_in, t_out in LABELS:
    rig.label(body, F(t_in), F(t_out), M.label, M.underline)

add_starfield(END, M.star, count=26, radius=(0.025, 0.05))
add_beat_markers(scene, tl, extra=[("easter egg", EGG_FRAME)])
scene.frame_set(1)
print(f"Episode 03 built ({'portrait' if PORTRAIT else 'landscape'}): {END} frames, egg at {EGG_FRAME}")
