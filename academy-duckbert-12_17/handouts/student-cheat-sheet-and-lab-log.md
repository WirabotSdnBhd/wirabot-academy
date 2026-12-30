# Duckbert Crew Cheat Sheet & Lab Log

**Student handout · ages 12–17 · print double-sided (A4)**

> One laptop + one robot per group. Work as a crew, not as four passengers.
> Page 1 is your survival guide. Page 2 is where your group records every attempt.

---

## Page 1 of 2 · Crew roles, JupyterLab, and the maths decoder

### Crew roles — 3–4 students per laptop & robot

**Rotate at every new notebook.** Everyone must be Pilot once before anyone is Pilot
twice. The Pilot never drives two notebooks in a row.

| Role | You are in charge of | The non-negotiable |
| ---- | -------------------- | ------------------ |
| **Pilot** | Keyboard and mouse. Types the `# EDIT ME` value and runs the cell. | **Nobody drives two notebooks in a row.** Hand over the keyboard at every new lab. |
| **Navigator** | Reads the notebook step aloud and keeps the crew on the current cell. | Calls out the group's **prediction out loud** *before* the Pilot presses `Shift+Enter`. |
| **Scribe** | Writes every prediction, dial value, distance, and fall time into the Lab Log on page 2. | If it is not written down, it did not happen. One row per attempt. |
| **Spotter / Safety Officer** | Watches the floor mat during physical runs. Checks the foot sizes and reads results off the screen. | Keeps hands back from moving legs; calls **Stop** if a servo buzzes or the robot is stuck. |

*Groups of 3:* the Spotter also acts as Scribe. *Groups of 4:* one person per role.

---

### 5-minute JupyterLab survival guide

| I want to… | Do this |
| ---------- | ------- |
| **Run a cell** | Press `Shift + Enter`, or click the `▶` button. Nothing runs until you do. |
| **Start the lab** | **Always run Cell 1 first** (`from duckbert_common import *`). Every later cell depends on it. |
| **Change a dial** | Only edit the number after `# EDIT ME`. Change one dial at a time so you know what caused the result. |
| **Undo an accidental edit** | `Ctrl + Z`. If that fails, re-type the original value from the notebook instructions. |
| **Foot sizes** | Lab 2d has two dials, `FOOT_LENGTH_MM` and `FOOT_WIDTH_MM`. Change the numbers, then `Shift + Enter`. |
| **Know what happened** | Read the last line: `SURVIVED 12 s - walked 1.04 m` or `FELL after 0.79 s - walked … m`. |
| **Things look stuck** | `Kernel → Restart Kernel and Run All Cells`. Then run Cell 1 again. |
| **Before clicking Reset** | **Call the instructor.** Reset wipes your group's edits and results. |

> **Golden rule:** one laptop, one notebook, one battery-powered robot per group.
> Do not open the same notebook twice — outputs and saved files get mixed up.

---

### Math & jargon decoder (12–17 edition)

#### Radians → degrees cheat table

Multiply radians by **57.3** to get degrees. (A full circle is `2π rad = 360°`.)

| Radians | Degrees | Where you meet it |
| ------- | ------- | ----------------- |
| `1 rad` | **≈ 57.3°** | the conversion factor |
| `0.086 rad` | **≈ 5°** | hip neutral (where the hips sit) |
| `0.15 rad` | **≈ 9°** | hip swing (stride size) |
| `0.19 rad` | **≈ 11°** | knee swing (knee lift) |
| `−0.228 rad` | **≈ −13°** | neutral crouch |
| `−0.58 rad` | **≈ −33°** | deep crouch (Challenge 2) |

#### Hz & timing — why 50 Hz and 500 Hz both matter

| Number | Meaning | In human terms |
| ------ | ------- | -------------- |
| **50 Hz** | 50 commands per second, one every **20 ms** | faster than a human blink (**≈ 150 ms**) |
| **500 Hz** | the physics engine solves foot contact every **2 ms** | 10 physics steps for every command |
| **12 s run** | 600 commands · 6,000 physics steps | one lab attempt |

#### Key terms

