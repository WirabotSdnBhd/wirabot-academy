"""Draws the moving replays that appear under the lab cells.

Students: you can ignore this file. It only draws poses that the physics has
already worked out - nothing here can change a score.

Everything that touches the model here (colours, lights, visible foot boxes) is
cosmetic.
"""

from __future__ import annotations

import io
import math
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SIZE = (400, 300)        # replay width, height in pixels
FPS = 10                 # frames per second on screen
HOLD_MS = 2000           # how long the last frame stays up before looping
COLOURS = 64             # GIF palette size

AZIMUTH, ELEVATION = 135.0, -22.0    # sees his face, and sideways tips; follows but never turns
DISTANCE = 0.52
LOOK_HEIGHT = 0.095

LINE_SPACING = 0.1                   # metres between floor lines
LINE_RANGE = (-1.0, 3.0)

_RED = (214, 40, 40)
_GREEN = (22, 130, 60)

_SKY = (205, 226, 245)
_FLOOR = (0.86, 0.89, 0.92, 1)
_FOOT_BOX = (1.0, 0.46, 0.13, 1)
_WHITE = (0.93, 0.92, 0.88, 1)
_BLUE = (0.12, 0.42, 0.80, 1)
_DARK = (0.17, 0.18, 0.21, 1)
_EYE = (0.35, 0.95, 0.90, 1)

# chart colours (matplotlib tab:blue and tab:orange), so the puppets match the graph
ASKED_COLOUR = (0.12, 0.47, 0.71, 1)
DID_COLOUR = (1.0, 0.50, 0.05, 1)


def _mesh_colour(name: str):
    """Colour a part like the real printed robot, by the name of its mesh."""
    if "eye" in name:
        return _EYE
    if name.startswith(("OLED_screen",)):
        return _DARK
    if name.startswith(("03_hip", "04_hip", "L_hip", "R_hip")) and "horn" not in name:
        return _BLUE
    if name.endswith(("_knee",)) or "horn" in name or "envelope" in name or "battery" in name:
        return _DARK
    return _WHITE


def dress(model, body_colour=None):
    """Give the model its drawing clothes. body_colour paints the whole robot one colour."""
    # even light from the camera only: a moving lamp doubles the GIF size
    model.light_active[:] = 0
    model.vis.headlight.ambient[:] = [0.62, 0.62, 0.62]
    model.vis.headlight.diffuse[:] = [0.42, 0.42, 0.42]
    for geom in range(model.ngeom):
        name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, geom) or ""
        if name == "floor":
            model.geom_rgba[geom] = _FLOOR
        elif model.geom_group[geom] == 1 and model.geom_type[geom] == mujoco.mjtGeom.mjGEOM_MESH:
            mesh = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_MESH, model.geom_dataid[geom]) or ""
            model.geom_rgba[geom] = body_colour or _mesh_colour(mesh)


def _font(size: int):
    try:
        import matplotlib

        return ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans-Bold.ttf"), size)
    except Exception:
        return ImageFont.load_default()


def _text(draw, xy, text, size, fill=(255, 255, 255), anchor="la"):
    outline = (0, 0, 0) if sum(fill) > 360 else (255, 255, 255)
    draw.text(xy, text, font=_font(size), fill=fill, stroke_width=3, stroke_fill=outline, anchor=anchor)


def _add_box(scene, pos, half_size, rgba):
    if scene.ngeom >= scene.maxgeom:
        return
    mujoco.mjv_initGeom(scene.geoms[scene.ngeom], mujoco.mjtGeom.mjGEOM_BOX,
                        np.array(half_size, float), np.array(pos, float),
                        np.eye(3).ravel(), np.array(rgba, np.float32))
    scene.ngeom += 1


def _add_arrow(scene, start, end, rgba, width=0.008):
    if scene.ngeom >= scene.maxgeom:
        return
    geom = scene.geoms[scene.ngeom]
    mujoco.mjv_initGeom(geom, mujoco.mjtGeom.mjGEOM_ARROW, np.zeros(3), np.zeros(3),
                        np.eye(3).ravel(), np.array(rgba, np.float32))
    mujoco.mjv_connector(geom, mujoco.mjtGeom.mjGEOM_ARROW, width,
                         np.array(start, float), np.array(end, float))
    scene.ngeom += 1


def _foot_boxes(model, data, scene, rgba):
    """Show the boxes the physics really stands on (they are invisible in the model file)."""
    for name in ("L_sole", "R_sole"):
        geom = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, name)
        if geom < 0 or scene.ngeom >= scene.maxgeom:
            continue
        half = model.geom_size[geom].copy()
        half[2] += 0.0006                       # a hair thicker, so the foot mesh does not flicker through
        mujoco.mjv_initGeom(scene.geoms[scene.ngeom], mujoco.mjtGeom.mjGEOM_BOX, half,
                            data.geom_xpos[geom], data.geom_xmat[geom],
                            np.array(rgba, np.float32))
        scene.ngeom += 1


