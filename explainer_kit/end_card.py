"""End cards for Shorts: "Part 1 of 4 / Follow for part 2" in the channel style, as PNG stills.

Runs in a fresh Blender (see explainer_pipeline.blender.render_end_cards)::

    blender -b --python-expr "...main()" -- OUT_DIR '[["Part 1 of 4", "Follow for", "part 2 →"], ...]' 1080 1920
"""

import json
import math
import sys

import bpy

from . import palette
from .materials import emission_material
from .scene import add_glow, configure_render, reset_scene
from .shapes import create_polyline, create_rect, create_text, measure, rounded_rect_points


def render_cards(out_dir, cards, width, height):
    scene = reset_scene()
    configure_render(scene, 30, 1, (width, height), motion_blur=False)
    add_glow(scene, strength=0.3, size=0.35, threshold=1.0)
    camera_data = bpy.data.cameras.new("CardCamera")
    camera = bpy.data.objects.new("CardCamera", camera_data)
    scene.collection.objects.link(camera)
    camera.location = (0, -10, 0)
    camera.rotation_euler = (math.pi / 2, 0, 0)
    scene.camera = camera
    half_w = 10 * camera_data.sensor_width / camera_data.lens / 2 * min(width, height) / max(width, height)

    white = emission_material("CardWhite", palette.WHITE, 0.95)
    cyan = emission_material("CardCyan", palette.CYAN, 1.0)
    grey = emission_material("CardGrey", palette.SOFT_GREY, 0.9)
    magenta = emission_material("CardMagenta", palette.MAGENTA, 1.6)
    scene.render.image_settings.file_format = "PNG"
    for i, (top, middle, bottom) in enumerate(cards, start=1):
        for obj in [o for o in scene.objects if o.name.startswith("Card_")]:
            bpy.data.objects.remove(obj, do_unlink=True)
        for name, body, z, size, mat in (("Card_Top", top, 1.3, 0.32, grey), ("Card_Middle", middle, 0.45, 0.6, white),
                                         ("Card_Bottom", bottom, -0.35, 0.6, cyan)):
            text = create_text(name, body, (0, 0, z), size, mat)
            if measure(text).x > half_w * 1.35:                 # keep long lines inside the frame
                text.data.size *= half_w * 1.35 / measure(text).x
        create_polyline("Card_Frame", [rounded_rect_points(half_w * 1.6, 4.1, 0.25)], magenta, 0.03,
                        location=(0, 0.1, 0.05))
        create_rect("Card_Line", half_w * 1.1, 0.025, magenta, (0, 0, -1.0))
        create_text("Card_Channel", "AI/ML Explainer", (0, 0, -1.45), 0.24, white)
        scene.render.filepath = f"{out_dir}/card_{i}.png"
        bpy.ops.render.render(write_still=True)


def main():
    out_dir, cards, width, height = sys.argv[sys.argv.index("--") + 1:][:4]
    render_cards(out_dir, json.loads(cards), int(width), int(height))
