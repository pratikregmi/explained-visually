"""A tracking camera with timed shots, and on-screen labels that ride on it."""

import math

import bpy

from .animation import keyframe, pop_in, pop_out
from .shapes import create_empty, create_rect, create_text, link_object, measure


class CameraRig:
    """Camera that always looks at a target empty.

    A shot keys both: ``look_at`` is the point of interest, ``distance`` how far
    back the camera is, ``orbit`` an (x, z) sideways/vertical offset that gives
    the slight 3D angle and parallax. With ``label_space`` the framing moves the
    content down a little to leave room for the label at the top.
    """

    LABEL_SPACE = 0.09            # fraction of the frame height kept for labels

    def __init__(self, scene, lens=50, name="Camera"):
        data = bpy.data.cameras.new(name)
        data.lens = lens
        data.clip_end = 300
        self.scene = scene
        self.camera = link_object(bpy.data.objects.new(name, data))
        self.target = create_empty(name + "Target")
        track = self.camera.constraints.new("TRACK_TO")
        track.target = self.target
        track.track_axis = "TRACK_NEGATIVE_Z"
        track.up_axis = "UP_Y"
        scene.camera = self.camera

    def visible_height(self, distance):
        """Height of the world visible at ``distance`` (for 16:9 or any aspect)."""
        render = self.scene.render
        aspect = render.resolution_y / render.resolution_x
        return distance * self.camera.data.sensor_width * aspect / self.camera.data.lens

    def shot(self, frame, look_at, distance, orbit=(0.0, 0.0), label_space=True):
        x, y, z = look_at
        shift = self.LABEL_SPACE * self.visible_height(distance) if label_space else 0.0
        keyframe(self.target, "location", frame, (x, y, z + shift))
        keyframe(self.camera, "location", frame, (x + orbit[0], y - distance, z + shift + orbit[1]))

    def label(self, body, frame_in, frame_out, text_material, underline_material,
              size=0.11, height=0.40, depth=3.0, name=None):
        """Title-style label at the top of the frame with a growing underline."""
        name = name or "Label_" + "".join(ch for ch in body if ch.isalnum())[:16]
        text = create_text(name, body, (0, height, -depth), size, text_material, self.camera,
                           align_y="BOTTOM_BASELINE", face_camera=False)
        width = measure(text).x + 0.08
        bar = create_rect(name + "_Underline", 1, 1, underline_material, (0, height - 0.025, -depth), self.camera)
        bar.rotation_euler = (math.pi / 2, 0, 0)          # face the camera
        pop_in(text, frame_in, 1.0, duration=8)
        keyframe(bar, "scale", frame_in + 1, (0, 1, 0.007))
        keyframe(bar, "scale", frame_in + 12, (width, 1, 0.007))
        pop_out(text, frame_out - 5, 5)
        pop_out(bar, frame_out - 5, 5)
        return text, bar
