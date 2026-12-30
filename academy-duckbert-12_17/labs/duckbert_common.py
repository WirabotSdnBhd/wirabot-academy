"""Shared plumbing for the Duckbert labs.

Students: you can ignore this file. It loads the robot, runs physics at 500 Hz,
sends joint commands 50 times a second (exactly like the real robot's firmware),
detects falls, and draws the charts. Your notebooks import everything from here.
"""

from __future__ import annotations

import csv
import inspect
import json
import math
import random
from pathlib import Path

import matplotlib.pyplot as plt
import mujoco

import duckbert_replay

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent / "duckbert"
ASSETS = REPO / "dist" / "assets"

MODEL_PATH = ASSETS / "robot.xml"
LOGS_PATH = REPO / "control" / "logs"
OUTPUT_PATH = HERE / "output"

JOINT_NAMES = ["L_hip_roll", "L_hip_pitch", "L_knee", "R_hip_roll", "R_hip_pitch", "R_knee"]

CONTROL_HZ = 50        # commands are sent 50 times a second, like the real firmware
PHYSICS_HZ = 500       # physics runs at 500 Hz underneath
FALL_HEIGHT = 0.06     # body centre below this height = fallen (standing is ~0.117 m)
SHOVE_TIME = 2.0       # the sideways kick lands 2 s into every run
GAIT_SLEW = 3.0        # rad/s command speed limit — the gait family's "slew" in gaits.json
WARMUP_STEPS = 150     # settle steps after reset, same as the browser sim

# Instructor switch: set to False if replays are too slow on a laptop. Scores,
# charts and the film cells keep working without them.
REPLAYS = True
LANDING_SECONDS = 0.7  # extra time recorded after a fall, only so the replay shows him land


# ---------------------------------------------------------------- model & gait


def load_gait(path=None) -> list[float]:
    """Load the fitted gait parameters (18 numbers). Defaults to labs/my_gait.json."""
    p = Path(path) if path else HERE / "my_gait.json"
    params = json.loads(p.read_text())[0]["params"]
    if not isinstance(params, list) or len(params) != 18:
        raise ValueError(f"{p.name} should hold 18 gait numbers, but it has "
                         f"{len(params) if isinstance(params, list) else '?'} - reset the sandbox.")
    if not all(isinstance(value, (int, float)) and not isinstance(value, bool) for value in params):
        raise ValueError(f"{p.name} should hold 18 numbers, but one of them is not a number - reset the sandbox.")
    if params[0] <= 0:
        raise ValueError(f"{p.name}: the first number (the gait period) must be > 0, "
                         f"but it is {params[0]!r} - reset the sandbox.")
    return params


def load_model(xml=None):
    """Load the MuJoCo model and its data. Pass labs/my_robot.xml to use an edited robot."""
    if xml is None:
        path = MODEL_PATH
    else:
        path = Path(xml)
        if not path.is_absolute() and (HERE / path).exists():
            path = HERE / path
    try:
        model = mujoco.MjModel.from_xml_path(str(path))
    except Exception:
        print(f'ERROR loading {path.name}: check L_sole and R_sole each have 3 positive '
              f'numbers like size=".055 .035 .002", or reset the sandbox.')
        raise
    return model, mujoco.MjData(model)


# The feet Duckbert ships with, in metres (half-sizes): 54 x 41 mm full.
_ORIGINAL_SOLE = (0.027, 0.0205, 0.002)


def sole_sizes(xml="my_robot.xml"):
    """Return {"L_sole": (half_x, half_y, half_z), "R_sole": ...} in metres.

    MuJoCo box geoms store HALF-sizes, so the full foot is 2x each number.
    """
    model, _ = load_model(xml)
    sizes = {}
    for name in ("L_sole", "R_sole"):
        geom_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, name)
        if geom_id < 0:
            raise ValueError(f"{name} not found in {xml} - did the file get deleted? Reset the sandbox.")
        sizes[name] = tuple(float(value) for value in model.geom_size[geom_id][:3])
    return sizes


