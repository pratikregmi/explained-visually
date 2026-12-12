"""
60-second looping AI-channel intro for Blender (4.2+ / 5.x)
-----------------------------------------------------------
HOW TO USE
1. Open Blender -> Scripting tab -> New -> paste this file -> Run Script.
2. Press Numpad 0 to look through the camera, Space to play.
3. Render -> Render Animation (Ctrl+F12). The MP4 is saved next to your
   .blend file (or in /tmp if the file isn't saved). Set the output path
   under Output Properties.

STORY (30 fps, 1800 frames)
  0-8s    a single glowing spark pulses like a heartbeat
  8-20s   the spark bursts into a neural network: nodes pop in, links grow
  20-32s  signal pulses race through the network, layers light up in waves
  32-44s  the network folds into a rotating wireframe "AI core" with rings
  44-54s  your channel name pops in letter by letter, then the tagline
  54-60s  everything collapses back into the spark: the last frame matches
          the first, so it loops seamlessly

REWATCH HOOKS BUILT IN
  * Seamless loop: viewers often don't notice where it restarts.
  * Hidden easter egg: a message flashes for 4 frames (~0.13 s) behind the
    core. People pause and scrub to find it, then say so in the comments.
  * Beat markers: strong moments land on the frames listed in BEATS, so you
    can line them up with the drops in a music track.
  * Stars that look the same after a 90-degree turn, so the background
    loops cleanly too.
"""

import bpy
import math
import random
from mathutils import Vector

# ------------------------------------------------------------------ settings
CHANNEL_NAME = "AI/ML Explainer"           # <- your channel name
TAGLINE      = "AI, explained visually"
EASTER_EGG   = "YOU FOUND IT - COMMENT 42"
FPS          = 30
SECONDS      = 60
RES          = (1920, 1080)
SEED         = 7

ACCENT  = (0.10, 0.75, 1.00, 1)       # cyan
ACCENT2 = (1.00, 0.25, 0.85, 1)       # magenta
WHITE   = (1.00, 1.00, 1.00, 1)

def s(sec):                           # seconds -> frame
    return int(round(sec * FPS)) + 1

END = s(SECONDS) - 1                  # 1800
BEATS = [s(8), s(20), s(32), s(44), s(48), s(54)]
random.seed(SEED)

# ------------------------------------------------------------------ helpers
def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.curves,
                 bpy.data.cameras, bpy.data.lights):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)

def set_interp(kind):
    """Interpolation for new keyframes ('BEZIER', 'LINEAR', 'CONSTANT')."""
    bpy.context.preferences.edit.keyframe_new_interpolation_type = kind

def key(obj, path, frame, value):
    setattr(obj, path, value)
    obj.keyframe_insert(data_path=path, frame=frame)

def emission_mat(name, color, strength, use_object_color=False):
    """Emission material. With use_object_color the brightness follows
    obj.color, so each object can flash on its own with one material."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    if use_object_color:
        info = nt.nodes.new("ShaderNodeObjectInfo")
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = strength
        # obj.color red channel is used as a 0..1 brightness dial
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(info.outputs["Color"], sep.inputs[0])
        nt.links.new(sep.outputs[0], mul.inputs[0])
        nt.links.new(mul.outputs[0], em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return mat

def sphere(name, loc, radius, mat, segments=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=segments // 2,
                                         radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o

def link_cylinder(name, a, b, radius, mat):
    """Cylinder with its base at a, pointing at b. scale.z == length."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=radius, depth=1, location=a)
    o = bpy.context.active_object
    o.name = name
    for v in o.data.vertices:          # move base to the origin
        v.co.z += 0.5
    d = Vector(b) - Vector(a)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.data.materials.append(mat)
    return o, d.length

def pop_in(obj, frame, size=1.0, dur=8):
    """0 -> overshoot -> settle. Feels 'satisfying' on a beat."""
    key(obj, "scale", frame - 1, (0, 0, 0))
    key(obj, "scale", frame + int(dur * 0.6), (size * 1.25,) * 3)
    key(obj, "scale", frame + dur, (size,) * 3)

