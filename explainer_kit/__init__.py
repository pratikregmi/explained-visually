"""explainer_kit: the Blender-side toolkit for Explained Visually episodes.

Runs inside Blender (it imports ``bpy``). Episode scenes import it like this::

    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
    from explainer_kit import animation, camera, materials, palette, scene, shapes
    from explainer_kit.timeline import Timeline

Modules
    palette    channel colors and fonts
    materials  emission materials (the neon look)
    shapes     rectangles, text, neon strokes, pixel grids, spheres
    animation  keyframes and motion helpers (pop in/out, pulse, move, trace)
    camera     a tracking camera rig with timed shots and on-screen labels
    scene      render settings, glow, voice-over strip, markers, starfield
    timeline   beat and word timings loaded from the episode's voice-over
"""

__version__ = "0.1.0"