| Term | Plain-English meaning |
| ---- | --------------------- |
| **Servo** | A motor with a built-in position controller. You ask for an angle; it drives itself there. |
| **Gait** | The repeating pattern of leg movements that makes a walk. In this course a gait is **18 numbers**. |
| **Roll** | Tipping **side-to-side**, like a cartwheel. This is the direction he tips over in the race. |
| **Pitch** | Leaning **forward or backward**, like nodding "yes". |
| **Open-loop** | A wind-up toy: play the motion and hope. No sensing, no correction. |
| **Closed-loop** | **Sense → decide → act**, over and over. The robot feels a tip and corrects it. |
| **P-term (`ROLL_GAIN`)** | **P = Proportional.** Pushes back based on **how far** he tipped. `ROLL_GAIN = 0.4` means a **10°** tip makes the hips lean **4°** back. |
| **D-term (`ROLL_RATE_GAIN`)** | **D = Damping** (also called *Derivative*). Acts like a **shock-absorber brake** on his tipping **speed** — it only cares how *fast* he is tipping, not how far. |
| **CSV** | A **spreadsheet file** of saved sensor numbers: plain text, one row per moment, commas between values. |
| **XML** | The **text file that describes his 3D body** — the shapes, where they sit, and the invisible collision boxes (`my_robot.xml`). |
| **Sim-to-real gap** | The simulator is a guess about reality. A controller that wins in sim can lose on hardware. |

<!-- PRINT: PAGE BREAK -->

---

## Page 2 of 2 · Group Lab Log

**Group:** ____________________  **Laptop:** ________  **Robot:** ________

> Write the prediction **before** the run. Then write what actually happened.
> Record fall time as well as distance — the *time* is often the interesting number.

### Lab 2b — `lab2b_five_dials` (the five dials)

| Pilot name | Dial value | Our prediction | Survived or fell? (fall time) | Distance (m) |
| ---------- | ---------- | -------------- | ----------------------------- | ------------ |
|  | Baseline — untouched |  |  |  |
|  | Challenge 1: `STRIDE_FACTOR = 2.0` |  |  |  |
|  | Challenge 2: `CROUCH_ADD = −0.35` |  |  |  |
|  | Speed attempt 1: `PERIOD_FACTOR = ____` |  |  |  |
|  | Speed attempt 2: `PERIOD_FACTOR = ____` |  |  |  |
|  | Speed attempt 3: `PERIOD_FACTOR = ____` |  |  |  |

**Group speed record:** ________ m in 12 s, with `PERIOD_FACTOR = ______`.

---

### Lab 2c — `lab2c_make_him_fall` — halve the gap (binary search): hunt the exact `SHOVE` cliff

**What is the `SHOVE` number?** It is a sideways kick, measured as a spin speed in
**rad/s**. `SHOVE = 2.0` is a **firm nudge**; `SHOVE = 6.0` is a **hard sideways kick**.

Start between **2.0** (survives) and **6.0** (falls). Each attempt halves the gap.
Circle the **last survive** and the **first fall**; the cliff is between them.

| Attempt | `SHOVE` | Our prediction | Survived or fell? | Distance (m) / fall time (s) |
| ------- | ------- | -------------- | ----------------- | ---------------------------- |
| 1 | 2.0 |  |  |  |
| 2 | 6.0 |  |  |  |
| 3 |  |  |  |  |
| 4 |  |  |  |  |
| 5 |  |  |  |  |
| 6 |  |  |  |  |
| 7 |  |  |  |  |
| 8 |  |  |  |  |

**Exact cliff:** survives at `SHOVE = ______`, falls at `SHOVE = ______`.

---

### Lab 2d — `lab2d_bigger_feet` (foot size in mm)

Two dials: `FOOT_LENGTH_MM` and `FOOT_WIDTH_MM`. His real foot is **54 × 41 mm**. Clown shoes: **110 × 70 mm**.

*Curious?* The simulator stores each foot box as a **half**-size in metres: `.027 m` = 27 mm from the centre to the edge,
so **54 mm** in total. The notebook does that maths for you.

| Sole size | `SHOVE` | Survived or fell? | Distance (m) | How did he move? |
| --------- | ------- | ----------------- | ------------ | ---------------- |
| 54 × 41 mm (real feet) | 5.0 |  |  |  |
| 110 × 70 mm (clown feet) | 5.0 |  |  |  |
| 110 × 70 mm (clown feet) | 8.0 |  |  |  |