def _snapshot(renderer) -> Image.Image:
    """The rendered frame, with the empty black background painted as sky."""
    pixels = renderer.render()
    pixels[(pixels == 0).all(axis=2)] = _SKY
    return Image.fromarray(pixels)


def _floor_marks(scene, normal_walk):
    """Distance lines every 10 cm, a start line, and a green line where his normal walk ends."""
    first, last = (round(v / LINE_SPACING) for v in LINE_RANGE)
    for k in range(first, last + 1):
        half_width = 0.004 if k % 5 == 0 else 0.0015
        shade = (0.25, 0.30, 0.36, 1) if k % 5 == 0 else (0.45, 0.51, 0.58, 1)
        _add_box(scene, (k * LINE_SPACING, 0, 0.0004), (half_width, 0.7, 0.0004), shade)
    _add_box(scene, (0, 0, 0.0008), (0.006, 0.7, 0.0005), (1, 1, 1, 1))
    if normal_walk:
        _add_box(scene, (normal_walk, 0, 0.0012), (0.008, 0.7, 0.0006), (0.05, 0.62, 0.25, 1))
        _add_box(scene, (normal_walk, 0.16, 0.06), (0.004, 0.004, 0.06), (0.05, 0.62, 0.25, 1))   # flag post


def project(scene, point, size):
    """Where a 3D point lands on the picture: (x, y) pixels, or None if behind the camera."""
    near, far = scene.camera[0], scene.camera[1]
    eye = (np.array(near.pos) + np.array(far.pos)) / 2
    forward, up = np.array(near.forward), np.array(near.up)
    right = np.cross(forward, up)
    offset = np.array(point, float) - eye
    depth = float(offset @ forward)
    if depth <= 0:
        return None
    half_height = (near.frustum_top - near.frustum_bottom) / (2 * near.frustum_near)
    width, height = size
    x = float(offset @ right) / depth / (half_height * width / height)
    y = float(offset @ up) / depth / half_height
    return ((x + 1) / 2 * width, (1 - y) / 2 * height)


def _speed(t: float, fell_at) -> float:
    """Playback speed: quick falls are slowed right down, later falls slow near the end."""
    if fell_at is None:
        return 1.0
    if fell_at < 1.5:
        return 0.25
    return 0.5 if t >= fell_at - 1.0 else 1.0


def _timeline(states, fps, fell_at):
    """Pick which recorded states to draw: [(state_index, playback_speed), ...]."""
    times = [t for t, _ in states]
    picks, t, index = [], times[0], 0
    while t < times[-1]:
        while index + 1 < len(times) and times[index + 1] <= t + 1e-9:
            index += 1
        speed = _speed(t, fell_at)
        picks.append((index, speed))
        t += speed / fps
    picks.append((len(times) - 1, _speed(times[-1], fell_at)))     # always end on the last pose
    return picks


