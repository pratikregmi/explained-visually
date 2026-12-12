"""
Episode template: copy of the minimum every episode needs.
Created by `explainer new`. Replace the example beat with the real story.

    explainer voice <slug>     narration -> voiceover/timings.json
    explainer stills <slug>    review PNGs
    explainer render <slug>    full MP4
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
from explainer_kit.animation import pop_in, pop_out, trace_stroke             # noqa: E402
from explainer_kit.camera import CameraRig                                     # noqa: E402
from explainer_kit.materials import emission_material                          # noqa: E402
from explainer_kit.scene import (add_beat_markers, add_glow, add_starfield,    # noqa: E402
                                 add_voiceover, configure_render, configure_video_output,
                                 reset_scene)
from explainer_kit.shapes import create_polyline, create_text, rounded_rect_points  # noqa: E402
from explainer_kit.timeline import Timeline                                    # noqa: E402

tl = Timeline.from_episode(str(EPISODE_DIR))
F, END = tl.frame, tl.end_frame
scene = reset_scene()
configure_render(scene, tl.fps, END)
configure_video_output(scene, str(REPO_ROOT / "renders" / EPISODE_DIR.name / f"{EPISODE_DIR.name}_"))
add_glow(scene, strength=0.3, size=0.35, threshold=1.0)
add_voiceover(scene, tl.audio_path)

line = emission_material("Line", palette.CYAN, 1.8)
label_mat = emission_material("Label", palette.WHITE, 0.95)
underline = emission_material("Underline", palette.MAGENTA, 1.4)
star = emission_material("Star", palette.STAR, 0.45)

# --- beat 1 example: a device outline draws itself while the hook is spoken
device = create_polyline("Device", [rounded_rect_points(3.0, 2.0, 0.2)], line, 0.03)
trace_stroke(device, F(tl.start(1)), F(tl.end(1)))
pop_out(device, F(tl.end(max(tl.beats))), 8)

rig = CameraRig(scene)
rig.shot(1, (0, 0, 0), 10.0, orbit=(1.0, 0.3))
rig.shot(END, (0, 0, 0), 9.0)
rig.label("Hook label", F(tl.start(1)), F(tl.end(1)), label_mat, underline)

add_starfield(END, star)
add_beat_markers(scene, tl)
scene.frame_set(1)
