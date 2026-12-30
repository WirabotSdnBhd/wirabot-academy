"""Instructor-side: draw the still pictures the notebooks show, into labs/pictures/.

The poses come from the real robot model, so the pictures cannot drift away from
what the labs simulate. Needs offscreen GL.

Usage (from the repo root):
    labs/.venv/bin/python tools/make_pictures.py            # every picture
    labs/.venv/bin/python tools/make_pictures.py feet       # one

Rule for anyone editing this: a picture must never show the outcome of something
a student is asked to predict (no falls, no winning gain).
"""

import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import mujoco
import numpy as np
from matplotlib.patches import Arc, FancyArrowPatch, FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parent.parent
LABS = ROOT / "labs"
sys.path.insert(0, str(LABS))

import duckbert_replay
from duckbert_common import FALL_HEIGHT, load_gait, load_model

OUT = LABS / "pictures"
INK, SOFT, RED = "#1d2430", "#5c6675", "#d62828"
BLUE, ORANGE = "#1f77b4", "#ff7f0e"
plt.rcParams.update({"font.size": 15, "font.family": "DejaVu Sans", "text.color": INK,
                     "axes.edgecolor": SOFT, "axes.labelcolor": INK})


# ---------------------------------------------------------------- helpers


def shot(joints=(0,) * 6, *, size=(600, 600), azimuth=90.0, elevation=0.0, distance=0.42,
         look=(0.0, 0.0, 0.09), height=0.117, roll=0.0, pitch=0.0):
    """Render the robot on white. Returns (image, to_pixels, data)."""
    model, data = load_model()
    duckbert_replay.dress(model)
    model.vis.headlight.ambient[:] = [0.42, 0.42, 0.42]
    model.vis.headlight.diffuse[:] = [0.40, 0.40, 0.40]
    model.vis.headlight.specular[:] = [0.0, 0.0, 0.0]
    white = np.all(np.isclose(model.geom_rgba, duckbert_replay._WHITE), axis=1)
    model.geom_rgba[white] = [0.86, 0.83, 0.76, 1]
    floor = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, "floor")
    model.geom_rgba[floor][3] = 0
    mujoco.mj_resetDataKeyframe(model, data, 0)
    data.qpos[0:3] = [0, 0, height]
    cr, sr = math.cos(roll / 2), math.sin(roll / 2)
    cp, sp = math.cos(pitch / 2), math.sin(pitch / 2)
    data.qpos[3:7] = [cr * cp, sr * cp, cr * sp, -sr * sp]
    data.qpos[7:13] = joints
    mujoco.mj_forward(model, data)

    camera = mujoco.MjvCamera()
    camera.azimuth, camera.elevation, camera.distance = azimuth, elevation, distance
    camera.lookat[:] = look
    renderer = mujoco.Renderer(model, height=size[1], width=size[0])
    try:
        renderer.update_scene(data, camera=camera)
        duckbert_replay._foot_boxes(model, data, renderer.scene, (1.0, 0.46, 0.13, 1))
        pixels = renderer.render()
        pixels[(pixels == 0).all(axis=2)] = 255

        near, far = renderer.scene.camera[0], renderer.scene.camera[1]
        frozen = type("Scene", (), {})()
        frozen.camera = [
            type("Cam", (), {k: np.array(getattr(c, k)) if k in ("pos", "forward", "up") else getattr(c, k)
                             for k in ("pos", "forward", "up", "frustum_top", "frustum_bottom", "frustum_near")})()
            for c in (near, far)]
    finally:
        renderer.close()
    return pixels, lambda point: duckbert_replay.project(frozen, point, size), data


def blank(ax):
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def save(fig, name):
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=100, facecolor="white")
    plt.close(fig)
    print(f"wrote pictures/{name}.png")


# ---------------------------------------------------------------- the pictures