def _encode(frames, durations) -> bytes:
    # one shared palette, built from several moments so the red and green labels survive
    keys = [frames[0], frames[len(frames) // 3], frames[2 * len(frames) // 3], frames[-1]]
    width, height = frames[0].size
    sheet = Image.new("RGB", (width, height * len(keys) + 40))
    for i, frame in enumerate(keys):
        sheet.paste(frame, (0, i * height))
    for i, colour in enumerate((_RED, _GREEN)):          # text colours that appear only briefly
        sheet.paste(colour, (i * width // 2, height * len(keys), (i + 1) * width // 2, height * len(keys) + 40))
    palette = sheet.quantize(colors=COLOURS)
    small = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    out = io.BytesIO()
    small[0].save(out, format="GIF", save_all=True, append_images=small[1:],
                  duration=durations, loop=0, optimize=True)
    return out.getvalue()


def render(model, states, *, shove=0.0, shove_time=2.0, fell_at=None, distance=None,
           normal_walk=None, size=None, fps=None) -> bytes:
    """Draw a recorded walk and return it as GIF bytes.

    states:   [(seconds, qpos), ...] as recorded by run()
    fell_at:  seconds, or None if he stayed up
    distance: the scored distance; the readout stops there once he has fallen

    Raises if this machine cannot draw offscreen - the caller decides what to do.
    """
    size, fps = size or SIZE, fps or FPS
    if not states:
        raise ValueError("nothing recorded to draw")
    dress(model)
    data = mujoco.MjData(model)
    camera = mujoco.MjvCamera()
    camera.azimuth, camera.elevation, camera.distance = AZIMUTH, ELEVATION, DISTANCE

    renderer = mujoco.Renderer(model, height=size[1], width=size[0])
    frames, durations = [], []
    try:
        look = np.array(states[0][1][:2], float)
        for index, speed in _timeline(states, fps, fell_at):
            t, qpos = states[index]
            down = fell_at is not None and t >= fell_at - 1e-9
            data.qpos[:] = qpos
            look += (np.array(qpos[:2], float) - look) * min(1.0, 6.0 * speed / fps)
            model.light_pos[0] = [qpos[0] + 0.2, qpos[1] - 0.3, 0.8]
            mujoco.mj_forward(model, data)
            camera.lookat[:] = [look[0], look[1], LOOK_HEIGHT]
            renderer.update_scene(data, camera=camera)
            scene = renderer.scene
            _floor_marks(scene, normal_walk)
            _foot_boxes(model, data, scene, _FOOT_BOX)

            shoving = bool(shove) and shove_time <= t < shove_time + 0.6
            if shoving:
                w, x, y, z = qpos[3:7]
                # the kick rolls his top towards body -y (for a positive shove)
                side = np.array([2 * (x * y - w * z), 1 - 2 * (x * x + z * z), 0.0])
                side *= -1.0 if shove > 0 else 1.0
                head = np.array([qpos[0], qpos[1], qpos[2] + 0.085])
                _add_arrow(scene, head - side * 0.15, head - side * 0.03, (0.86, 0.1, 0.1, 1))

            image = _snapshot(renderer)
            draw = ImageDraw.Draw(image)
            if normal_walk:
                spot = project(scene, (normal_walk, 0.16, 0.125), size)
                if spot and 0 < spot[0] < size[0] and 0 < spot[1] < size[1]:
                    x = min(max(spot[0], 74), size[0] - 74)          # keep the words on the picture
                    _text(draw, (x, max(spot[1], 66)), f"normal walk {normal_walk:.2f} m", 11,
                          _GREEN, anchor="mb")
            walked = float(qpos[0])
            if down and distance is not None:
                walked = distance
            _text(draw, (10, 8), f"{walked:.2f} m", 24)
            shown = fell_at if down else t
            _text(draw, (10, 38), f"{shown:.1f} s", 14)
            if speed < 1.0:
                _text(draw, (size[0] - 10, 8), f"SLOW-MO {speed:g}x", 14, anchor="ra")
            if shoving:
                _text(draw, (size[0] / 2, size[1] - 12), "SHOVE!", 30, _RED, anchor="mb")
            elif down:
                _text(draw, (size[0] / 2, size[1] - 12), "FELL", 34, _RED, anchor="mb")
            frames.append(image)
            durations.append(round(1000 / fps))
    finally:
        renderer.close()

    durations[-1] = HOLD_MS
    return _encode(frames, durations)


# ---------------------------------------------------------------- lab 2e puppets

PUPPET_SIZE = (260, 280)
PUPPET_HEIGHT = 0.17       # the body is held up in the air, feet off the floor


def pose_in_air(model, data, joints):
    """Hold the body level and still, with the six joints at the given angles."""
    mujoco.mj_resetDataKeyframe(model, data, 0)
    data.qpos[0:3] = [0.0, 0.0, PUPPET_HEIGHT]
    data.qpos[3:7] = [1.0, 0.0, 0.0, 0.0]
    data.qpos[7:13] = joints
    mujoco.mj_forward(model, data)


def puppets(model_asked, model_did, asked, did, *, row_hz=50, speed=0.5, fps=12.5) -> bytes:
    """Two robots side by side: the pose that was asked for, and the pose that happened.

    asked, did: equal-length lists of six joint angles, one per recorded row.
    model_asked, model_did: two separately loaded models (they get different colours).
    """
    if not asked or len(asked) != len(did):
        raise ValueError("need matching asked and did poses")
    dress(model_asked, ASKED_COLOUR)
    dress(model_did, DID_COLOUR)
    camera = mujoco.MjvCamera()
    camera.azimuth, camera.elevation, camera.distance = 75.0, -8.0, 0.52
    camera.lookat[:] = [0.0, 0.0, PUPPET_HEIGHT - 0.035]

    width, height = PUPPET_SIZE
    views = []
    try:
        for model, label, colour, rgba in (
                (model_asked, "ASKED", (31, 119, 180), ASKED_COLOUR),
                (model_did, "DID", (200, 90, 0), DID_COLOUR)):
            views.append((model, mujoco.MjData(model),
                          mujoco.Renderer(model, height=height, width=width), label, colour, rgba))
        step = max(1, round(row_hz * speed / fps))
        frames = []
        for row in range(0, len(asked), step):
            image = Image.new("RGB", (width * 2 + 6, height), (40, 40, 40))
            for column, ((model, data, renderer, label, colour, colour_rgba), joints) in enumerate(
                    zip(views, (asked[row], did[row]))):
                pose_in_air(model, data, joints)
                renderer.update_scene(data, camera=camera)
                _foot_boxes(model, data, renderer.scene, colour_rgba)
                half = _snapshot(renderer)
                draw = ImageDraw.Draw(half)
                _text(draw, (width / 2, 8), label, 22, colour, anchor="ma")
                _text(draw, (width / 2, height - 8), f"SLOW-MO {speed:g}x", 12, anchor="mb")
                image.paste(half, (column * (width + 6), 0))
            frames.append(image)
    finally:
        for view in views:
            view[2].close()
    return _encode(frames, [round(1000 * step / row_hz / speed)] * len(frames))