def print_sole_sizes(xml="my_robot.xml"):
    """Print each sole's half-size and full width x length in mm (the Lab 2d check)."""
    sizes = sole_sizes(xml)
    for name in ("L_sole", "R_sole"):
        half = sizes[name]
        print(f"{name}: half-size [{half[0] * 1000:.1f}, {half[1] * 1000:.1f}, "
              f"{half[2] * 1000:.1f}] mm -> full foot "
              f"{2 * half[0] * 1000:.0f} x {2 * half[1] * 1000:.0f} mm")

    left, right = sizes["L_sole"], sizes["R_sole"]
    if not all(abs(a - b) < 1e-9 for a, b in zip(left, right)):
        print("WARNING: L_sole and R_sole are different sizes — make sure you edited BOTH lines!")
    if all(abs(a - b) < 1e-9 for a, b in zip(left, _ORIGINAL_SOLE)) and \
            all(abs(a - b) < 1e-9 for a, b in zip(right, _ORIGINAL_SOLE)):
        print("NOTE: Feet are still the original 54 x 41 mm — change the two foot dials above "
              "(or, if you edited my_robot.xml by hand, did you save it with Ctrl+S?).")
    return sizes


def make_feet(length_mm=54, width_mm=41, out="_clown_tmp.xml", src="my_robot.xml"):
    """Write a copy of the robot model whose two feet are length_mm x width_mm (the Lab 2d dials).

    The physics foot boxes store HALF-sizes in metres, so this does the halving and the
    mm -> m conversion for you. my_robot.xml itself is not touched; the copy is
    labs/_clown_tmp.xml (reset.sh deletes it). Returns the copy's file name, ready for
    run(..., xml=...). The feet stay 4 mm thick, like the real ones.
    """
    import re

    if not (10 <= length_mm <= 300 and 10 <= width_mm <= 300):
        raise ValueError("feet between 10 and 300 mm please - try 54 x 41 (real) up to 110 x 70 (clown)")
    text = (HERE / src).read_text(encoding="utf-8")
    half_x, half_y = length_mm / 2000.0, width_mm / 2000.0
    count = 0

    def resize(match):
        nonlocal count
        count += 1
        return re.sub(r'size="[^"]*"', f'size="{half_x:.4f} {half_y:.4f} .002"', match.group(0), count=1)

    text = re.sub(r'<geom\b[^>]*\bname="(?:L|R)_sole"[^>]*>', resize, text)
    if count != 2:
        raise ValueError(f"found {count} sole geoms in {src}, expected 2 - reset the sandbox and try again")
    (HERE / out).write_text(text, encoding="utf-8")
    return out


def gait_command(params, phase, turn=0.0, roll=0.0, pitch=0.0, gyro=(0.0, 0.0, 0.0)):
    """Six joint targets from the fitted gait, exactly as the browser sim computes them.

    phase: seconds since the walk started. turn: the steering dial (+ lengthens
    the left hip swing, matching the browser sim and the firmware).
    roll/pitch: which way the body is leaning (from the IMU quaternion);
    gyro: the IMU's (roll, pitch, yaw) rates.

    The last four gait numbers are feedback gains: with sensors connected (every
    run loop in this module connects them) the fitted gait walks closed-loop,
    exactly like the browser sim and the real firmware. Called without sensors it
    returns the bare open-loop command — useful for plotting "what we told the
    joints" (Lab 2e).
    """
    period, hip, knee = params[:3]
    if period <= 0:
        raise ValueError("Gait period must be > 0 (try a PERIOD_FACTOR between 0.4 and 1.5).")
    s = math.sin(2 * math.pi * phase / period)
    c = math.cos(2 * math.pi * phase / period)
    s2 = math.sin(4 * math.pi * phase / period)
    c2 = math.cos(4 * math.pi * phase / period)
    swing_hip = params[3] * s + params[4] * c
    even_hip = params[5] * s2 + params[6] * c2
    swing_knee = params[7] * s + params[8] * c
    even_knee = params[9] * s2 + params[10] * c2
    balance = -params[14] * pitch - params[15] * gyro[1]
    lean = params[11] * s + params[12] * c - params[16] * roll - params[17] * gyro[0]
    targets = [lean + params[13], hip + swing_hip + even_hip + balance,
               knee + swing_knee + even_knee,
               lean - params[13], hip - swing_hip + even_hip + balance,
               knee - swing_knee + even_knee]
    midpoint = (targets[1] + targets[4]) / 2
    gain = 0.10
    # steer like the browser sim and the real firmware: +turn lengthens the LEFT
    # hip swing (duckbert_walk.ino out[1]/out[4], dist/simulation.js). Note the
    # fitted gait arcs right on its own, so in the walking labs 1.0 nearly
    # straightens him and about 2.0 is what visibly veers LEFT, while negative
    # TURN hugs the right arc tighter (the classic "+ = right" reading only
    # holds when turning on the spot, as the browser sim's rotate buttons do).
    targets[1] = midpoint + (targets[1] - midpoint) * (1 + gain * turn)
    targets[4] = midpoint + (targets[4] - midpoint) * (1 - gain * turn)
    return targets