def joints():
    size = (700, 700)
    image, to_pixels, _ = shot(size=size, azimuth=158, elevation=-8, distance=0.43,
                                  look=(0, 0, 0.085))
    fig = plt.figure(figsize=(12, 7))
    ax = fig.add_axes([0.21, 0.0, 0.58, 1.0])
    ax.imshow(image)
    blank(ax)
    words = {"hip_roll": "tips the leg sideways", "hip_pitch": "swings the leg\nforward and back",
             "knee": "bends the knee"}
    heights = {"hip_roll": 0.74, "hip_pitch": 0.52, "knee": 0.24}
    for side, x, align in (("R", 0.015, "left"), ("L", 0.985, "right")):
        for part, text in words.items():
            name = f"{side}_{part}"
            px = to_pixels(ANCHORS[name])
            y = heights[part]
            fig.text(x, y, name, ha=align, va="bottom", fontsize=18, weight="bold")
            fig.text(x, y - 0.01, text, ha=align, va="top", fontsize=13, color=SOFT)
            end = fig.transFigure.inverted().transform(ax.transData.transform(px))
            start = (0.19 if side == "R" else 0.81, y + 0.012)
            fig.add_artist(FancyArrowPatch(start, tuple(end), transform=fig.transFigure,
                                           arrowstyle="-", color=INK, lw=1.4))
            fig.add_artist(plt.Circle(tuple(end), 0.006, transform=fig.transFigure, color=RED))
    fig.text(0.5, 0.95, "His six joints (you are looking at his face)", ha="center", fontsize=20, weight="bold")
    fig.text(0.5, 0.04, "L = HIS left,  R = HIS right", ha="center", color=SOFT)
    save(fig, "joints")


ANCHORS = {}


def _read_anchors():
    model, data = load_model()
    mujoco.mj_resetDataKeyframe(model, data, 0)
    mujoco.mj_forward(model, data)
    for i in range(model.njnt):
        name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_JOINT, i)
        ANCHORS[name] = np.array(data.xanchor[i])


def five_dials():
    params = load_gait()
    hip, knee = params[1], params[2]

    def pose(h=hip, k=knee, swing=0.0, lift=0.0):
        return [0, h + swing, k + lift, 0, h - swing, k - lift]

    # three across and two down, so the whole picture fits on a laptop screen
    fig = plt.figure(figsize=(12, 7.5))
    fig.text(0.5, 0.985, "The five dials", ha="center", va="top", fontsize=20, weight="bold")
    wide, tall = 0.320, 0.445

    def frame(column, row, title, start_value, code):
        left, bottom = 0.008 + column * 0.332, 0.465 - row * 0.457
        centre = left + wide / 2
        fig.text(centre, bottom + tall - 0.038, title, ha="center", fontsize=15, weight="bold")
        fig.text(centre, bottom + tall - 0.075, start_value, ha="center", fontsize=12, color=SOFT)
        fig.text(centre, bottom + tall - 0.108, code, ha="center", fontsize=12, color=SOFT)
        fig.add_artist(Rectangle((left, bottom), wide, tall, fill=False, ec="#c9d1dc", transform=fig.transFigure))
        return left, bottom

    def panel(column, row, title, start_value, code, pairs):
        left, bottom = frame(column, row, title, start_value, code)
        for i, (caption, joints_) in enumerate(pairs):
            ax = fig.add_axes([left + i * wide / 2, bottom + 0.058, wide / 2, 0.265])
            image, _, _ = shot(joints_, size=(520, 520), distance=0.34, look=(0, 0, 0.092), height=0.13)
            ax.imshow(image)
            blank(ax)
            ax.set_xlabel(caption, fontsize=13)

    # period: a picture of time, not of a pose
    left, bottom = frame(0, 0, "period: step time", "starts at 0.49 s", "PERIOD_FACTOR")
    t = np.linspace(0, 2, 500)
    for i, (period, caption) in enumerate(((0.35, "shorter: quick steps"), (0.8, "longer: slow steps"))):
        ax = fig.add_axes([left + 0.015, bottom + 0.19 - i * 0.145, wide - 0.03, 0.085])
        ax.plot(t, np.sin(2 * math.pi * t / period), color=BLUE, lw=2.5)
        blank(ax)
        ax.set_title(caption, fontsize=13, loc="left", pad=2)

    panel(1, 0, "hip neutral: where hips sit", "starts at 0.086 rad (about 5°)", "",
          [("lower number", pose(h=-0.3)), ("higher number", pose(h=0.5))])
    panel(2, 0, "knee neutral: crouch depth", "starts at -0.228 rad (about -13°)", "CROUCH_ADD",
          [("nearly straight", pose(k=-0.05)), ("deep crouch", pose(k=-0.9))])
    panel(0, 1, "hip swing: stride size", "starts at 0.15 rad (about 9°)", "STRIDE_FACTOR",
          [("small stride", pose(swing=0.1)), ("big stride", pose(swing=0.45))])
    panel(1, 1, "knee swing: knee lift", "starts at 0.19 rad (about 11°)", "STRIDE_FACTOR",
          [("small lift", pose(lift=-0.1)), ("big lift", pose(lift=-0.55))])

    fig.text(0.832, 0.28, "Side view: he faces right.", ha="center", fontsize=14)
    fig.text(0.832, 0.22, "Poses are exaggerated so\nyou can see the difference.\n\n"
                          "CAPITALS = the name of the\nnumber you change below.", ha="center", va="top",
             fontsize=13, color=SOFT)
    save(fig, "five_dials")


