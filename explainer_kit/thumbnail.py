"""YouTube thumbnail: one still of an episode's own scene, reframed, with big title text.

Runs inside Blender after the episode's scene.py has built the scene::

    blender -b -P episodes/NN/scene.py --python-expr "from explainer_kit.thumbnail import main; main()" \\
        -- episodes/NN renders/NN/thumbnail.jpg

(`explainer thumbnail NN` does this.) Everything comes from ``[thumbnail]`` in episode.toml::

    [thumbnail]
    beat = 2                  # moment to freeze: a beat and how far into it (0..1),
    fraction = 0.97           # or seconds = 11.4
    look_at = [-4.3, 0, 0]    # reframe: the camera looks here from `distance` away,
    distance = 10.5           # offset by `orbit` (x, z) for a slight 3D angle
    orbit = [0.6, 0.3]
    hide = ["PixelCallout"]   # objects to leave out (with their children)
    badge = "PART 1"          # small magenta tag above the text
    lines = ["YOUR FACE", "= NUMBERS"]
    highlight = 1             # this line is cyan, the others white
    side = "left"             # text half: left or right
"""

import math
import sys

import bpy

from . import palette
from .materials import emission_material
from .shapes import create_rect, create_text, measure
from .timeline import Timeline

SIZE = (1280, 720)                  # YouTube's recommended thumbnail size (under 2 MB as JPEG)
DEPTH = 3.0                         # text distance in front of the camera


def _frame_seconds(tl, cfg):
    if "seconds" in cfg:
        return float(cfg["seconds"])
    beat = int(cfg.get("beat", 1))
    return tl.start(beat) + float(cfg.get("fraction", 0.5)) * (tl.end(beat) - tl.start(beat))


def _hidden(obj, names):
    while obj is not None:
        if obj.name in names or obj.name.startswith("Label_"):
            return True
        obj = obj.parent
    return False


def _reframe(scene, cfg):
    camera = scene.camera
    target = next(c.target for c in camera.constraints if c.type == "TRACK_TO")
    camera.animation_data_clear()
    target.animation_data_clear()
    x, y, z = cfg.get("look_at", (0, 0, 0))
    ox, oz = cfg.get("orbit", (0, 0))
    target.location = (x, y, z)
    camera.location = (x + ox, y - float(cfg.get("distance", 12)), z + oz)


def _fit(text, max_width):
    width = measure(text).x
    if width > max_width:
        text.data.size *= max_width / width


def _add_text(scene, cfg):
    camera = scene.camera
    half_w = DEPTH * camera.data.sensor_width / camera.data.lens / 2
    half_h = half_w * SIZE[1] / SIZE[0]
    left = cfg.get("side", "left") == "left"
    margin = half_w * 0.09
    x = -half_w + margin if left else margin * 0.5
    max_width = half_w - margin * 1.5
    white = emission_material("ThumbWhite", palette.WHITE, 1.0)
    cyan = emission_material("ThumbCyan", palette.CYAN, 1.0)
    ink = emission_material("ThumbInk", palette.INK, 1.0)
    magenta = emission_material("ThumbMagenta", palette.MAGENTA, 1.0)

    lines = cfg.get("lines", [])
    size = half_h * 0.36
    line_height = size * 1.12
    top = line_height * len(lines) / 2 + half_h * 0.05      # block is centred, a bit above middle
    if cfg.get("badge"):
        badge_size = size * 0.42
        badge = create_text("Thumb_Badge", cfg["badge"], (x + badge_size * 0.35, top + badge_size * 0.6, -DEPTH),
                            badge_size, ink, camera, align_x="LEFT", align_y="BOTTOM_BASELINE", face_camera=False)
        dims = measure(badge)
        plate = create_rect("Thumb_BadgePlate", 1, 1, magenta,
                            (x + dims.x / 2 + badge_size * 0.35, top + badge_size * 0.95, -DEPTH - 0.01), camera)
        plate.rotation_euler = (math.pi / 2, 0, 0)
        plate.scale = (dims.x + badge_size * 0.7, 1, badge_size * 1.45)
    for i, body in enumerate(lines):
        material = cyan if i == cfg.get("highlight", -1) else white
        text = create_text(f"Thumb_Line{i}", body, (x, top - (i + 1) * line_height, -DEPTH), size, material,
                           camera, align_x="LEFT", align_y="BOTTOM_BASELINE", face_camera=False)
        text.data.extrude = 0.004
        _fit(text, max_width)


def make_thumbnail(episode_dir, out_path):
    scene = bpy.context.scene
    tl = Timeline.from_episode(str(episode_dir))
    cfg = tl.config.get("thumbnail", {})
    scene.frame_set(tl.frame(_frame_seconds(tl, cfg)))
    names = set(cfg.get("hide", []))
    for obj in scene.objects:
        if _hidden(obj, names):
            obj.hide_render = True
    _reframe(scene, cfg)
    _add_text(scene, cfg)

    render = scene.render
    render.resolution_x, render.resolution_y = SIZE
    render.resolution_percentage = 100
    for owner in (render, scene.eevee):
        if hasattr(owner, "use_motion_blur"):
            owner.use_motion_blur = False
    try:
        render.image_settings.media_type = "IMAGE"          # Blender 5.x
    except (AttributeError, TypeError):
        pass
    render.image_settings.file_format = "JPEG"
    render.image_settings.quality = 92
    render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print("Thumbnail written:", out_path)


def main():
    episode_dir, out_path = sys.argv[sys.argv.index("--") + 1:][:2]
    make_thumbnail(episode_dir, out_path)
