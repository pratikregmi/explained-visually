"""
Episode template (70 s + Shorts format). Created by `explainer new`.
One scene, two layouts: pick(landscape=..., portrait=...) for every position and size.

    explainer voice <slug>                narration -> voiceover/timings.json (one beat per slot)
    explainer stills <slug> [--vertical]  review PNGs (look at both!)
    explainer render <slug> [--vertical]  16:9 video / 9:16 version
    explainer shorts <slug>               cut the 9:16 render into 4 Shorts with end cards

Rules: every segment (0-15, 15-30, 30-45, 45-60 s) starts on a clean stage at its first frame with its
own hook, and is cleared in its last 0.3 s (clear_at). Portrait: keep content out of the top ~15%,
the bottom ~20% and the right ~12% of the frame (Shorts UI).
"""

import sys
from pathlib import Path

import bpy

EPISODE_DIR = Path(__file__).resolve().parent
REPO_ROOT = EPISODE_DIR.parents[1]
sys.path.insert(0, str(REPO_ROOT))
for _name in [m for m in sys.modules if m.startswith("explainer_kit")]:
    del sys.modules[_name]

from explainer_kit import palette                                              # noqa: E402
from explainer_kit.animation import keyframe, pop_in, pop_out, trace_stroke   # noqa: E402
from explainer_kit.camera import CameraRig                                     # noqa: E402
from explainer_kit.formats import PORTRAIT, pick, resolution                   # noqa: E402
from explainer_kit.materials import emission_material                          # noqa: E402
from explainer_kit.scene import (add_beat_markers, add_glow, add_starfield,    # noqa: E402
                                 add_voiceover, configure_render, configure_video_output,
                                 reset_scene)
from explainer_kit.shapes import create_polyline, create_text, rounded_rect_points  # noqa: E402
from explainer_kit.timeline import Timeline                                    # noqa: E402

tl = Timeline.from_episode(str(EPISODE_DIR))
F, END = tl.frame, tl.end_frame
scene = reset_scene()
configure_render(scene, tl.fps, END, resolution(tl.config.get("video", {})))
configure_video_output(scene, str(REPO_ROOT / "renders" / EPISODE_DIR.name / f"{EPISODE_DIR.name}_"))
add_glow(scene, strength=0.3, size=0.35, threshold=1.0)
add_voiceover(scene, tl.audio_path)

line = emission_material("Line", palette.CYAN, 1.8)
white = emission_material("White", palette.WHITE, 0.95)
underline = emission_material("Underline", palette.MAGENTA, 1.4)
star = emission_material("Star", palette.STAR, 0.45)


def clear_at(objs, boundary):
    for obj in objs:
        pop_out(obj, F(boundary - 0.3), 7)


# --- segment 1 example: the hook is on screen from frame 1, then a device draws itself
hook = create_text("Hook1", pick("A hook question?", "A hook\nquestion?"), (0, 0, pick(0.0, 0.4)), pick(0.6, 0.5), white)
keyframe(hook, "scale", 1, (1, 1, 1))
pop_out(hook, F(tl.start(1) + 2.0), 7)
device = create_polyline("Device", [rounded_rect_points(pick(3.0, 2.0), pick(2.0, 3.0), 0.2)], line, 0.03)
keyframe(device.data, "bevel_factor_end", 1, 0.0)
trace_stroke(device, F(tl.start(1) + 2.0), F(tl.end(1)))
clear_at([device], 15.0)

rig = CameraRig(scene)
rig.shot(1, (0, 0, 0), pick(10.0, 11.0), orbit=(1.0, 0.3), label_space=not PORTRAIT)
rig.shot(F(14.96), (0, 0, 0), pick(9.0, 10.0), label_space=not PORTRAIT)
rig.label("Hook label", F(tl.start(1) + 2.0), F(14.75), white, underline)

add_starfield(END, star, count=26, radius=(0.025, 0.05))
add_beat_markers(scene, tl)
scene.frame_set(1)