def shove():
    size = (560, 560)
    image, to_pixels, _ = shot(size=size, azimuth=180, distance=0.46, look=(0, 0, 0.10))
    fig = plt.figure(figsize=(12, 5.6))
    ax = fig.add_axes([0.0, 0.02, 0.45, 0.86])
    ax.imshow(image)
    blank(ax)
    fall_y = to_pixels((0, 0, FALL_HEIGHT))[1]
    ax.axhline(fall_y, color=INK, ls=":", lw=2.5)
    ax.text(6, fall_y + 12, f"FELL = body\ncentre below\nthis line\n({FALL_HEIGHT * 100:.0f} cm)", va="top", fontsize=13)
    head = to_pixels((0, -0.035, 0.175))       # a positive shove tips his top towards -y: screen left here
    ax.add_patch(FancyArrowPatch((size[0] - 20, head[1]), (head[0] + 55, head[1]), arrowstyle="simple",
                                 mutation_scale=45, color=RED))
    ax.text(size[0] - 8, head[1] - 38, "SHOVE", color=RED, weight="bold", fontsize=22, ha="right")
    fig.text(0.22, 0.94, "A sideways kick, 2 s into the run", ha="center", fontsize=18, weight="bold")

    fig.text(0.73, 0.94, "How to read the two charts", ha="center", fontsize=18, weight="bold")
    t = np.linspace(0, 2, 300)
    top = fig.add_axes([0.52, 0.52, 0.44, 0.32])
    top.plot(t, 0.5 * np.sin(2 * math.pi * t / 0.49), color=BLUE, lw=2)
    top.set_title("how fast he is tipping (gyro)", fontsize=14)
    top.text(0.05, 0.9, "rock, rock, rock", fontsize=13, color=SOFT)
    bottom = fig.add_axes([0.52, 0.10, 0.44, 0.30])
    bottom.plot(t, 0.117 + 0.002 * np.sin(4 * math.pi * t / 0.49), color="#2ca02c", lw=2)
    bottom.axhline(FALL_HEIGHT, color=INK, ls=":", lw=2)
    bottom.set_title("how high the body is", fontsize=14)
    bottom.text(0.05, FALL_HEIGHT + 0.006, "fall line", fontsize=13)
    for axis, limits in ((top, (-1.4, 1.4)), (bottom, (0.03, 0.14))):
        axis.set_xlim(0, 4)
        axis.set_ylim(*limits)
        axis.axvline(2, color=RED, ls="--", lw=2)
        axis.set_yticks([])
        axis.set_xticks([0, 2, 4])
        axis.text(3.0, (limits[0] + limits[1]) / 2, "?", fontsize=44, color=SOFT, ha="center", va="center")
    top.text(2.07, 1.05, "shove", color=RED, fontsize=13)
    bottom.set_xlabel("time (s)", fontsize=13)
    save(fig, "shove")


