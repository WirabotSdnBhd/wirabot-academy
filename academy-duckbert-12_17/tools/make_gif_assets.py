#!/usr/bin/env python3
"""Instructor-side: pre-render the slide-deck GIF assets into slides/assets/.

Renders with the same physics loop as the labs, so what the slides show is exactly
what the students will reproduce. Needs offscreen GL — run on the instructor laptop,
not headless.

Usage (from the repo root):
    labs/.venv/bin/python tools/make_gif_assets.py            # render every asset
    labs/.venv/bin/python tools/make_gif_assets.py walk_baseline   # render one

Also refreshes slides/assets/model_vs_reality.png from labs/output/model_vs_reality.png
so the decks can show the sim-vs-real chart offline.
"""

import shutil
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
LABS = ROOT / "labs"
sys.path.insert(0, str(LABS))

import matplotlib.pyplot as plt
from PIL import Image

from duckbert_common import gait_controller, load_gait, plot_compare, record_gif

HERE = LABS

# name -> kwargs for record_gif(). Saved into output/, then copied to slides/assets/.
ASSETS = {
    "walk_baseline":   dict(seconds=4.5, fps=30, save="walk_baseline.gif"),
    "walk_faceplant":  dict(seconds=4.5, fps=30, save="walk_faceplant.gif"),   # stride doubled (Lab 2b challenge 1)
    "walk_crouch":     dict(seconds=4.5, fps=30, save="walk_crouch.gif"),      # knee neutral deepened (Lab 2b challenge 2)
    "shove_fall":      dict(seconds=4.5, fps=30, shove=5.0, save="shove_fall.gif"),
    "shove_survive":   dict(seconds=4.5, fps=30, shove=3.0, save="shove_survive.gif"),
    "clown_feet":      dict(seconds=4.5, fps=30, xml="_clown_tmp.xml", save="clown_feet.gif"),
    # Lab 3's blind run: the fitted gait with all four IMU reflex gains stripped.
    # He stays up for ~5.5 s, then topples — record just past the face-plant.
    "blind_fall":      dict(seconds=6.2, fps=30, save="blind_fall.gif"),
    # Lab 3's over-corrected run: roll feedback cranked way past the sweet spot,
    # so the reflex fights the gait and slams him down in under 2 s.
    "overgain_chaos":  dict(seconds=3.5, fps=30, save="overgain_chaos.gif"),
}

# The fitted gait's four IMU reflex gains live at these indices (pitch P/D, roll P/D).
REFLEX_GAINS = (14, 15, 16, 17)

SLIDES_ASSETS = ROOT / "slides" / "assets"


def make_clown_xml():
    """Write a clown-footed copy of my_robot.xml — the edit Lab 2d students hand-make."""
    src = (HERE / "my_robot.xml").read_text()
    out = src.replace('size=".027 .0205 .002"', 'size=".055 .035 .002"')
    # the physics soles are invisible in the model (alpha 0) — the visible feet are
    # meshes that never change size. Paint the boxes orange, or the classic slide
    # GIF would show doubled feet you cannot see.
    out = out.replace('rgba="1 .46 .13 0"', 'rgba="1 .46 .13 1"')
    if out == src:
        sys.exit("sole sizes not found in my_robot.xml — the file changed?")
    (HERE / "_clown_tmp.xml").write_text(out)


def faceplant_gait(params):
    """The fitted gait with stride (hip + knee swing) doubled — Lab 2b challenge 1."""
    out = list(params)
    for i in (3, 4, 7, 8):
        out[i] *= 2.0
    return out


def crouch_gait(params):
    """The fitted gait crouched deep — Lab 2b challenge 2."""
    out = list(params)
    out[2] += -0.35
    return out


def blind_gait(params):
    """Lab 3's ROLL_GAIN = 0 controller: no IMU reflex at all, a wind-up toy."""
    out = list(params)
    for i in REFLEX_GAINS:
        out[i] = 0.0
    return out


def overgain_gait(params, roll_gain=0.9):
    """Lab 3 with the roll P gain cranked far past the sweet spot.

    The sweet spot is ~0.4; 0.7 already over-corrects ("the feedback fights the
    gait"), and 0.9 is the violent version that plants him in under 2 s.
    """
    out = list(params)
    for i in REFLEX_GAINS:
        out[i] = 0.0
    out[16] = roll_gain                      # roll P: lean against the tip
    return out


GAITS = {
    "walk_baseline":  lambda: gait_controller(load_gait()),
    "walk_faceplant": lambda: gait_controller(faceplant_gait(load_gait())),
    "walk_crouch":    lambda: gait_controller(crouch_gait(load_gait())),
    "shove_fall":     lambda: gait_controller(load_gait()),
    "shove_survive":  lambda: gait_controller(load_gait()),
    "clown_feet":     lambda: gait_controller(load_gait()),
    "blind_fall":     lambda: gait_controller(blind_gait(load_gait())),
    "overgain_chaos": lambda: gait_controller(overgain_gait(load_gait())),
}