def gait_controller(params, turn=0.0):
    """Wrap the fitted gait as a controller: fn(phase_seconds, gyro_roll) -> 6 targets.

    The run loop hands you sensors to match your signature: `fn(phase, gyro_roll)`
    gets the gyro's roll rate; declare more parameters to receive more —
    `roll` (tipped angle), `pitch`, `gyro_pitch`. Lab 3 uses exactly this.
    """
    def ctrl(phase, gyro_roll=0.0, roll=0.0, pitch=0.0, gyro_pitch=0.0):
        return gait_command(params, phase, turn, roll=roll, pitch=pitch,
                            gyro=(gyro_roll, gyro_pitch, 0.0))
    return ctrl


# ---------------------------------------------------------------- run loop


def _argcount(controller) -> int:
    """How many of (phase, gyro_roll, roll, pitch, gyro_pitch) a controller accepts."""
    try:
        return min(5, len(inspect.signature(controller).parameters))
    except (TypeError, ValueError):
        return 2


def body_roll_pitch(data):
    """(roll, pitch) of the body from its quaternion — same maths as the browser sim."""
    w, x, y, z = data.qpos[3], data.qpos[4], data.qpos[5], data.qpos[6]
    roll = math.atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y))
    pitch = math.asin(max(-1.0, min(1.0, 2 * (w * y - z * x))))
    return roll, pitch


def start_pose(model, data, warmup=WARMUP_STEPS):
    """Reset to the neutral stance and let the body settle onto its feet.

    Same as the browser sim's reset(): hold the keyframe pose for 150 physics
    steps while MuJoCo relaxes the body onto its soles, then start the walk from
    the settled pose. Returns the settled joint targets (the slew start).
    """
    mujoco.mj_resetDataKeyframe(model, data, 0)   # neutral_stance
    mujoco.mj_forward(model, data)
    data.ctrl[:] = data.qpos[7:13]                # hold the keyframe pose while settling
    for _ in range(warmup):
        mujoco.mj_step(model, data)
    mujoco.mj_forward(model, data)
    return [float(q) for q in data.qpos[7:13]]


def slew_targets(model, targets, ctrl_state, slew=GAIT_SLEW):
    """Move the command toward the requested targets at the gait's slew limit.

    The servos can't teleport and the firmware doesn't ask them to: commands are
    rate-limited (the gait family's "slew" number), exactly like the browser sim.
    """
    max_step = slew / CONTROL_HZ
    for i, want in enumerate(targets):
        lo, hi = model.actuator_ctrlrange[i]
        capped = min(max(want, lo), hi)
        ctrl_state[i] = min(max(capped, ctrl_state[i] - max_step), ctrl_state[i] + max_step)
    return ctrl_state


class _Driver:
    """Sends one controller's commands at 50 Hz, with sensors connected and slew
    limiting — the shared engine behind run(), watch() and record_gif()."""

    def __init__(self, model, controller):
        self.model = model
        self.controller = controller
        self.nargs = _argcount(controller)
        self.gyro_adr = model.sensor("imu_gyro").adr[0]
        self.phase = 0.0
        self.next_ctrl = 0.0
        self.ctrl_state: list[float] = []

    def start(self, data) -> float:
        """Settle the body onto its feet; returns walk-time zero (sim time now)."""
        self.ctrl_state = start_pose(self.model, data)
        return data.time

    def tick(self, data, t):
        """Send this tick's command if it's due. t is seconds since the walk started."""
        if t >= self.next_ctrl:
            gyro = data.sensordata[self.gyro_adr:self.gyro_adr + 3]
            roll, pitch = body_roll_pitch(data)
            args = [self.phase, float(gyro[0])]
            if self.nargs >= 3:
                args.append(roll)
            if self.nargs >= 4:
                args.append(pitch)
            if self.nargs >= 5:
                args.append(float(gyro[1]))
            targets = self.controller(*args)
            data.ctrl[:] = slew_targets(self.model, targets, self.ctrl_state)
            self.next_ctrl += 1.0 / CONTROL_HZ
            self.phase += 1.0 / CONTROL_HZ


class RunResult(dict):
    """What run() returns: a plain dict that stays quiet if a cell ends on it.

    Without this, a cell whose last line is race(...) would dump every number.
    """

    def _ipython_display_(self):
        pass