def shrink_to(obj, frame_from, frame_to, target=(0, 0, 0)):
    key(obj, "scale", frame_from, tuple(obj.scale))
    key(obj, "scale", frame_to, (0, 0, 0))
    key(obj, "location", frame_from, tuple(obj.location))
    key(obj, "location", frame_to, target)

def flash(obj, frame, peak=1.0, rest=0.25, rise=2, fall=10):
    key(obj, "color", frame - rise, (rest, 0, 0, 1))
    key(obj, "color", frame, (peak, 0, 0, 1))
    key(obj, "color", frame + fall, (rest, 0, 0, 1))

# ------------------------------------------------------------------ scene setup
clear_scene()
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, END
scene.render.fps = FPS
scene.render.resolution_x, scene.render.resolution_y = RES
scene.render.resolution_percentage = 100

for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        pass
try:                                    # Blender 4.1 and older
    scene.eevee.use_bloom = True
    scene.eevee.bloom_intensity = 0.08
except AttributeError:
    pass
try:
    scene.eevee.taa_render_samples = 32
except AttributeError:
    pass

world = scene.world or bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.004, 0.006, 0.015, 1)
bg.inputs[1].default_value = 1.0
scene.view_settings.view_transform = "AgX" if "AgX" in [
    i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items
] else "Filmic"
try:
    scene.view_settings.look = "AgX - Punchy"
except TypeError:
    pass

# output: H.264 MP4 (falls back to PNG frames if this Blender lacks FFmpeg API)
scene.render.filepath = "//intro_" if bpy.data.filepath else "/tmp/intro_"
try:
    try:
        scene.render.image_settings.media_type = "VIDEO"   # Blender 5.x
    except AttributeError:
        pass
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
except (TypeError, AttributeError):
    scene.render.image_settings.file_format = "PNG"

# glow via compositor (works in Eevee Next and Cycles); skipped if API differs
def add_glow():
    try:
        if hasattr(scene, "compositing_node_group"):      # Blender 5.x
            tree = bpy.data.node_groups.new("Glow", "CompositorNodeTree")
            scene.compositing_node_group = tree
            gin = tree.nodes.new("NodeGroupInput")
            gout = tree.nodes.new("NodeGroupOutput")
            tree.interface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
            tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            rl = tree.nodes.new("CompositorNodeRLayers")
            src, dst = rl.outputs["Image"], gout.inputs[0]
        else:
            scene.use_nodes = True
            tree = scene.node_tree
            tree.nodes.clear()
            rl = tree.nodes.new("CompositorNodeRLayers")
            comp = tree.nodes.new("CompositorNodeComposite")
            src, dst = rl.outputs["Image"], comp.inputs["Image"]
        glare = tree.nodes.new("CompositorNodeGlare")
        for attr, val in (("glare_type", "FOG_GLOW"), ("quality", "HIGH"), ("size", 8)):
            try:
                setattr(glare, attr, val)
            except (AttributeError, TypeError):
                pass
        for name, val in (("Type", "Bloom"), ("Strength", 0.6), ("Size", 0.6)):
            if name in glare.inputs:
                try:
                    glare.inputs[name].default_value = val
                except (TypeError, AttributeError):
                    pass
        tree.links.new(src, glare.inputs[0])
        tree.links.new(glare.outputs[0], dst)
    except Exception as e:                                # keep going without glow
        print("Glow skipped:", e)

add_glow()

# materials
m_spark = emission_mat("Spark", WHITE, 40)
m_node  = emission_mat("Node", ACCENT, 30, use_object_color=True)
m_link  = emission_mat("Link", ACCENT, 3)
m_pulse = emission_mat("Pulse", ACCENT2, 60)
m_core  = emission_mat("Core", ACCENT, 8)
m_ring  = emission_mat("Ring", ACCENT2, 12)
m_text  = emission_mat("Text", WHITE, 6)
m_tag   = emission_mat("Tag", ACCENT, 5)
m_star  = emission_mat("Star", (0.7, 0.85, 1, 1), 4)
m_egg   = emission_mat("Egg", ACCENT2, 3)

set_interp("BEZIER")

# ------------------------------------------------------------------ 1. spark
spark = sphere("Spark", (0, 0, 0), 0.12, m_spark, segments=32)
key(spark, "scale", 1, (1, 1, 1))
for t in (1.5, 3.0, 4.5, 6.0):                 # heartbeat pulses
    f = s(t)
    key(spark, "scale", f, (1, 1, 1))
    key(spark, "scale", f + 4, (1.9, 1.9, 1.9))
    key(spark, "scale", f + 12, (1, 1, 1))
