"""Object builders. Everything is built in the XZ plane facing a camera at -Y.

They use the data API (no bpy.ops), so building hundreds of objects is fast.
"""

import math

import bmesh
import bpy

from . import palette

# --------------------------------------------------------------------- basics

def link_object(obj, parent=None):
    bpy.context.scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def create_empty(name, location=(0, 0, 0), parent=None):
    """An empty used as a group: move/scale it to move/scale its children."""
    obj = bpy.data.objects.new(name, None)
    obj.location = location
    return link_object(obj, parent)


_quad_meshes = {}


def create_rect(name, width, height, material, location=(0, 0, 0), parent=None):
    """Flat rectangle facing the camera; its scale is (width, 1, height)."""
    if material.name not in _quad_meshes:
        mesh = bpy.data.meshes.new("Quad_" + material.name)
        mesh.from_pydata([(-.5, 0, -.5), (.5, 0, -.5), (.5, 0, .5), (-.5, 0, .5)], [], [(0, 1, 2, 3)])
        mesh.materials.append(material)
        _quad_meshes[material.name] = mesh
    obj = bpy.data.objects.new(name, _quad_meshes[material.name])
    obj.location = location
    obj.scale = (width, 1, height)
    return link_object(obj, parent)


def create_sphere(name, radius, material, location=(0, 0, 0), parent=None, segments=16):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=max(4, segments // 2), radius=radius)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    return link_object(obj, parent)

# --------------------------------------------------------------------- text

_fonts = {}


def _font(filename):
    if filename not in _fonts:
        path = palette.find_font(filename)
        _fonts[filename] = bpy.data.fonts.load(path, check_existing=True) if path else None
    return _fonts[filename]


def create_text(name, body, location, size, material, parent=None,
                align_x="CENTER", align_y="CENTER", face_camera=True):
    """Text object in the channel font.

    Use align_y="BOTTOM_BASELINE" for words (mixed case shares a baseline);
    CENTER is fine for single digits. Characters the main font lacks (arrows)
    are drawn with the symbol font through Blender's per-character "bold" slot.
    With face_camera=False the text stays in its local XY plane (for HUD
    objects parented to the camera).
    """
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = body
    curve.size = size
    curve.align_x = align_x
    curve.align_y = align_y
    main, symbols = _font(palette.MAIN_FONT_FILE), _font(palette.SYMBOL_FONT_FILE)
    if main:
        curve.font = main
        if symbols and any(ch in palette.SYMBOL_CHARS for ch in body):
            curve.font_bold = symbols
            for i, ch in enumerate(body):
                if ch in palette.SYMBOL_CHARS:
                    curve.body_format[i].use_bold = True
    curve.materials.append(material)
    obj = bpy.data.objects.new(name, curve)
    obj.location = location
    if face_camera:
        obj.rotation_euler = (math.pi / 2, 0, 0)
    return link_object(obj, parent)


def measure(obj):
    """World-size dimensions (needs a depsgraph update after creation).

    Caution: the update re-evaluates animation at the current frame, so after
    this call ``obj.scale``/``obj.location`` of already-animated objects hold
    their frame values, not the last value you keyed. Pass explicit values to
    later keyframes instead of reading them back.
    """
    bpy.context.view_layer.update()
    return obj.dimensions.copy()

# --------------------------------------------------------------------- neon strokes

def create_polyline(name, strokes, material, thickness=0.03, location=(0, 0, 0), parent=None):
    """Neon line drawing. ``strokes`` is a list of [(x, z), ...] point lists.

    Every stroke is drawn together when the curve's bevel_factor_end is
    animated (animation.trace_stroke). Closed shapes repeat their first point.
    """
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = thickness
    curve.bevel_resolution = 3
    curve.bevel_factor_mapping_end = "SPLINE"
    for points in strokes:
        spline = curve.splines.new("POLY")
        spline.points.add(len(points) - 1)
        for p, (x, z) in zip(spline.points, points):
            p.co = (x, 0, z, 1)
    curve.materials.append(material)
    obj = bpy.data.objects.new(name, curve)
    obj.location = location
    return link_object(obj, parent)


def ellipse_points(cx, cz, rx, rz, segments=48, start_deg=90):
    return [(cx + rx * math.cos(math.radians(start_deg + 360 * i / segments)),
             cz + rz * math.sin(math.radians(start_deg + 360 * i / segments)))
            for i in range(segments + 1)]


def arc_points(cx, cz, radius, start_deg, end_deg, segments=24):
    return [(cx + radius * math.cos(math.radians(start_deg + (end_deg - start_deg) * i / segments)),
             cz + radius * math.sin(math.radians(start_deg + (end_deg - start_deg) * i / segments)))
            for i in range(segments + 1)]


def rounded_rect_points(width, height, radius, segments_per_corner=8, cx=0.0, cz=0.0):
    """Closed outline of a rounded rectangle, starting at the top middle."""
    hw, hh = width / 2 - radius, height / 2 - radius
    corners = ((hw, hh, 90, 0), (hw, -hh, 0, -90), (-hw, -hh, -90, -180), (-hw, hh, 180, 90))
    points = [(cx, cz + height / 2)]
    for x, z, a0, a1 in corners:
        points += arc_points(cx + x, cz + z, radius, a0, a1, segments_per_corner)
    points.append(points[0])
    return points


def corner_brackets(width, height, arm):
    """Four L-shaped corners of a box, like a camera's face-detection frame."""
    hw, hh = width / 2, height / 2
    return [[(sx * hw, sz * (hh - arm)), (sx * hw, sz * hh), (sx * (hw - arm), sz * hh)]
            for sx in (-1, 1) for sz in (-1, 1)]

# --------------------------------------------------------------------- pixel grids

def create_pixel_grid(name, rows, pitch, on_material, off_material=None,
                      location=(0, 0, 0), parent=None, gap=0.14):
    """One mesh of square pixels from strings: '#' = on, anything else = off."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    height, width = len(rows), len(rows[0])
    half = pitch * (1 - gap) / 2
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            on = ch == "#"
            if not on and off_material is None:
                continue
            cx, cz = (c - (width - 1) / 2) * pitch, ((height - 1) / 2 - r) * pitch
            verts = [bm.verts.new((cx + dx, 0, cz + dz))
                     for dx, dz in ((-half, -half), (half, -half), (half, half), (-half, half))]
            bm.faces.new(verts).material_index = 0 if on else 1
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(on_material)
    if off_material is not None:
        mesh.materials.append(off_material)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    return link_object(obj, parent)
