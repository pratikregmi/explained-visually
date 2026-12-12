"""Keyframe helpers. All times are frames (use Timeline.frame() to convert).

Interpolation: Blender's "new keyframe interpolation" preference is ignored in
background renders, so ``keyframe`` sets the interpolation on every key it
inserts. Use the ``interpolation`` context manager for linear or stepped keys::

    with interpolation("CONSTANT"):
        keyframe(obj, "scale", 120, (1, 1, 1))
"""

from contextlib import contextmanager

import bpy
from mathutils import Vector

_current_interpolation = "BEZIER"


def set_interpolation(kind):
    """Interpolation for keys inserted from now on: BEZIER, LINEAR or CONSTANT."""
    global _current_interpolation
    _current_interpolation = kind
    bpy.context.preferences.edit.keyframe_new_interpolation_type = kind


@contextmanager
def interpolation(kind):
    previous = _current_interpolation
    set_interpolation(kind)
    try:
        yield
    finally:
        set_interpolation(previous)


def _fcurves(datablock):
    anim = datablock.animation_data
    action = anim.action if anim else None
    if action is None:
        return []
    try:                                       # Blender 4.4+ slotted actions (only API in 5.x)
        from bpy_extras import anim_utils
        channelbag = anim_utils.action_get_channelbag_for_slot(action, anim.action_slot)
        if channelbag is not None:
            return channelbag.fcurves
    except (ImportError, AttributeError):
        pass
    return getattr(action, "fcurves", [])


def keyframe(datablock, path, frame, value):
    """Set ``datablock.<path> = value`` and key it at ``frame``.

    Works on objects and on data (e.g. a curve's bevel_factor_end).
    """
    setattr(datablock, path, value)
    datablock.keyframe_insert(data_path=path, frame=frame)
    for fcurve in _fcurves(datablock):
        if fcurve.data_path == path:
            for point in fcurve.keyframe_points:
                if abs(point.co.x - frame) < 0.5:
                    point.interpolation = _current_interpolation


def as_vector(size):
    if isinstance(size, (tuple, list, Vector)):
        return Vector(size)
    return Vector((size, size, size))


def pop_in(obj, frame, size=1.0, duration=8, overshoot=1.2):
    """Scale 0 -> overshoot -> size. ``size`` may be a number or an (x, y, z) scale."""
    final = as_vector(size)
    keyframe(obj, "scale", frame - 1, (0, 0, 0))
    keyframe(obj, "scale", frame + int(duration * 0.6), tuple(final * overshoot))
    keyframe(obj, "scale", frame + duration, tuple(final))


def pop_out(obj, frame, duration=6):
    """Shrink from the current scale to 0."""
    keyframe(obj, "scale", frame, tuple(obj.scale))
    keyframe(obj, "scale", frame + duration, (0, 0, 0))


def pulse(obj, frame, amount=1.3, duration=10):
    """A quick grow-and-settle around the current scale, to draw the eye."""
    base = Vector(obj.scale)
    keyframe(obj, "scale", frame - 1, tuple(base))
    keyframe(obj, "scale", frame + duration // 3, tuple(base * amount))
    keyframe(obj, "scale", frame + duration, tuple(base))


def move_to(obj, path, frame_from, frame_to, value):
    """Hold the current value at frame_from, arrive at ``value`` at frame_to (eased)."""
    keyframe(obj, path, frame_from, tuple(getattr(obj, path)))
    keyframe(obj, path, frame_to, value)


def flash(obj, frame, peak=1.0, rest=0.25, rise=2, fall=10):
    """Brightness flash for materials made with brightness_from_object_color."""
    keyframe(obj, "color", frame - rise, (rest, 0, 0, 1))
    keyframe(obj, "color", frame, (peak, 0, 0, 1))
    keyframe(obj, "color", frame + fall, (rest, 0, 0, 1))


def trace_stroke(curve_obj, frame_from, frame_to, start=0.0, end=1.0):
    """Draw a neon stroke on (or off) by animating its bevel end factor."""
    keyframe(curve_obj.data, "bevel_factor_end", frame_from, start)
    keyframe(curve_obj.data, "bevel_factor_end", frame_to, end)


def visible_between(obj, frame_on, frame_off, size=1.0):
    """Hard cut: the object exists only for frames [frame_on, frame_off)."""
    with interpolation("CONSTANT"):
        if frame_on > 1:
            keyframe(obj, "scale", 1, (0, 0, 0))
        keyframe(obj, "scale", frame_on, tuple(as_vector(size)))
        keyframe(obj, "scale", frame_off, (0, 0, 0))