def run(controller, seconds=12.0, xml=None, shove=0.0):
    """Simulate a walk and measure it. This is the engine behind every lab.

    controller: fn(phase_seconds, gyro_roll) -> 6 joint targets in radians
    shove:      sideways rotation kick (rad/s) applied to the body at t = 2 s

    Returns a dict: distance (m), fell (bool), fell_at (s), the traces
    t / x / height / gyro_roll for plotting, and the poses report() replays.
    """
    model, data = load_model(xml)
    driver = _Driver(model, controller)
    t0 = driver.start(data)

    control_dt = 1.0 / CONTROL_HZ
    trace = {"t": [], "x": [], "height": [], "gyro_roll": []}
    result = RunResult(distance=0.0, fell=False, fell_at=None,
                       distance_at_fall=None, shove_time=SHOVE_TIME if shove else None)
    states = [(0.0, data.qpos.copy())]      # one pose per control tick, for the replay

    def keep_pose():
        t_now = data.time - t0
        if t_now - states[-1][0] >= control_dt - 1e-9:
            states.append((t_now, data.qpos.copy()))

    while data.time - t0 < seconds:
        t = data.time - t0
        if shove and abs(t - SHOVE_TIME) < model.opt.timestep / 2:
            data.qvel[3] += shove               # a sideways kick: rotation about the forward axis
        driver.tick(data, t)
        mujoco.mj_step(model, data)
        if not math.isfinite(float(data.qpos[2])):
            # The physics blew up (e.g. a broken sole size). Treat it as a clean
            # fall instead of filling the charts with nan.
            result["fell"] = True
            result["fell_at"] = round(float(data.time), 2)
            result["distance_at_fall"] = 0.0
            break
        trace["t"].append(t)
        trace["x"].append(data.qpos[0])
        trace["height"].append(data.qpos[2])
        trace["gyro_roll"].append(float(data.sensor("imu_gyro").data[0]))
        keep_pose()
        if data.qpos[2] < FALL_HEIGHT:
            result["fell"] = True
            result["fell_at"] = t
            result["distance_at_fall"] = float(data.qpos[0])
            states.append((t, data.qpos.copy()))
            states.sort(key=lambda state: state[0])
            break

    distance = float(data.qpos[0])
    result["distance"] = distance if math.isfinite(distance) else 0.0
    result["trace"] = trace

    if not result["fell"]:                  # end the replay on exactly the pose that was scored
        states.append((data.time - t0, data.qpos.copy()))

    # The score is now fixed. For a fall, let him finish landing (joints held, the
    # controller is not called again) purely so the replay shows where he ends up.
    if result["fell"] and math.isfinite(float(data.qpos[2])):
        landed_at = data.time + LANDING_SECONDS
        while data.time < landed_at:
            mujoco.mj_step(model, data)
            if not math.isfinite(float(data.qpos[2])):
                break
            keep_pose()
    result["replay"] = {"model": model, "states": states, "shove": shove}
    return result


FITTED_WALK_M = 0.95        # his own fitted walk over 12 s: the number every lab is measured against
_best = {"m": 0.0}          # best surviving distance so far in this notebook session


def report(result, seconds=12.0, label=None, replay=True):
    """Print a one-line race result (optionally prefixed with a label), then replay it.

    A walk that survives is compared with his own fitted walk (0.95 m in 12 s) and with
    your best so far, so "walked 1.23 m" always has a yardstick next to it.
    Pass replay=False for the score line alone.
    """
    prefix = f"[{label}]  " if label else ""
    if result["fell"]:
        print(prefix + f"FELL after {result['fell_at']:.2f} s "
              f"- walked {result['distance_at_fall']:.2f} m")
    else:
        distance = result["distance"]
        note = f"  (his normal walk: {FITTED_WALK_M:.2f} m)"
        if _best["m"] > 0 and distance > _best["m"] + 0.005:
            note += "  <- your best so far!"
        _best["m"] = max(_best["m"], distance)
        print(prefix + f"SURVIVED {seconds:.0f} s - walked {distance:.2f} m" + note)
    if replay:
        show_replay(result)
    return result


# ---------------------------------------------------------------- replays


def _in_notebook() -> bool:
    try:
        from IPython import get_ipython
    except ImportError:
        return False
    shell = get_ipython()
    return shell is not None and "IPKernelApp" in shell.config


def _show_gif(gif: bytes):
    from IPython.display import Image, display

    display(Image(data=gif, format="gif"))


def _draw(result, **options) -> bytes:
    """GIF bytes for a result from run()."""
    poses = result["replay"]
    return duckbert_replay.render(
        poses["model"], poses["states"], shove=poses["shove"], shove_time=SHOVE_TIME,
        fell_at=result["fell_at"] if result["fell"] else None,
        distance=result["distance_at_fall"] if result["fell"] else result["distance"],
        normal_walk=FITTED_WALK_M, **options)