**Why do huge feet walk worse, even when they survive?** ______________________________
_____________________________________________________________________________________

*(Hint: the old foot is never really free — he shuffles on skis instead of stepping.)*

---

### Lab 3 — `lab3_race` (be the controller: hunt the gain)

**Phase 1 — blind:** `ROLL_GAIN = 0`. One attempt is enough — he is an **unplugged NPC**:
a wind-up toy with no senses.

**Phase 2 — hunt the sweet spot:** pick your own values. Use **3–5 attempts** and write
the number you chose in the `ROLL_GAIN` column. Candidates to hunt through:
`0.1, 0.2, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7`.

| Pilot name | `ROLL_GAIN` (you choose) | Our prediction | Survived or fell? | Distance (m) / fall time (s) |
| ---------- | ------------------------ | -------------- | ----------------- | ---------------------------- |
|  | `0` (blind — unplugged NPC) |  |  |  |
|  |  |  |  |  |
|  |  |  |  |  |
|  |  |  |  |  |
|  |  |  |  |  |
|  |  |  |  |  |

**Bonus — `P_FACTOR`:** re-time the wave on top of your best gain.

| `ROLL_GAIN` | `P_FACTOR` | Our prediction | Survived or fell? | Distance (m) |
| ----------- | ---------- | -------------- | ----------------- | ------------ |
|  | 0.85 |  |  |  |
|  | 0.8 |  |  |  |
|  | 0.7 |  |  |  |

**Before Hard Mode — what the two extra dials do:** `ROLL_RATE_GAIN` (the D-term) is a
**shock-absorber brake on how fast he is tipping**; `PITCH_GAIN` keeps his
**front-to-back balance** (so he does not nod forward or backward).

**Hard Mode (15–17 only):** add a D-term and pitch feedback.

| `ROLL_GAIN` | `ROLL_RATE_GAIN` (D-term) | `PITCH_GAIN` | Our prediction | Result | Distance (m) |
| ----------- | ------------------------- | ------------ | -------------- | ------ | ------------ |
|  |  |  |  |  |  |
|  |  |  |  |  |  |
|  |  |  |  |  |  |

**Winning setting:** `ROLL_GAIN = ______` · `P_FACTOR = ______` · distance **______ m** ·
Pilot: ____________________

**One sentence — why is the sweet spot so narrow?** ___________________________________
_____________________________________________________________________________________

---

### What You Proved Today — Your Dinner-Table Brag Card

**Our Crew's Best Numbers:** Fastest 12 s walk (Lab 2b): **______ m** · Biggest shove survived (Lab 2c): **______ rad/s** · Winning balance reflex (Lab 3 `ROLL_GAIN`): **______** (**______ m**)

| Movie Myth (12:00 PM) | Real Robotics (What You Proved by 4:00 PM) |
| --------------------- | ------------------------------------------ |
| **"An RC car or metal suit is a robot."** | **A machine is only a robot if it runs Sense → Think → Act on its own.** Duckbert checks his inner-ear gyro **50 times a second** to command his 6 servo muscles. |
| **"Walking is easy — the AI voice is the hard part."** | **Walking on two legs is a controlled fall.** With **0 ankles** and a **< 3 mm** balance point, one tiny wobble without feedback floors him. |
| **"Coding a walk = typing 10,000 secret lines."** | **A walking gait is a recipe of 18 numbers (dials).** We changed single dials (step speed, stride size, crouch), predicted the result, and tested it in MuJoCo. |
| **"If it works on the computer, it works in real life."** | **The Sim-to-Real Gap:** crashing 20 times in sim costs **$0**, and you can even cheat with 110 mm invisible clown shoes — but real $2 plastic gears bend, lag, and have wiggle room. |
| **"Max sensitivity = better balance."** | **Feedback has a narrow Goldilocks zone:** `0` is a blind NPC (falls at 5.5 s), `0.7` shakes itself apart, and `~0.4` walks. **Reinforcement Learning (AI)** runs thousands of virtual clones millions of times to discover those numbers automatically. |
