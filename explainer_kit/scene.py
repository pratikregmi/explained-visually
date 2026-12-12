"""Scene-wide setup: render settings, world, glow, voice-over, markers, stars.

Every function works on Blender 4.2+ and 5.x (API differences are handled here).
"""

import math
import os
import random

import bpy
from mathutils import Vector

from . import palette
from .animation import interpolation, keyframe
from .shapes import create_empty, create_sphere


def reset_scene():
    """Empty the scene: objects, orphan data, markers and sequencer strips."""
    scene = bpy.context.scene
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for collection in (bpy.data.meshes, bpy.data.materials, bpy.data.curves,
                       bpy.data.cameras, bpy.data.lights, bpy.data.actions):
        for block in list(collection):
            if block.users == 0:
                collection.remove(block)
    scene.timeline_markers.clear()
    if scene.sequence_editor:
        strips = _strips(scene.sequence_editor)
        for strip in list(strips):
            strips.remove(strip)
    return scene


def _strips(sequence_editor):
    return sequence_editor.strips if hasattr(sequence_editor, "strips") else sequence_editor.sequences


def configure_render(scene, fps, end_frame, resolution=(1920, 1080), samples=64, motion_blur=True,
                     shutter=0.25, view="Standard", filter_size=1.15):
    """Eevee at full resolution. ``view`` "Standard" keeps the palette's exact colours (crisp, flat
    neon); "AgX" is softer and washes bright colours toward white. A smaller ``filter_size``
    gives sharper edges and text."""
    scene.frame_start, scene.frame_end = 1, end_frame
    scene.render.fps = fps
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            pass
    try:
        scene.eevee.taa_render_samples = samples
    except AttributeError:
        pass
    scene.render.filter_size = filter_size
    if motion_blur:                             # soft streaks on fast moves = cinematic
        for owner in (scene.render, scene.eevee):
            if hasattr(owner, "use_motion_blur"):
                owner.use_motion_blur = True
            if hasattr(owner, "motion_blur_shutter"):
                owner.motion_blur_shutter = shutter
    _configure_color(scene, view)


def _configure_color(scene, view="Standard"):
    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    background.inputs[0].default_value = palette.BACKGROUND
    background.inputs[1].default_value = 1.0
    transforms = [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items]
    if view == "AgX":
        scene.view_settings.view_transform = "AgX" if "AgX" in transforms else "Filmic"
        try:
            scene.view_settings.look = "AgX - Punchy"
        except TypeError:
            pass
    else:
        scene.view_settings.view_transform = view
        scene.view_settings.look = "None"


def configure_video_output(scene, output_path, with_audio=True):
    """H.264 MP4 (+ AAC audio). Falls back to PNG frames without the FFmpeg API."""
    scene.render.filepath = output_path
    try:
        try:
            scene.render.image_settings.media_type = "VIDEO"      # Blender 5.x
        except AttributeError:
            pass
        scene.render.image_settings.file_format = "FFMPEG"
        ffmpeg = scene.render.ffmpeg
        ffmpeg.format = "MPEG4"
        ffmpeg.codec = "H264"
        ffmpeg.constant_rate_factor = "PERC_LOSSLESS"     # crisp text and thin lines
        ffmpeg.ffmpeg_preset = "BEST"
        ffmpeg.gopsize = 15
        if with_audio:
            ffmpeg.audio_codec = "AAC"
            ffmpeg.audio_bitrate = 192
            ffmpeg.audio_mixrate = 48000
            ffmpeg.audio_channels = "STEREO"
    except (TypeError, AttributeError):
        scene.render.image_settings.file_format = "PNG"


def add_glow(scene, strength=0.45, size=0.5, threshold=1.0):
    """Bloom through the compositor (Blender 5.x node groups or 4.x node tree).

    Only pixels brighter than ``threshold`` glow: keep panels and text at emission
    strength <= 1 for a clean look and push lines/accents above it for a halo.
    """
    try:
        if hasattr(scene, "compositing_node_group"):            # Blender 5.x
            tree = bpy.data.node_groups.new("Glow", "CompositorNodeTree")
            scene.compositing_node_group = tree
            group_out = tree.nodes.new("NodeGroupOutput")
            tree.interface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
            tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            layers = tree.nodes.new("CompositorNodeRLayers")
            source, sink = layers.outputs["Image"], group_out.inputs[0]
        else:
            scene.use_nodes = True
            tree = scene.node_tree
            tree.nodes.clear()
            layers = tree.nodes.new("CompositorNodeRLayers")
            composite = tree.nodes.new("CompositorNodeComposite")
            source, sink = layers.outputs["Image"], composite.inputs["Image"]
        glare = tree.nodes.new("CompositorNodeGlare")
        for attr, value in (("glare_type", "FOG_GLOW"), ("quality", "HIGH"), ("size", 7)):
            try:
                setattr(glare, attr, value)
            except (AttributeError, TypeError):
                pass
        for name, value in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", threshold),
                            ("Strength", strength), ("Size", size)):
            if name in glare.inputs:
                try:
                    glare.inputs[name].default_value = value
                except (TypeError, AttributeError):
                    pass
        tree.links.new(source, glare.inputs[0])
        tree.links.new(glare.outputs[0], sink)
    except Exception as error:                                  # keep rendering without glow
        print("Glow skipped:", error)


def add_voiceover(scene, wav_path, start_frame=1):
    """Put the voice-over in the Video Sequencer so the render carries it."""
    if not wav_path or not os.path.exists(wav_path):
        print("No voice-over found at", wav_path)
        return None
    editor = scene.sequence_editor or scene.sequence_editor_create()
    return _strips(editor).new_sound("Voiceover", wav_path, 1, start_frame)


def add_beat_markers(scene, timeline, extra=()):
    """Timeline markers at every beat (for music sync), plus (name, frame) extras."""
    for number, beat in sorted(timeline.beats.items()):
        scene.timeline_markers.new(f"B{number} {beat.title}", frame=timeline.frame(beat.start))
    for name, frame in extra:
        scene.timeline_markers.new(name, frame=frame)


def add_starfield(end_frame, material, count=40, seed=7, radius=(0.03, 0.07)):
    """Faint stars that rotate 90 degrees over the video: identical at both ends, so it loops."""
    rng = random.Random(seed)
    sky = create_empty("StarField")
    base = []
    for _ in range(count):
        direction = Vector((rng.uniform(-1, 1), rng.uniform(0.2, 1), rng.uniform(-0.6, 0.6))).normalized()
        base.append((direction * rng.uniform(20, 32), rng.uniform(*radius)))
    for quarter in range(4):
        angle = quarter * math.pi / 2
        for i, (p, radius) in enumerate(base):
            rotated = (p.x * math.cos(angle) - p.y * math.sin(angle),
                       p.x * math.sin(angle) + p.y * math.cos(angle), p.z)
            create_sphere(f"Star_{quarter}_{i}", radius, material, rotated, sky, segments=8)
    with interpolation("LINEAR"):
        keyframe(sky, "rotation_euler", 1, (0, 0, 0))
        keyframe(sky, "rotation_euler", end_frame, (0, 0, math.radians(90)))
    return sky