def _no_picture(error):
    print(f"(no replay: this computer could not draw it - {type(error).__name__}. "
          "Everything else still counts.)")


def show_replay(result):
    """Play a run() result under the notebook cell. Never fails a lab."""
    if not (REPLAYS and _in_notebook() and result.get("replay")):
        return
    try:
        _show_gif(_draw(result))
    except Exception as error:
        _no_picture(error)


def race(controller, seconds=12.0, xml=None, gif=None, label=None):
    """Run a controller through the standard 12 s race and print the verdict.

    Pass gif="attempt.gif" to also save the run into output/ as an animated GIF.
    """
    result = run(controller, seconds=seconds, xml=xml)
    report(result, seconds=seconds, label=label, replay=gif is None)   # a film replaces the replay
    if gif:
        _save_film(result, gif)
    return result


TRAIL_SAMPLE_S = 0.2         # viewer trail: one ground sample every 0.2 s of sim time
TRAIL_MAX_SEGS = 200         # capsule segments kept (40 s of walking), so the scene never overflows


def _draw_veer_trail(scn, trail_pts, data):
    """Orange ground trail behind him + a red heading arrow, into a user MjvScene.

    Works on the interactive viewer's user_scn and on any hand-built scene, so it
    can be tested headless. Old points drop off once TRAIL_MAX_SEGS is reached.
    """
    import numpy as _np

    scn.ngeom = 0
    segments = min(len(trail_pts) - 1, TRAIL_MAX_SEGS, scn.maxgeom - 2)
    if segments > 0:
        tail = trail_pts[-(segments + 1):]                    # newest points win
        for i in range(segments):
            (x0, y0), (x1, y1) = tail[i], tail[i + 1]
            g = scn.geoms[scn.ngeom]
            mujoco.mjv_connector(g, mujoco.mjtGeom.mjGEOM_CAPSULE, 0.008,
                                 (x0, y0, 0.004), (x1, y1, 0.004))
            g.rgba[:] = (1.0, 0.55, 0.1, 0.25 + 0.6 * (i + 1) / segments)   # fade the tail in
            scn.ngeom += 1
    # heading arrow: from his body along the way he is facing (yaw from the quaternion)
    w, x, y, z = data.qpos[3], data.qpos[4], data.qpos[5], data.qpos[6]
    yaw = math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
    hx, hy = float(data.qpos[0]), float(data.qpos[1])
    g = scn.geoms[scn.ngeom]
    mujoco.mjv_connector(g, mujoco.mjtGeom.mjGEOM_ARROW, 0.006,
                         (hx, hy, 0.07), (hx + 0.08 * math.cos(yaw), hy + 0.08 * math.sin(yaw), 0.07))
    g.rgba[:] = (0.85, 0.1, 0.1, 0.9)
    scn.ngeom += 1


def watch(controller, seconds=12.0, xml=None, turn=0.0, trail=True):
    """Open the real interactive MuJoCo viewer window and walk in it (like run_viewer.py).

    Close the window to hand control back to the notebook. An orange trail is
    drawn on the floor behind him (plus a short heading arrow), so the veer
    direction is easy to see; trail=False turns that off.
    """
    import time as _time

    import mujoco.viewer

    model, data = load_model(xml)
    driver = _Driver(model, controller)
    t0 = driver.start(data)

    trail_pts = []                                        # (x, y) ground samples
    stride = max(1, round(TRAIL_SAMPLE_S / model.opt.timestep))
    tick = 0

    with mujoco.viewer.launch_passive(model, data) as viewer:
        start = _time.monotonic()
        while viewer.is_running() and _time.monotonic() - start < seconds:
            driver.tick(data, data.time - t0)
            mujoco.mj_step(model, data)
            tick += 1
            if trail and tick % stride == 0:
                trail_pts.append((float(data.qpos[0]), float(data.qpos[1])))
            if trail:
                _draw_veer_trail(viewer.user_scn, trail_pts, data)
            viewer.sync()
            _time.sleep(max(0.0, model.opt.timestep * 0.5))


def _save_film(result, save, **options):
    """Draw a run() result, save it into output/ and show it. None if it cannot be drawn."""
    try:
        gif = _draw(result, **options)
    except Exception as error:
        print(f"no offscreen renderer on this machine ({type(error).__name__}) - no GIF")
        return None
    OUTPUT_PATH.mkdir(exist_ok=True)
    path = OUTPUT_PATH / save
    path.write_bytes(gif)
    verdict = (f"FELL after {result['fell_at']:.2f} s" if result["fell"]
               else f"walked {result['distance']:.2f} m")
    print(f"saved output/{save} ({verdict})")
    if _in_notebook():
        _show_gif(gif)
    return path


