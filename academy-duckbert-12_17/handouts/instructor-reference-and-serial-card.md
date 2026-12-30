# Instructor Reference & Serial Card

**Duckbert 4-hour course · instructor copy · MuJoCo 3.17 · 12 s runs**

> Keep this beside the projector laptop. Every number below was validated on
> **mujoco 3.17.0** (`labs/requirements.txt`). Other versions shift results — especially
> fall times — so re-run the baseline if the pin changes.

---

## Page 1 of 2 · Expected outputs, serial console, Lab 3 finale

### Expected simulation outputs & cliff cheat-card

Each run also replays under its cell (green line = 0.95 m; orange plates = the physics foot boxes).
Too slow on a laptop? `REPLAYS = False` near the top of `labs/duckbert_common.py`.

| Lab | Setting / attempt | Expected output | Teaching point |
| --- | ----------------- | --------------- | -------------- |
| **Lab 2a** first flight | default fitted gait, viewer, 12 s | walks; `TURN` changes direction left/right; film cell plays it and saves `output/flight.gif` | physics is real; commands at 50 Hz, contact at 500 Hz |
| **Lab 2b** baseline | untouched `my_gait.json` | **SURVIVED 12 s · ≈ 0.95 m** | this is the healthy reference — a fall here means a bad pin or checkout |
| **Lab 2b** challenge 1 | stride ×2 (`STRIDE_FACTOR = 2.0`) | **FELL at ≈ 0.79 s** | bigger steps without matching timing = face-plant |
| **Lab 2b** challenge 2 | deep crouch (`CROUCH_ADD = −0.35`, knee ≈ −0.58 rad) | **FELL at ≈ 0.55 s** | fitted numbers only work near the pose they were fitted in |
| **Lab 2b** speed record | `PERIOD_FACTOR = 0.9` | **SURVIVED · ≈ 1.27 m** | shorter cycle = faster, still stable |
| **Lab 2b** speed record | `PERIOD_FACTOR = 0.8` | **SURVIVED · ≈ 1.29 m** | class record territory; barely faster than 0.9 |
| **Lab 2b** speed record | `PERIOD_FACTOR = 0.7` | **FELL at ≈ 4.0 s** | the cliff: timing has a limit |
| **Lab 2c** shove hunt | `SHOVE = 2, 3, 4` | **SURVIVED 12 s** (wobble dies out) | the controller recovers |
| **Lab 2c** shove hunt | `SHOVE = 4.5, 5` | **FELL after the shove** | cliff between 4 and 4.5 |
| **Lab 2d** big feet | default dials (54 × 41 mm), `SHOVE = 5.0` | **FELL** | same shove that floored him in Lab 2c |
| **Lab 2d** big feet | `FOOT_LENGTH_MM = 110`, `FOOT_WIDTH_MM = 70`, `SHOVE = 5.0` and `8.0` | **SURVIVED · ≈ 0.30 m** | survives but **shuffles/skis**, about 3× less distance (−68%) |
| **Lab 2e** model vs reality | Lab 1 CSV, or `demo_walk.csv` with `SERVO_LAG_MS = 80` + `NOISE = 1.0` (the demo alone is a clean synth: 0.001 rad error; NOISE adds chatter, demo file only) | commanded joints smooth vs real joints lag/jag; real gyro smaller and noisier | the sim is a guess; reality is messier |
| **Lab 3** phase 1 | `ROLL_GAIN = 0` (blind) | **FELL at ≈ 5.50 s** | wind-up toy: no sensing, no recovery |
| **Lab 3** phase 2 | `ROLL_GAIN = 0.1–0.2` | **SURVIVED / walks 0.16–0.31 m** | too little feedback = half-blind |
| **Lab 3** phase 2 | `ROLL_GAIN = 0.3–0.35` | **FELL** | feedback starts fighting the gait |
| **Lab 3** phase 2 | **`ROLL_GAIN = 0.4`** | **SURVIVED · ≈ 0.89 m** | the narrow sweet spot |
| **Lab 3** phase 2 | `ROLL_GAIN = 0.45–0.7` | **FELL** | too much gain is worse than none |
| **Lab 3** bonus | `ROLL_GAIN = 0.4` + `P_FACTOR = 0.85` | **SURVIVED · ≈ 0.98 m** | optimization stacked on feedback |