def make_wave_chart():
    """'His gait is waves, stacked' — how the seven wave-shape numbers assemble the
    hip and knee commands, with shaded bands for when each foot is really in the
    air (measured from a short closed-loop run). Deck asset for the numbers slide."""
    params = load_gait()
    P, HIP, KNEE = params[0], params[1], params[2]
    HS, HC, H2S, H2C = params[3:7]
    KS, KC, K2S, K2C = params[7:11]

    import mujoco
    from duckbert_common import run as _run
    result = _run(gait_controller(params), seconds=2.5 * P)
    model = result["replay"]["model"]
    feet = {name: mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, f"{name}_sole")
            for name in ("L", "R")}
    track, probe = [], mujoco.MjData(model)
    for t, q in result["replay"]["states"]:
        probe.qpos[:] = q
        mujoco.mj_forward(model, probe)
        track.append([t, probe.geom_xpos[feet["L"]][2], probe.geom_xpos[feet["R"]][2]])
    track = np.array(track)
    AIR = track[:, 1:].min() + 0.004

    def airborne_windows(col):
        air = track[:, col] > AIR
        wins, start = [], None
        for i, a in enumerate(air):
            if a and start is None:
                start = track[i, 0]
            if not a and start is not None:
                if track[i, 0] - start > 0.08:
                    wins.append((start, track[i, 0]))
                start = None
        return wins

    L_windows = [w for w in airborne_windows(1) if w[0] < 2 * P]
    R_windows = [w for w in airborne_windows(2) if w[0] < 2 * P]

    t = np.linspace(0, 2 * P, 400)
    w = 2 * np.pi * t / P
    s, c, s2, c2 = np.sin(w), np.cos(w), np.sin(2 * w), np.cos(2 * w)

    hip_cmd = HIP + HS * s + HC * c + H2S * s2 + H2C * c2
    knee_cmd = KNEE + KS * s + KC * c + K2S * s2 + K2C * c2
    imax, imin = int(np.argmax(hip_cmd)), int(np.argmin(hip_cmd))
    k2 = imin + int(np.argmax(hip_cmd[imin:]))           # the climb after the fall
    fig, (ax_hip, ax_knee) = plt.subplots(1, 2, figsize=(11.5, 4.7))
    for ax, joint, cmd, neutral, color in (
            (ax_hip, "left hip", hip_cmd, HIP, "tab:blue"),
            (ax_knee, "left knee", knee_cmd, KNEE, "tab:orange")):
        for a, b in L_windows:
            ax.axvspan(a, b, color="tab:orange", alpha=0.15)
        ax.plot(t, cmd, lw=4, color=color)
        ax.axhline(neutral, color="grey", ls=":", lw=1)
        ax.set_ylim(float(cmd.min()) - 0.30, float(cmd.max()) + 0.28)
        ax.set_title(f"{joint}: falling = a step", fontsize=16)
        ax.set_xlabel("time (s) — two step cycles", fontsize=13)
        ax.set_ylabel("angle (rad)", fontsize=13)
        ax.tick_params(labelsize=12)

    ax_hip.annotate("", xy=(float(t[imin]), float(hip_cmd[imin])),
                     xytext=(float(t[imax]), float(hip_cmd[imax])),
                     arrowprops=dict(arrowstyle="-|>", lw=3, color="crimson"))
    ax_hip.text(float(t[(imax + imin) // 2]), float(hip_cmd[imin]) - 0.14,
                 "THE STEP:\nthe thigh swings forward", fontsize=13, color="crimson", ha="center")
    ax_hip.text(float(t[(imin + k2) // 2]), float(hip_cmd[k2]) + 0.10,
                 "CLIMBS = thigh swings back\n= pushes the body forward", fontsize=13,
                 color="crimson", ha="center")
    ax_knee.annotate("the dip = the knee bends\n= the foot lifts clear of the floor",
                     xy=(float(t[np.argmin(knee_cmd)]), float(knee_cmd.min())),
                     xytext=(float(t[np.argmin(knee_cmd)]) + 0.12, float(knee_cmd.min()) + 0.08),
                     fontsize=13, arrowprops=dict(arrowstyle="->", lw=2))
    ax_knee.annotate("the climb = the knee straightens\n= the leg takes the body's weight",
                     xy=(float(t[np.argmax(knee_cmd)]), float(knee_cmd.max())),
                     xytext=(float(t[np.argmax(knee_cmd)]) - 0.5, float(knee_cmd.max()) - 0.16),
                     fontsize=13, arrowprops=dict(arrowstyle="->", lw=2))

    fig.tight_layout()
    dest = SLIDES_ASSETS / "gait_waves.png"
    fig.savefig(dest, dpi=130)
    plt.close(fig)
    print(f"  -> {dest}")
    return True


def copy_compare_chart():
    """Render the builder's sim-vs-real chart for Deck 2: the demo recording with
    servo lag + chatter, zoomed to the first 3 s, plus the L_knee crop the slide
    shows (crop band assumes the fixed 11x15 in figure at dpi 130)."""
    fig = plot_compare(load_gait(), HERE / "demo_walk.csv", save="model_vs_reality.png",
                       lag_ms=120, noise=1.0, zoom_s=3.0)
    src = HERE / "output" / "model_vs_reality.png"
    dest = shutil.copy2(src, SLIDES_ASSETS / "model_vs_reality.png")
    Image.open(dest).crop((0, 610, 1430, 860)).save(SLIDES_ASSETS / "model_vs_reality_knee.png")
    plt.close(fig)
    print(f"  -> {dest} + model_vs_reality_knee.png")
    return True


def make(name):
    kwargs = dict(ASSETS[name])
    path = record_gif(GAITS[name](), classic=True, **kwargs)   # slides keep their look
    if path is None:
        return False
    dest = shutil.copy2(path, SLIDES_ASSETS)
    print(f"  -> {dest}")
    return True


if __name__ == "__main__":
    wanted = sys.argv[1:] or list(ASSETS)
    unknown = [w for w in wanted if w not in ASSETS]
    if unknown:
        sys.exit(f"unknown assets: {', '.join(unknown)} (have: {', '.join(ASSETS)})")
    if "clown_feet" in wanted:
        make_clown_xml()
    try:
        for name in wanted:
            print(f"rendering {name} ...")
            if not make(name):
                sys.exit(f"{name} failed — no offscreen renderer on this machine?")
    finally:
        (HERE / "_clown_tmp.xml").unlink(missing_ok=True)
    copy_compare_chart()
    make_wave_chart()