def record_gif(controller, seconds=6.0, xml=None, shove=0.0, save="walk.gif",
               fps=None, size=None, classic=False, camera="orbit", zoom=0.55,
               replay_slow=0.5):
    """Film a walk: show it under the cell and save it into output/ as a GIF.

    The film looks like the replays. Returns its path, or None if this machine
    cannot draw offscreen (every lab keeps working).

    classic=True is the instructor's slide-deck look (tools/make_gif_assets.py); the
    camera / zoom / replay_slow options only apply to it.
    """
    if not classic:
        return _save_film(run(controller, seconds=seconds, xml=xml, shove=shove), save,
                          fps=fps, size=size)
    return _record_classic(controller, seconds, xml, shove, save, fps or 20, size or (512, 384),
                           camera, zoom, replay_slow)


def _record_classic(controller, seconds, xml, shove, save, fps, size, camera, zoom, replay_slow):
    """The original renderer, unchanged, so the slide GIFs keep their look.

    camera: "orbit" = a ¾ view that follows and stays put as he veers (default),
            "side" = a side profile, or the name of a camera defined in the model
            (e.g. "follow_cam", the browser-sim view).
    zoom:   for "orbit" and "side" — smaller is closer (0.55 frames him nicely,
            0.70 is the browser-sim distance).
    replay_slow: after the real-time pass, replay the run at this speed (0.5 = half
            speed, 0 = no replay). Each pass is labelled on the frames.

    The model's light travels with him, so he stays lit wherever he wanders.
    Saves into output/ and returns its path. Needs offscreen GL — if the machine
    has none, prints why and returns None (every lab keeps working).
    """
    from PIL import Image, ImageDraw, ImageFont

    model, data = load_model(xml)
    model.vis.headlight.ambient[:] = [0.55, 0.55, 0.55]   # render-only: default 0.1 renders him almost black
    driver = _Driver(model, controller)
    t0 = driver.start(data)

    try:
        renderer = mujoco.Renderer(model, height=size[1], width=size[0])
    except Exception as error:
        print(f"no offscreen renderer on this machine ({type(error).__name__}) - no GIF")
        return None

    cam, base_azimuth = None, 0.0
    if camera == "orbit":
        cam = mujoco.MjvCamera()
        cam.azimuth, cam.elevation = 51.0, -17.0   # ¾ view, same spirit as the model's follow_cam
        cam.distance = 0.70 * zoom
        base_azimuth = 51.0
    elif camera == "side":
        cam = mujoco.MjvCamera()
        cam.azimuth, cam.elevation = 90.0, -12.0
        cam.distance = 0.70 * zoom
        base_azimuth = 90.0

    frame_dt = 1.0 / fps
    next_frame, frames, fell, fell_at = 0.0, [], False, None

    while data.time - t0 < seconds:
        t = data.time - t0
        if shove and abs(t - SHOVE_TIME) < model.opt.timestep / 2:
            data.qvel[3] += shove               # the same sideways kick run() uses
        driver.tick(data, t)
        mujoco.mj_step(model, data)
        if t >= next_frame:
            x, y = data.qpos[0], data.qpos[1]
            model.light_pos[0] = [x + 0.2, y - 0.3, 0.7]   # render-only: carry the light
            if cam is not None:
                cam.lookat[:] = [x, y, 0.07]
                w, qx, qy, z = data.qpos[3], data.qpos[4], data.qpos[5], data.qpos[6]
                yaw = math.atan2(2 * (z * w + qx * qy), 1 - 2 * (qy * qy + z * z))
                cam.azimuth = base_azimuth + math.degrees(-yaw)   # stay with him as he veers
            renderer.update_scene(data, camera=cam if cam is not None else camera)
            frames.append(Image.fromarray(renderer.render()))
            next_frame += frame_dt
        if not math.isfinite(float(data.qpos[2])) or data.qpos[2] < FALL_HEIGHT:
            fell, fell_at = True, t
            break
    renderer.close()

    OUTPUT_PATH.mkdir(exist_ok=True)
    path = OUTPUT_PATH / save

    try:
        import matplotlib
        font = ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans-Bold.ttf"), 20)
    except Exception:
        font = ImageFont.load_default()

    def label(img, text):
        ImageDraw.Draw(img).text((14, 12), text, font=font, fill=(255, 255, 255),
                                 stroke_width=3, stroke_fill=(0, 0, 0))
        return img

    seq, durs = [], []
    seq += [label(f.copy(), "REAL TIME") for f in frames]
    durs += [round(1000 / fps)] * len(frames)
    if replay_slow and replay_slow != 1.0 and len(frames) > 1:
        seq += [label(f.copy(), f"SLOW-MO {replay_slow:g}x") for f in frames]
        durs += [max(20, round(1000 / (fps * replay_slow)))] * len(frames)
    if fell:
        seq.append(label(frames[-1].copy(), "FELL"))
        durs.append(1200)                       # rest on the face-plant for a beat

    pal = seq[0].quantize(colors=128)           # one shared palette = smaller GIF
    seq = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in seq]
    seq[0].save(path, save_all=True, append_images=seq[1:], duration=durs, loop=0,
                optimize=True)
    verdict = f"FELL after {fell_at:.2f} s" if fell else f"walked {data.qpos[0]:.2f} m"
    print(f"saved output/{save} ({len(frames)} frames, {verdict})")
    return path