key(spark, "scale", s(7.6), (1, 1, 1))
key(spark, "scale", s(8), (3.5, 3.5, 3.5))     # BEAT: burst
key(spark, "scale", s(8) + 5, (0, 0, 0))
# reappears for the loop ending
key(spark, "scale", s(57.5), (0, 0, 0))
key(spark, "scale", s(58.6), (1.6, 1.6, 1.6))
key(spark, "scale", END, (1, 1, 1))

# ------------------------------------------------------------------ 2. network
LAYERS = [4, 6, 6, 3]
X_GAP, Y_GAP = 2.2, 0.8
layers = []
for li, n in enumerate(LAYERS):
    col = []
    x = (li - (len(LAYERS) - 1) / 2) * X_GAP
    for ni in range(n):
        y = 0.0
        z = (ni - (n - 1) / 2) * Y_GAP
        node = sphere(f"Node_{li}_{ni}", (x, y, z), 0.16, m_node)
        node.color = (0.25, 0, 0, 1)
        col.append(node)
    layers.append(col)

# nodes fly out of the spark and pop in, layer by layer
for li, col in enumerate(layers):
    for ni, node in enumerate(col):
        f = s(8) + li * 6 + ni * 2
        home = tuple(node.location)
        key(node, "location", f - 1, (0, 0, 0))
        key(node, "location", f + 10, home)
        pop_in(node, f, 1.0, dur=10)
        node.keyframe_insert("color", frame=1)

# links grow between layers
links = []
for li in range(len(layers) - 1):
    for a in layers[li]:
        for b in layers[li + 1]:
            cyl, length = link_cylinder(f"Link_{a.name}_{b.name}",
                                        a.location, b.location, 0.012, m_link)
            f = s(12) + li * 20 + random.randint(0, 25)
            key(cyl, "scale", f - 1, (1, 1, 0))
            key(cyl, "scale", f + 15, (1, 1, length))
            links.append((cyl, a, b, length))

# ------------------------------------------------------------------ 3. signal pulses
set_interp("LINEAR")
WAVES = [s(20), s(24), s(28)]
pulse_count = 0
for wi, w in enumerate(WAVES):
    for li in range(len(layers) - 1):
        t0 = w + li * 18                       # each layer hop takes 18 frames
        chosen = [l for l in links if l[1] in layers[li]]
        random.shuffle(chosen)
        for cyl, a, b, _ in chosen[: 8 + wi * 3]:
            p = sphere(f"Pulse_{pulse_count}", a.location, 0.05, m_pulse, segments=12)
            pulse_count += 1
            key(p, "scale", t0 - 1, (0, 0, 0))
            key(p, "scale", t0, (1, 1, 1))
            key(p, "location", t0, tuple(a.location))
            key(p, "location", t0 + 18, tuple(b.location))
            key(p, "scale", t0 + 18, (1, 1, 1))
            key(p, "scale", t0 + 19, (0, 0, 0))
    # each layer lights up as the wave reaches it
set_interp("BEZIER")
for w in WAVES:
    for li, col in enumerate(layers):
        for node in col:
            flash(node, w + li * 18 + 1, peak=1.0)

# ------------------------------------------------------------------ 4. fold into the AI core
CORE_R = 1.6
golden = math.pi * (3 - math.sqrt(5))
all_nodes = [n for col in layers for n in col]
for i, node in enumerate(all_nodes):         # spread nodes evenly on a sphere
    y = 1 - (i / (len(all_nodes) - 1)) * 2
    r = math.sqrt(1 - y * y)
    th = golden * i
    target = Vector((math.cos(th) * r, y, math.sin(th) * r)) * CORE_R
    key(node, "location", s(33), tuple(node.location))
    key(node, "location", s(36), tuple(target))
    key(node, "scale", s(36), (1, 1, 1))
    key(node, "scale", s(36.3), (0.7, 0.7, 0.7))
for cyl, a, b, length in links:              # links retract
    key(cyl, "scale", s(32.5), (1, 1, length))
    key(cyl, "scale", s(34.5), (1, 1, 0))

bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=CORE_R * 0.95, location=(0, 0, 0))
core = bpy.context.active_object
core.name = "Core"
core.data.materials.append(m_core)
wire = core.modifiers.new("Wire", "WIREFRAME")
wire.thickness = 0.02
pop_in(core, s(34.5), 1.0, dur=14)

rings = []
for i, (rx, ry) in enumerate(((70, 0), (-40, 50), (20, -65))):
    bpy.ops.mesh.primitive_torus_add(major_radius=CORE_R * (1.35 + 0.18 * i),
                                     minor_radius=0.015, major_segments=96, minor_segments=8)
    ring = bpy.context.active_object
    ring.name = f"Ring_{i}"
    ring.data.materials.append(m_ring)
    ring.rotation_euler = (math.radians(rx), math.radians(ry), 0)
    pop_in(ring, s(35.5) + i * 6, 1.0, dur=12)
    rings.append(ring)

# a parent empty spins the core group; linear so it doesn't stall
bpy.ops.object.empty_add(location=(0, 0, 0))
spin = bpy.context.active_object
spin.name = "CoreSpin"
for o in [core] + all_nodes:
    o.parent = spin
set_interp("LINEAR")
key(spin, "rotation_euler", s(33), (0, 0, 0))
key(spin, "rotation_euler", END, (0, 0, math.radians(300)))
for i, ring in enumerate(rings):              # each ring spins on its own axis
    base = ring.rotation_euler.copy()
    key(ring, "rotation_euler", s(35), tuple(base))
    key(ring, "rotation_euler", END,
        (base.x, base.y, base.z + math.radians(540 * (1 if i % 2 else -1))))
set_interp("BEZIER")

# core breathes on the beats
for f in (s(40), s(44), s(48)):
    key(core, "scale", f - 3, (1, 1, 1))
    key(core, "scale", f, (1.08, 1.08, 1.08))
    key(core, "scale", f + 8, (1, 1, 1))
    for node in all_nodes:
        flash(node, f, peak=1.0, rest=0.3)

# ------------------------------------------------------------------ hidden easter egg
bpy.ops.object.text_add(location=(0, 3.5, 0.2))
egg = bpy.context.active_object
egg.name = "EasterEgg"
egg.data.body = EASTER_EGG
egg.data.align_x = "CENTER"
egg.data.size = 0.45
egg.rotation_euler = (math.radians(90), 0, 0)
egg.data.materials.append(m_egg)
for f, hidden in ((1, True), (s(41.2), False), (s(41.2) + 4, True)):  # 4 frames only
    key(egg, "hide_render", f, hidden)
    key(egg, "hide_viewport", f, hidden)

# ------------------------------------------------------------------ 5. title
TITLE_Z = -2.2
letters = []
cursor = 0.0
SIZE = 0.9
for ch in CHANNEL_NAME:
    if ch == " ":
        cursor += SIZE * 0.45
        continue
    bpy.ops.object.text_add(location=(0, -1.8, TITLE_Z))
    t = bpy.context.active_object
    t.name = f"Letter_{ch}_{len(letters)}"
    t.data.body = ch
    t.data.size = SIZE
    t.data.extrude = 0.06
    t.data.bevel_depth = 0.01
    t.data.align_x = "CENTER"
    t.data.align_y = "BOTTOM_BASELINE"      # shared baseline for mixed case
    t.location.z = TITLE_Z - SIZE * 0.35
    t.rotation_euler = (math.radians(90), 0, 0)
    t.data.materials.append(m_text)
    bpy.context.view_layer.update()
    w = max(t.dimensions.x, SIZE * 0.18)
    t["w"] = w
    cursor += w / 2
    t["cx"] = cursor
    cursor += w / 2 + SIZE * 0.05
    letters.append(t)
offset = cursor / 2
for i, t in enumerate(letters):
    t.location.x = t["cx"] - offset
    f = s(44) + i * 3
    final = tuple(t.location)
    key(t, "location", f - 1, (final[0], final[1], final[2] - 0.6))
    key(t, "location", f + 9, final)
    pop_in(t, f, 1.0, dur=9)