**If a group's numbers disagree:** first check the MuJoCo pin, then `./reset.sh`, then the
`duckbert` checkout. Do not re-tune the class around a stray result.

---

### Serial console command card (USB, `115200` baud)

Open a serial terminal at **115200 8N1**, one command per line, and type **`h` first** —
the firmware prints its own authoritative list. Commands are case-sensitive.

| Command | What it does | Example | Notes |
| ------- | ------------ | ------- | ----- |
| **`h`** | print help | `h` | do this on every new firmware build; syntax wins over this card |
| **`w`** | start walking | `w` | robot must be awake and on the mat |
| **`s`** | stop walking / stop motion | `s` | use immediately after a fall or jam |
| **`c`** | calibration pose | `c` | holds the neutral stance so you can check horns |
| **`p`** | print current gait / trim parameters | `p` | record before and after any change |
| **`I` / `F`** | scale IMU feedback gain | `F 0`, `F 1` | `F 0` = feedback off; `F 1` = nominal fitted strength; values >1 = stronger. `I` reports/toggles the IMU feedback path on most builds — confirm with `h`. |
| **`amp`** | stride amplitude scale | `amp 1.2` | fraction of the fitted stride; aggressive values fall quickly |
| **`T`** | gait period | `T 0.42` | **seconds per gait cycle**, not steps; smaller = faster |
| **`r`** | reset trims | `r` | returns trims to defaults — **does not** reset the gait |

> **Console hygiene:** one program per serial port. Close the Arduino Serial Monitor and
> the web control page before opening your terminal, or the port will be busy. Keep the
> robot on USB **only** for setup/calibration; walking runs stay on battery.

---

### Lab 3 real-robot finale — run it honestly

**Why the sim's `ROLL_GAIN` is not one C++ variable.** In `lab3_race.ipynb` the student
rule computes `lean = LS·sin + LC·cos − ROLL_GAIN·roll`: a proportional term on the
**measured body roll angle**, added straight to the hip-roll target. The real firmware's
`step_control()` is a different, fully fitted gait family: it closes the loop with its own
mix of roll/pitch angle and gyro-rate feedback (the four IMU reflex gains already baked
into `my_gait.json`), and that mix is not exposed as a single `ROLL_GAIN` constant.
The firmware's IMU feedback multiplier (`I`/`F`) **scales the whole fitted feedback term**
— it cannot add the sim's extra P term. So transfer is **relative, not numeric**: off,
nominal, or stronger. Say that out loud to the class; it is the lesson, not a failure.

**Suggested relative mapping** (rehearse once before class — treat as starting points):

| Winning sim setting | Firmware starting point | Expect |
| ------------------- | ----------------------- | ------ |
| `ROLL_GAIN = 0` | `F 0` (or open-loop gait) | tips over like Phase 1 |
| `ROLL_GAIN = 0.1–0.2` | `F 0.5` | weak correction, may still wander/fall |
| `ROLL_GAIN = 0.3–0.35` | `F 0.75` | marginal |
| **`ROLL_GAIN = 0.4`** | **`F 1.0`** | nominal fitted feedback — best chance of a walk |
| `ROLL_GAIN = 0.45–0.7` | `F 1.2–1.5` | stronger; may fight the gait, like the sim |
| `P_FACTOR = 0.85` | `T` = current period × 0.85 | read the current period with `p` first |
| stride dial changes | `amp <factor>` | same relative idea; keep changes small |

**Exact 3-step live demo (last ~10 min):**

1. **Show the robot blind.** Reset trims (`r`), zero the feedback (`F 0`), place him on
   the mat, and start (`w`). Let the class watch him tip over without correction — the
   physical version of `ROLL_GAIN = 0`. Call `s`, pick him up **powered off** if needed.
2. **Dial in the winner's relative strength.** Enter `F 1.0` for a winning `ROLL_GAIN`
   of ≈ 0.4 (use the mapping table), plus `T`/`amp` only if the group used `P_FACTOR` or a
   stride dial. Confirm with `p`, then `w` for the same 12 s attempt on the mat. Spotter
   kneels at the edge; let the mat catch the fall.
3. **Debrief the gap.** Ask: *"The sim's gain was a number; the robot only has a
   multiplier — why?"* Land it: the real controller is a different fitted family, masses
   and friction are estimates, and servo lag/backlash are real. Hand-tuning transferred
   only approximately. **RL bridges that gap** by optimizing inside a simulated world
   until the policy is robust to the mismatch — then compressing it onto the ESP32.