# ---------------------------------------------------------------- recordings (Lab 1 CSVs)


def list_recordings():
    """CSVs saved by the ● record button, newest last."""
    if not LOGS_PATH.is_dir():
        return []
    return sorted(LOGS_PATH.glob("walk_*.csv"), key=lambda p: (p.stat().st_mtime, p.name))


def read_recording(path):
    """Read a recording made by the robot's ● record button.

    The board streams one row per tick (50 Hz): timestamp, gait phase, joint angles
    (tenths of a degree) and the IMU. We keep what the labs plot: time, gait phase,
    the six joint angles in radians, and the gyro's roll rate in deg/s.
    """
    path = Path(path)
    rows = []
    with path.open(encoding="utf-8-sig") as f:
        lines = [ln for ln in f if not ln.startswith("#")]
    reader = csv.DictReader(lines)
    for row in reader:
        rows.append({
            "ms": float(row["ms"]),
            "phase": float(row["phase"]),                      # thousandths of a gait cycle
            "q": [float(row[f"q{i}"]) * math.pi / 1800.0 for i in range(6)],  # tenths deg -> rad
            "gyro_roll": float(row["rroll"]) / 10.0,           # tenths deg/s -> deg/s
        })
    return rows


# ---------------------------------------------------------------- charts


def plot_gyro(result, save="gyro_trace.png"):
    """What the robot's inner ear felt: gyro roll rate + body height, one run."""
    tr = result["trace"]
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 6), sharex=True)

    ax1.plot(tr["t"], tr["gyro_roll"], lw=0.8, color="tab:blue")
    ax1.set_ylabel("gyro roll rate (rad/s)")
    ax1.set_title("what the gyroscope felt")
    if result.get("shove_time") is not None:
        ax1.axvline(result["shove_time"], color="tab:red", ls="--", label="the shove")
        ax1.legend()

    ax2.plot(tr["t"], tr["height"], lw=0.8, color="tab:green")
    ax2.axhline(FALL_HEIGHT, color="black", ls=":", lw=1)
    ax2.set_ylabel("body height (m)")
    ax2.set_xlabel("time (s)")
    ax2.set_title("how high the body stayed")
    if result["fell"]:
        ax2.axvline(result["fell_at"], color="tab:red", ls="--")
        ax2.annotate("FELL", (result["fell_at"], tr["height"][-1] if tr["height"] else FALL_HEIGHT),
                     xytext=(10, 0), textcoords="offset points", color="tab:red")

    fig.tight_layout()
    if save:
        OUTPUT_PATH.mkdir(exist_ok=True)
        fig.savefig(OUTPUT_PATH / save, dpi=130)
        print(f"saved output/{save}")
    plt.show()
    return fig