def feet():
    fig, axes = plt.subplots(1, 2, figsize=(12, 6.2))
    for ax, (length, width, title) in zip(axes, ((54, 41, "His real feet"), (110, 70, "Clown shoes"))):
        for centre in (-32.5, 32.5):                     # the model's sole centres, mm from the middle
            ax.add_patch(Rectangle((centre - width / 2, -length / 2), width, length,
                                   fc=ORANGE, ec=INK, alpha=0.75, lw=1.5))
        ax.set_xlim(-80, 80)
        ax.set_ylim(-80, 62)
        ax.set_aspect("equal")
        blank(ax)
        ax.set_title(f"{title}: {length} x {width} mm", fontsize=18, weight="bold")
        ax.annotate("", (32.5 - width / 2, -length / 2 - 6), (32.5 + width / 2, -length / 2 - 6),
                    arrowprops={"arrowstyle": "<->", "color": INK})
        ax.text(32.5, -length / 2 - 9, f"{width} mm wide", ha="center", va="top", fontsize=13)
        ax.annotate("", (70, -length / 2), (70, length / 2), arrowprops={"arrowstyle": "<->", "color": INK})
        ax.text(73, 0, f"{length} mm long", rotation=90, va="center", fontsize=13)
    axes[0].add_patch(Rectangle((-34, -6), 3, 12, fc=INK))
    axes[0].annotate("how far tilting his hips\ncan shift his weight:\nless than 3 mm",
                     (-32.5, 6), (-45, 38), ha="center", fontsize=13,
                     arrowprops={"arrowstyle": "->", "color": INK})
    fig.text(0.5, 0.025, "Seen from above, toes up, drawn to scale. In the replays these orange plates are "
                         "the boxes the physics stands on.", ha="center", fontsize=13, color=SOFT)
    fig.tight_layout(rect=(0, 0.05, 1, 0.96))
    save(fig, "feet")


def asked_vs_did():
    t = np.linspace(0, 1.5, 600)
    asked = np.sin(2 * math.pi * t / 0.7)
    did = 0.72 * np.sin(2 * math.pi * (t - 0.09) / 0.7)
    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.plot(t, asked, color=BLUE, lw=3.5, label="ASKED: what the model expected")
    ax.plot(t, did, color=ORANGE, lw=3.5, label="DID: what the servo actually did")
    peak, late = 0.875, 0.965
    ax.annotate("", (late, 1.12), (peak, 1.12), arrowprops={"arrowstyle": "<->", "color": INK, "lw": 1.8})
    ax.text((peak + late) / 2, 1.2, "LATE (lag)", ha="center", va="bottom", weight="bold")
    ax.annotate("", (0.525, -1.0), (0.525, -0.72), arrowprops={"arrowstyle": "<->", "color": INK, "lw": 1.8})
    ax.text(0.55, -0.95, "SHORT (does not reach)", va="center", weight="bold")
    ax.set_xlim(0, 1.5)
    ax.set_ylim(-1.3, 1.9)
    ax.set_xlabel("time")
    ax.set_ylabel("joint angle")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.legend(loc="upper left", frameon=False, ncols=2)
    ax.set_title("The wider the gap between the two lines, the bigger the error", fontsize=17, weight="bold")
    fig.tight_layout()
    save(fig, "asked_vs_did")