> Safety: robot **powered off** while passed between people; fingers clear of hip/knee
> linkages; if a servo buzzes after a fall, hit `s` and give it a 2-minute cooldown.

<!-- PRINT: PAGE BREAK -->

---

## Page 2 of 2 · Calibration check & quiz answer key

### Quick calibration cheat-sheet — the 5-step pre-class pass

Do this **before students arrive**; it replaces digging through the zip archive mid-class.

1. **Connect and open.** Robot **off**, USB cable in, open the `/calibrate` page (or the
   repo's calibration tool) and select the port at **115200**. One program per port.
2. **Neutral pose.** Send `c` (calibration pose). All six horns should sit at the neutral
   stance; a horn that is visibly off is usually **half a tooth** out — reseat it.
3. **Trim each joint.** Use the page's sliders/buttons one joint at a time: hips level,
   knees even, no servo straining at the end stop. Save the trims.
4. **Verify and test.** Send `p` and read the values back. Put him on the mat and walk
   `w` for 2–3 s; if he lists or circles, adjust the roll trim and repeat once.
5. **Record and release.** Note the final trims on the group's sheet, power off, unplug
   USB. `r` resets trims to defaults — only use it if a previous group left a mess.

**Fast triage:** lists/circles → horn half a tooth or roll trim · one leg dead → servo
connector/horn · jitters → low battery or shared 5 V rail · port busy → close the other
program. Spare parts and the LiPo protocol are in
[`safety-and-crash-kit.md`](safety-and-crash-kit.md).

---

### Wrap-up quiz — printable answer key

**Q1. On Duckbert, point at the muscles, the brain, and the inner ear.**
**A:** muscles = the six **SG90 servos** · brain = the **Seeed XIAO ESP32-C3** ·
inner ear = the **MPU-6050 gyroscope/accelerometer**. (Accept pointing at the real robot
or the diagram; the words must match the parts.)

**Q2. Why do engineers simulate first?**
**A:** Because a fall in simulation costs nothing — on hardware it costs servos, frames,
batteries and time. Simulation is cheap, safe and fast to repeat, so you try the bad ideas
there first.

**Q3. What does the gyro tell the firmware?**
**A:** **Which way he is falling** — the roll rate (and, with the accelerometer, the tip
angle). It is the signal the rock-then-step rule decides on, 50 times per second.

**Q4. Closed vs open loop — Duckbert is which? Side-to-side? Front-to-back? Inside each servo?**
**A:** **Closed-loop side-to-side** (gyro feedback catches the tip). **Open-loop
front-to-back** (the swing is a timed trajectory, not sensed). **Inside each SG90**, a
small proportional/PD position loop on its control chip chases the commanded angle —
in plain words, a **spring stiffness (P) + shock-absorber brake (D)** chasing the target
angle.

**Q5. What does reinforcement learning replace?**
**A:** The **human-written rule** — the walking rule a person designed and coded by hand
(Topic 6, and the students' own Lab 3 attempt). RL learns the behavior from a score
instead of someone writing the rule.

**Bonus B1 (Learning Outcome 4 — gait prediction).** *You double the hip and knee swing
but leave the period alone. Predict the result and explain.*
**A:** He takes huge steps but **falls almost immediately** (≈ 0.79 s). Amplitude alone
is not speed: the fitted gait's timing and balance feedback were tuned for that stride
size, so a bigger stride leaves the foot planted too long and the body outruns its base.
Prediction, not the exact number, is what earns the mark.

**Bonus B2 (Learning Outcome 6 — ROS 2 architecture).** *In a ROS 2 Duckbert stack, which
node publishes `/cmd_vel`, what does the bridge node do, and why does the balance loop
stay on the ESP32?*
**A:** A **joystick or navigation node** publishes `/cmd_vel` (a `geometry_msgs/Twist`:
forward speed + turn rate). A **bridge node** subscribes to it and converts it into USB
serial commands for the robot. The tight **balance loop stays on the ESP32** because it
must run at 50 Hz with no network jitter — Wi-Fi latency would make him fall. Heavy
thinking (planning) can live on the big computer; reflexes stay local.

> Scoring: no points needed. The goal is that every group can answer Q1–Q5 in their own
> words, and at least one student per group attempts a bonus question.