def _show_puppets(gait_params, rows):
    """Two seconds from the middle of the recording: what was asked beside what happened."""
    if not (REPLAYS and _in_notebook() and rows):
        return
    start = max(0, len(rows) // 2 - 50)
    window = rows[start:start + 100]                  # 100 rows at 50 Hz = 2 s
    asked = [gait_command(gait_params, r["phase"] / 1000.0 * gait_params[0]) for r in window]
    try:
        _show_gif(duckbert_replay.puppets(load_model()[0], load_model()[0],
                                          asked, [r["q"] for r in window]))
    except Exception as error:
        _no_picture(error)


def plot_compare(gait_params, recording, save="model_vs_reality.png", lag_ms=0, zoom_s=None, noise=1.0):
    """The builder's troubleshooting chart, two views of the sim-to-real gap:

    1. one row per joint: model expected (blue) vs what the real servos did (orange)
    2. the gyroscope's roll rate: sim (blue) vs the real recording (orange)

    Also prints each joint's mean absolute error so students can name the joint
    that lags reality the most.

    lag_ms: make the recorded servos answer this many milliseconds late. 0 = untouched.
    The bundled demo recording is a clean one, so this is how you see what a sloppy
    real robot looks like (the Lab 2e dial).
    zoom_s: show only the first zoom_s seconds (the lag is much easier to read on a
    2-3 s window than on the full recording). None or 0 = the whole recording.
    noise: add fake servo chatter to the recording — white jitter of this much rad
    on the joints (and scaled on the gyro), seeded so the chart is reproducible.
    Only applies to the bundled synthetic demo (auto-detected): a real recording
    already carries its own messiness, and we do not invent more.
    """
    rows = read_recording(recording)
    lag = max(0, int(round(lag_ms / 20.0)))      # recordings are 50 Hz: one sample = 20 ms
    if lag and rows:
        shifted = [dict(r) for r in rows]
        for i, row in enumerate(shifted):
            row["q"] = rows[max(0, i - lag)]["q"]
        rows = shifted
    # demo files are a clean synth (the header says so): jitter them so they read
    # like a real recording. Real recordings already carry their own messiness.
    if noise and rows:
        try:
            with open(recording, encoding="utf-8-sig") as f:
                is_demo = "synthetic demo" in f.readline()
        except OSError:
            is_demo = False
        if is_demo:
            rng = random.Random(7)               # fixed seed: same chart every run
            for row in rows:
                row["q"] = [q + rng.gauss(0.0, 0.03 * noise) for q in row["q"]]
                row["gyro_roll"] += rng.gauss(0.0, 20.0 * noise)
        elif noise:
            print("(real recording: the noise dial does not apply)")
    t_real = [r["ms"] / 1000.0 for r in rows]
    seconds = max(t_real[-1], 2.0) if t_real else 2.0
    sim = run(gait_controller(gait_params), seconds=seconds)["trace"]

    _show_puppets(gait_params, rows)

    fig = plt.figure(figsize=(11, 15))
    grid = fig.add_gridspec(7, 1, height_ratios=[1, 1, 1, 1, 1, 1, 1.3])
    axes = [fig.add_subplot(grid[i]) for i in range(6)]
    ax_gyro = fig.add_subplot(grid[6])

    print("Per-joint mean |error| (model expected vs real).  Under 0.05 rad = tight, over 0.15 = bad:")
    errors = {}
    for j, (ax, name) in enumerate(zip(axes, JOINT_NAMES)):
        actual = [r["q"][j] for r in rows]
        expected = [gait_command(gait_params, r["phase"] / 1000.0 * gait_params[0])[j]
                    for r in rows]
        ax.plot(t_real, expected, lw=1.2, label="model expected", color="tab:blue")
        ax.plot(t_real, actual, lw=0.7, label="real robot did", color="tab:orange")
        ax.set_title(name, fontsize=10)
        if j == 0:
            ax.legend(loc="upper right", fontsize=9)     # one legend, in the top row
        if j == 5:
            ax.set_xlabel("time (s)")
        ax.set_ylabel("angle (rad)")
        mae = (sum(abs(want - did) for want, did in zip(expected, actual)) / len(actual)
               if actual else 0.0)
        verdict = "tight" if mae < 0.05 else ("noticeable gap" if mae < 0.15 else "the servo is losing the plot")
        print(f"  {name}: mean |error| = {mae:.3f} rad ({math.degrees(mae):.1f} deg)  -> {verdict}")
        errors[name] = mae

    if errors:
        worst = max(errors, key=errors.get)
        print(f"Biggest gap: {worst} ({errors[worst]:.3f} rad)")

    if zoom_s:
        for ax in (*axes, ax_gyro):
            ax.set_xlim(0.0, float(zoom_s))

    ax_gyro.plot(sim["t"], [math.degrees(rate) for rate in sim["gyro_roll"]],
                 lw=1.1, label="model expected", color="tab:blue")
    ax_gyro.plot(t_real, [r["gyro_roll"] for r in rows],
                 lw=0.7, label="real robot did", color="tab:orange")
    ax_gyro.set_title("Gyro roll rate: sim vs real", fontsize=10)
    ax_gyro.set_xlabel("time (s)")
    ax_gyro.set_ylabel("roll rate (deg/s)")
    ax_gyro.legend(loc="upper right")

    fig.suptitle("Model vs reality: what the model expects vs what the robot did")
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    if save:
        OUTPUT_PATH.mkdir(exist_ok=True)
        fig.savefig(OUTPUT_PATH / save, dpi=130)
        print(f"saved output/{save}")
    plt.show()
    return fig