def roll_vs_pitch():
    tilt = math.radians(20)
    fig = plt.figure(figsize=(12, 6.2))
    views = (("ROLL: tips left or right", "seen from the front   (this is your dial)", 180, tilt, 0.0),
             ("PITCH: leans forward or back", "seen from the side", 90, 0.0, tilt))
    for i, (title, caption, azimuth, roll, pitch) in enumerate(views):
        size = (600, 540)
        image, to_pixels, _ = shot(size=size, azimuth=azimuth, distance=0.47, look=(0, 0, 0.11),
                                   height=0.12, roll=roll, pitch=pitch)
        ax = fig.add_axes([i * 0.5 + 0.01, 0.06, 0.48, 0.78])
        ax.imshow(image)
        blank(ax)
        cx, cy = to_pixels((0, 0, 0.12))
        up = 210
        ax.plot([cx, cx], [cy, cy - up], color=SOFT, ls="--", lw=2)
        probe = (0.0, -math.sin(tilt) * 0.1, 0.12 + math.cos(tilt) * 0.1) if i == 0 else (
            math.sin(tilt) * 0.1, 0.0, 0.12 + math.cos(tilt) * 0.1)
        px, py = to_pixels(probe)
        lean = 1 if px > cx else -1
        ex, ey = cx + lean * up * math.sin(tilt), cy - up * math.cos(tilt)
        ax.plot([cx, ex], [cy, ey], color=RED, lw=3)
        start, end = sorted((270.0, 270.0 + lean * math.degrees(tilt)))
        ax.add_patch(Arc((cx, cy), 2 * up * 0.85, 2 * up * 0.85, theta1=start, theta2=end, color=RED, lw=3))
        fig.text(i * 0.5 + 0.25, 0.93, title, ha="center", fontsize=19, weight="bold")
        fig.text(i * 0.5 + 0.25, 0.875, caption, ha="center", fontsize=14, color=SOFT)
    save(fig, "roll_vs_pitch")


def feedback_loop():
    fig = plt.figure(figsize=(12, 6.0))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    blank(ax)

    def box(x, y, title, text, face):
        ax.add_patch(FancyBboxPatch((x, y), 4.0, 1.35, boxstyle="round,pad=0.08", fc=face, ec=INK, lw=1.5))
        ax.text(x + 2.0, y + 0.92, title, ha="center", va="center", fontsize=18, weight="bold")
        ax.text(x + 2.0, y + 0.40, text, ha="center", va="center", fontsize=14)

    box(0.5, 4.0, "1. He tips", "gravity pulls him sideways", "#fde2e2")
    box(7.5, 4.0, "2. SENSE", "the gyro measures how far (roll)", "#dcecfb")
    box(7.5, 1.1, "3. THINK", "correction = ROLL_GAIN x roll", "#fff0d6")
    box(0.5, 1.1, "4. ACT", "hips lean the OTHER way", "#dff3e3")
    for start, end in (((4.7, 4.7), (7.3, 4.7)), ((9.5, 3.85), (9.5, 2.6)),
                       ((7.3, 1.8), (4.7, 1.8)), ((2.5, 2.6), (2.5, 3.85))):
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="simple", mutation_scale=28, color=INK))
    ax.text(6.0, 3.25, "round and round,\n50 times a second", ha="center", va="center", fontsize=16, color=SOFT)
    ax.text(6.0, 0.35, "ROLL_GAIN = how hard he pushes back.   At 0 the loop is cut: he cannot feel a thing.",
            ha="center", fontsize=15)
    ax.text(6.0, 5.75, "Closing the loop", ha="center", va="center", fontsize=21, weight="bold")
    save(fig, "feedback_loop")


PICTURES = {f.__name__: f for f in (joints, five_dials, shove, feet, asked_vs_did, roll_vs_pitch, feedback_loop)}


if __name__ == "__main__":
    wanted = sys.argv[1:] or list(PICTURES)
    unknown = [w for w in wanted if w not in PICTURES]
    if unknown:
        sys.exit(f"unknown pictures: {', '.join(unknown)} (have: {', '.join(PICTURES)})")
    _read_anchors()
    for name in wanted:
        PICTURES[name]()
