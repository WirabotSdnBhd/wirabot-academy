# Labs — status & roadmap

The six notebooks run the real Duckbert in real MuJoCo, CPU-only, on the group
laptops. This file is the lab work plan; the full internal log lives outside the
repo (`course/IMPROVEMENTS.md`).

## Current state (validated 2026-11-17, mujoco 3.17)

`duckbert_common.py` is physics-faithful to the browser sim: the gait's last four
numbers are IMU feedback gains, applied with a 150-step settle warm-up and slew
limiting. Without any one of those three, the fitted gait falls. Student controller
protocol is unchanged: `fn(phase, gyro_roll)` works everywhere; a 5-arg form
`(phase, gyro_roll, roll, pitch, gyro_pitch)` is auto-detected.

**Windows 11 x64:** the offline USB kit is in [`../windows/`](../windows/README.md).
Build it with `python windows/prepare-bundle.py`; the target laptop needs no admin,
network or system Python, and `PANIC - Remove Duckbert Course.cmd` removes it.
One-laptop dry run passes on a Dell Latitude 7420 (Windows 11 Pro 26H2, build
26300): USB menu install, full verification (36 checks, 0 failed), sandbox reset,
removal, clean check and reinstall. The interactive Lab 2a viewer, the Lab 2d edit and
Lab 1 on the real robot are still manual.

| Lab | State | Expected result |
| --- | ----- | --------------- |
| Lab 2a first flight | ready | viewer walks; fallback cell saves `output/flight.gif` |
| Lab 2b five dials | ready | baseline SURVIVED 12 s ≈ 0.95 m; stride ×2 falls 0.79 s; period ×0.9/×0.8 faster, ×0.7 falls |
| Lab 2c make him fall | ready | survives shove ≤4, falls ≥4.5 |
| Lab 2d bigger feet | ready | clown feet (110 × 70): survives ≥8 but 0.30 m (vs 0.95, −68%) — skis |
| Lab 2e model vs reality | ready | charts Lab-1 CSV (or bundled `demo_walk.csv`) vs model: 6 joint panels + sim-vs-real gyro roll rate, plus a per-joint error table |
| lab3 race | **ready (redesigned 2026-11-19)** | blind `ROLL_GAIN=0` falls 5.5 s; gain 0.4 → 0.89 m; bonus period ×0.85 + 0.4 → 0.98 m |

## Pending lab work (in priority order)

### 1 · ~~Lab 3 redesign~~ — done 2026-11-19
`lab3_race.ipynb` now loads the real fitted shape numbers (no rounding), runs blind
(`ROLL_GAIN = 0`, falls ≈ 5.5 s), then hunts the gain on body roll angle — a literal
P controller. Sweet spot ≈ 0.4 → 0.89 m, narrow on both sides; bonus re-times the wave
(`P_FACTOR = 0.85` → 0.98 m). Deck-2 slides 23–25 and lesson-plan §7 rewritten to
match. Requires `duckbert_common._Driver` (passes each controller as many sensors as
its signature accepts — 3-arg student cells get `roll`).

### 2 · Pin MuJoCo per fleet — done 2026-11-19
`requirements.txt` pins `mujoco~=3.17.0` — every validated number (baseline 0.95 m,
the gain-hunt landscape, shove thresholds) was measured on 3.17.x; other versions
shift results (~1 s fall-time between 3.2.7 and 3.17). Bump the pin only together
with a full notebook dry run. (`qrcode` was used once to generate
`slides/assets/sim_qr.png` — no runtime need; install ad hoc if regenerating.)
Fleet dry-run confirmation: pending.

### 3 · ~~Lab 3 GIF take-home recorder~~ — done 2026-11-23
`race(my_gait, gif="attempt_1.gif")` now records the run through `record_gif` and saves
it into `output/`; the winner's GIF goes on the closing slide.

### 4 · ~~"Winner runs for real" serial cheat-card~~ — done 2026-11-23
The instructor card lives at
[`../handouts/instructor-reference-and-serial-card.md`](../handouts/instructor-reference-and-serial-card.md):
which serial commands (`amp`, gait select, `I`/`F` feedback scaling) best approximate
the winning `ROLL_GAIN`/`P_FACTOR` setting, plus a rehearsal note. Rehearse once on
hardware before class.

### 5 · Small items
- ~~Lab 2d sole-edit guard~~ — done 2026-11-23: `print_sole_sizes("my_robot.xml")` prints
  each foot's half-size and full width × length in mm, warns when `L_sole` and
  `R_sole` differ, and notes when the original 54 × 41 mm is still saved.
- ~~`plot_gyro` fall fix~~ — done 2026-11-23: the FELL marker now reads height from
  `result["trace"]` (no more `KeyError: 'height'`), and non-finite physics is treated
  as a clean fall with a finite distance.
- ~~`race(gif=...)` support~~ — done 2026-11-23 (see item 3).
- Instructor expected-outputs card: baseline distances/fall times per challenge in
  one place (numbers already validated; collect into lesson-plan §5 notes).
- Optional leaderboard CSV writer surviving `reset.sh`.

### 6 · Engagement pass — done 2026-11-25
- Decks rebuilt for attention: one idea per slide, build-by-click steps, predict-then-reveal bets, dark = eyes up /
  orange edge = hands on, fit-to-window scaling, T timer. `slides/present.js` and `slides/wirabot.css` hold the system.
- Notebooks: `report()` prints his 0.95 m yardstick and your best so far; Lab 2a prints a verdict and its GIF fallback honours
  `TURN`; Lab 2b/2c/3 have friendly import guards and a "film it" cell; Lab 2d is two notebook dials (`make_feet`) instead of
  hand-editing XML; Lab 2e has a `SERVO_LAG_MS` dial and a tight / bad benchmark; Lab 3 shows the 0.95 m target.
- Re-measured instructor-card numbers (mujoco 3.17): period ×0.9 = 1.27 m, ×0.8 = 1.29 m, ×0.7 falls at ≈ 4.0 s;
  crouch falls at ≈ 0.55 s; clown feet = 0.30 m.
- Fixed: `tools/make_gif_assets.py` looked for `test_compare.png` (Lab 2e saves `model_vs_reality.png`); orbit-camera yaw used
  the wrong quaternion term; `record_gif` now stops on non-finite physics like `run()`.
- Still to do: a bundled reinforcement-learning demo clip (Deck 3 slide 2 expects one), and a shared on-screen
  leaderboard (each group has its own laptop, so it needs the projector or a whiteboard).

## Pre-class pass (per `PLAN.md` deliverable #9)

Run every notebook end-to-end on all three laptops, plus the GIF render, the
browser-sim offline fallback, and the serial cheat-card rehearsal. See the
extended checklist in the internal improvement notes.