bpy.ops.object.text_add(location=(0, -1.8, TITLE_Z - 0.85))
tag = bpy.context.active_object
tag.name = "Tagline"
tag.data.body = TAGLINE
tag.data.size = 0.32
tag.data.align_x = "CENTER"
tag.data.align_y = "CENTER"
tag.rotation_euler = (math.radians(90), 0, 0)
tag.data.materials.append(m_tag)
pop_in(tag, s(48), 1.0, dur=12)               # BEAT

# ------------------------------------------------------------------ 6. collapse back to the spark
COLLAPSE_A, COLLAPSE_B = s(54), s(57.5)
for t in letters + [tag]:
    shrink_to(t, COLLAPSE_A + random.randint(0, 10), COLLAPSE_B - 15)
for ring in rings:
    key(ring, "scale", COLLAPSE_A, (1, 1, 1))
    key(ring, "scale", COLLAPSE_B - 10, (0, 0, 0))
key(core, "scale", COLLAPSE_A + 5, (1, 1, 1))
key(core, "scale", COLLAPSE_B, (0, 0, 0))
for node in all_nodes:
    loc = node.location.copy()
    key(node, "location", COLLAPSE_A + 10, tuple(loc))
    key(node, "location", COLLAPSE_B, (0, 0, 0))
    key(node, "scale", COLLAPSE_B - 3, (0.7, 0.7, 0.7))
    key(node, "scale", COLLAPSE_B, (0, 0, 0))

# ------------------------------------------------------------------ stars (loop-safe)
bpy.ops.object.empty_add(location=(0, 0, 0))
sky = bpy.context.active_object
sky.name = "StarField"
base_stars = []
for _ in range(60):
    d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.6, 0.6))).normalized()
    base_stars.append((d * random.uniform(18, 30), random.uniform(0.02, 0.06)))
for k in range(4):                            # 4-fold copies -> identical after 90 degrees
    ang = k * math.pi / 2
    for i, (p, r) in enumerate(base_stars):
        rp = Vector((p.x * math.cos(ang) - p.y * math.sin(ang),
                     p.x * math.sin(ang) + p.y * math.cos(ang), p.z))
        st = sphere(f"Star_{k}_{i}", rp, r, m_star, segments=8)
        st.parent = sky
set_interp("LINEAR")
key(sky, "rotation_euler", 1, (0, 0, 0))
key(sky, "rotation_euler", END, (0, 0, math.radians(90)))
set_interp("BEZIER")

# ------------------------------------------------------------------ camera
bpy.ops.object.empty_add(location=(0, 0, 0))
target = bpy.context.active_object
target.name = "CamTarget"
bpy.ops.object.camera_add(location=(0, -9, 0.5))
cam = bpy.context.active_object
scene.camera = cam
cam.data.lens = 35
track = cam.constraints.new("TRACK_TO")
track.target = target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"

CAM_KEYS = [                                   # (second, location, target)
    (0,    (0, -4.0, 0.3),   (0, 0, 0)),       # close on the spark
    (7.5,  (0, -3.2, 0.2),   (0, 0, 0)),       # slow push-in
    (9,    (0, -10, 1.0),    (0, 0, 0)),       # BEAT: pull back for the burst
    (20,   (3, -9.5, 2.0),   (0, 0, 0)),
    (32,   (-4, -8.5, 1.5),  (0, 0, 0)),       # drift across while pulses run
    (38,   (0, -7.5, 1.2),   (0, 0, 0)),       # frame the core
    (44,   (0, -12.5, -0.3), (0, 0, -0.35)),   # pull back to make room for title
    (53,   (0, -11.5, -0.3), (0, 0, -0.35)),
    (57.5, (0, -4.6, 0.3),   (0, 0, 0)),       # rush back in to the spark
    (60,   (0, -4.0, 0.3),   (0, 0, 0)),       # == frame 1 -> seamless loop
]
for sec, loc, tgt in CAM_KEYS:
    f = END if sec == 60 else s(sec)
    key(cam, "location", f, loc)
    key(target, "location", f, tgt)

# timeline markers so you can sync music beats
for i, f in enumerate(BEATS):
    scene.timeline_markers.new(f"beat_{i+1}", frame=f)

scene.frame_set(1)
print(f"Intro built: {END} frames, {pulse_count} pulses, {len(links)} links.")
