# Build a Walking Robot: 4-Hour Robotics Module

A beginner-friendly, hands-on robotics course for 12–17 year olds, built around
[Duckbert](../duckbert/README.md) — a tiny open-source 3D-printed biped that walks on six of
the cheapest servos you can buy.

- **Audience:** 12–17 yr olds, no prior robotics/programming assumed
- **Duration:** 4 hours (240 min) including 3 × 10 min breaks
- **Format:** short talks + hands-on labs; students work in groups of 3–4 — one robot + one laptop per group
- **Hardware:** several physical Duckberts (each on his own battery), 3 group laptops + instructor
  laptop/projector. MuJoCo runs fine on laptop CPUs — that covers every lab in this course; only RL
  *training* needs GPU farms, which is exactly why RL is a demo here, not a lab.

---

## 1 · Learning outcomes

By the end, students can:

1. Name the main parts of a robot (actuators, controller, sensors, structure, power) and point at
   each one on Duckbert.
2. Explain closed-loop control in plain words, using Duckbert's "rock, then step" rule.
3. Run a physics simulation (MuJoCo), explain why engineers simulate before building, and name the
   tools used in research/industry (MuJoCo, Isaac Lab, Gazebo).
4. Change a walking gait's parameters, predict what will happen, and check it in simulation.
5. Describe (concept level) what reinforcement learning is and how a *learned* policy differs from
   a *hand-written* rule.
6. Describe what ROS 2 is (nodes, topics, `/cmd_vel`) and where it would sit in Duckbert's architecture.

---

## 2 · Materials checklist

**Per group (3–4 students):**

- [ ] 1 × laptop with the sandbox environment pre-set (§4) and tested **the day before**
- [ ] 1 × assembled Duckbert on his own battery, recently calibrated — no tether while driving
- [ ] 1 × USB cable (only for calibration, firmware flashes and `wifi_join.py` setup)
- [ ] 1 × printed calibration cheat-sheet ([`docs/calibration.md`](../duckbert/docs/calibration.md))
- [ ] 1 × printed student handout — crew roles, JupyterLab survival guide, maths decoder and all lab-log tables
      ([`handouts/student-cheat-sheet-and-lab-log.md`](handouts/student-cheat-sheet-and-lab-log.md))
- [ ] 1 × printed instructor card — expected outputs, serial commands, calibration pass, quiz key
      ([`handouts/instructor-reference-and-serial-card.md`](handouts/instructor-reference-and-serial-card.md))
- [ ] 1 × printed safety briefing, delivered before the robots come out
      ([`handouts/safety-and-crash-kit.md`](handouts/safety-and-crash-kit.md))

**Class / instructor:**

- [ ] Instructor laptop + projector / big screen
- [ ] Venue Wi-Fi verified (robots and browser sim both use it); phone hotspot as backup
- [ ] Spare parts kit: 2–3 SG90 servos + horns, 1 spare ESP32-C3, 1 spare Mini560 buck, 1 spare 2S LiPo pack, screws, zip ties
- [ ] Spare **3D-printed legs, feet and hip brackets** (2 shins, 2 feet, 1 hip bracket minimum) — printed before class
- [ ] Hand tools: hex driver, small Phillips, flush cutters, electrical tape, multimeter
- [ ] **LiPo-safe charging bag + cell voltage checker** (swap at 3.6 V/cell; storage 3.8 V/cell)
- [ ] Foam mat, towels or chocks to catch falls — Duckbert *will* fall during labs, that's the point
- [ ] Whiteboard for the "why did he fall?" debriefs

---

## 3 · Schedule at a glance

| Clock | # | Block | Time |
| ---------- | - | ------------------------------------------- | ---- |
| 0:00–0:10 | 1 | History of robotics (trimmed) | 10m |
| 0:10–0:30 | 2 | Meet Duckbert: anatomy + live walk | 20m |
| 0:30–1:00 | 3 | **Lab 1** — drive him (sim → real) | 30m |
| 1:00–1:10 | — | *Break 1 (10m)* | |
| 1:10–1:35 | 4 | Simulation in industry + ROS 2 intro | 25m |
| 1:35–2:25 | 5 | **Lab 2** — MuJoCo sandbox: break the gait | 50m |
| 2:25–2:35 | — | *Break 2 (10m)* | |
| 2:35–2:55 | 6 | How he actually walks: `step_control()` | 20m |
| 2:55–3:25 | 7 | **Lab 3** — be the controller (gait race) | 30m |
| 3:25–3:35 | — | *Break 3 (10m)* | |
| 3:35–3:50 | 8 | RL demo + wrap-up quiz | 15m |
| 3:50–4:00 | — | Slack / overrun absorption | 10m |

Optional 4th break: a 5-min stretch mid-way through Lab 2 (≈2:05) if the room is restless.
Labs 1 and 3 are per-group on their own laptops; Lab 2 is instructor-led with every group running
the attempts on their own machine.

### 3.1 · Group roles & age differentiation (12–14 vs 15–17)

Every group of 3–4 works as a **crew**, and the roles rotate **at every new notebook**:

| Role | Owns | Non-negotiable |
| ---- | ---- | -------------- |
| **Pilot** | keyboard + mouse, runs the cells | **nobody drives two notebooks in a row** |
| **Navigator** | reads the notebook step aloud | calls the group's **prediction out loud** before `Shift+Enter` |
| **Scribe** | the printed Lab Log | writes every prediction, dial value, distance and fall time |
| **Spotter / Safety Officer** | the floor mat during physical runs | checks sole sizes/charts, keeps hands back, calls **Stop** on a buzz |

Groups of 3 merge Scribe + Spotter. The printed roles card lives in
[`handouts/student-cheat-sheet-and-lab-log.md`](handouts/student-cheat-sheet-and-lab-log.md);
the instructor card (expected outputs, serial commands, quiz key) is
[`handouts/instructor-reference-and-serial-card.md`](handouts/instructor-reference-and-serial-card.md).

**12–14 yr olds — scaffold the maths, not the curiosity.**
- Hand out the radians→degrees table (page 1 of the student handout) and allow a calculator
  or phone calculator; never require mental `× 57.3`.
- Keep the language concrete: "double this number", "make the step 9° bigger", not symbolic
  algebra. The Navigator reads; the Pilot only types; the Scribe writes.
- Pre-fill the first Lab Log row together as a class, then let groups own the rest.
- Circulate every 3–4 minutes during Lab 2; check that each group can say *what they changed*
  and *what they predicted* before they run.

**15–17 yr olds — stretch without changing the core lab.**
- Finish the standard gain hunt, then open **Hard Mode** in `lab3_race.ipynb`: add
  `ROLL_RATE_GAIN` (a D-term on roll rate) and `PITCH_GAIN`, and compare with the plain P
  controller. Ask them to explain why damping can stabilise a gain that otherwise oscillates.
- Run the `P_FACTOR` bonus as a proper two-variable search, and require a written
  before/after prediction for each attempt.
- Expect them to explain the sim-to-real gap in their own words; the serial finale debrief
  (instructor card) is aimed at this age band.

**Topic 5 pacing note (if the block runs tight).** Pre-open JupyterLab and run each
notebook's **Cell 1** before class, so groups do not lose five minutes to imports. If you are
behind, run **Lab 2a as a 3-minute live demo** on the projector (open the viewer once, change
`TURN` once) and send groups straight to the Lab 2b baseline. The non-negotiables are the Lab 2b
baseline, one stride/crouch fall, and the Lab 2c cliff — Labs 2d and 2e can be projected or done as
homework.

---

## 4 · Sandbox environment (3 group laptops)

> **Windows 11 laptops:** use the offline USB kit in [`windows/README.md`](windows/README.md).
> It creates the same sandbox under `C:\DuckbertCourse`, needs no admin rights or network, and
> includes a PANIC remover for handing the laptop back clean.

Every lab runs MuJoCo **natively on the group laptops** — real screens, real interactive viewer,
CPU-only, no GPU needed. The sandbox's job is not isolation; it is **fast, boring, reliable
cleanup** between groups and sessions.

### What's on each laptop

- Python 3.10+ venv at `labs/.venv`, created by `./setup.sh` from
  [`labs/requirements.txt`](labs/requirements.txt) (MuJoCo bindings, matplotlib, JupyterLab).
- The Duckbert repo checkout, pristine, sitting next to the `course/` folder.
- A `course/labs/` folder with the **six lab notebooks** (and their still pictures in `pictures/`), the
  shared `duckbert_common.py` module with its drawing helper `duckbert_replay.py`, and pristine copies of everything students edit (`my_gait.json`, `my_robot.xml`) plus a synthetic
  `demo_walk.csv` so Lab 2e runs before Lab 1 produces a real recording.
- A `course/labs/output/` folder where all plots and results land.

### Reset flow

Two tiers:

1. **Between groups / attempts (seconds):** `course/labs/reset.sh`
   - copies the pristine notebooks, `my_gait.json`, `my_robot.xml` and `demo_walk.csv` back,
   - empties `output/`,
   - prints "sandbox clean".
2. **Full reset (minutes, if the venv or repo got mangled):** delete `labs/.venv`, re-run
   `./setup.sh`, and `git -C ../duckbert checkout .` the repo.

Everything students touch lives in `course/labs/`; the repo itself is never edited during class.

### Replays

Every experiment prints its score, then plays the same run under the cell: distance lines on the
floor, a green line where his normal walk ends (0.95 m), `SHOVE!` and `FELL` labels, slow motion for
quick falls. The orange plates under his feet are the boxes the physics stands on. A replay loops and
cannot be paused. **If a laptop is slow to draw them,** set `REPLAYS = False` near the top of
`labs/duckbert_common.py` and restart the kernel; scores, charts and film cells keep working.

---

## 5 · Topic details

### Driving the slides

Three plain-HTML decks in [`slides/`](slides/). Open one in Chrome, Edge or Firefox and press **F** for fullscreen
(the slide scales to any projector). **Dark slides mean eyes up** (watch, vote, listen); **light slides with an
orange edge mean laptops open**. **Space or → shows the next build step** (an answer, a card, a rung of the ladder)
and then moves on; **R** reveals the whole slide; **T** starts a 30-second timer with music (**T** again ends it
early on a gong, once more hides it, so turn the sound on); **N** shows these speaker notes without un-blurring any
spoiler. Predict-then-reveal slides are meant to be voted on *before* you press →.

---

### Topic 1 — History of robotics (10 min)

**Goal:** robots are old, walking robots are *new*, and the hard part is not the parts.

- 0–2m · Warm-up: "robot or not?" (thermostat? RC car? Roomba?). Hands up for each card **before** the
  verdict builds. Land on *sense → think → act*.
- 2–7m · Whistle-stop tour, one slide each: Unimate (1961, first industrial arm) → Mars rovers →
  Roomba (robots enter homes) → Boston Dynamics Atlas/Spot, Unitree humanoids. Close with one spoken
  line: warehouse arms, delivery robots and drones all run the same sense → think → act loop.
- 7–10m · The punchline: for 60 years robots were great at fixed, repeated motion and terrible at
  walking. Show 20 seconds of classic humanoid fail compilation, then Duckbert walking. Question to
  leave hanging: *"he has no ankles — how is this possible? Hold that thought."* Then **place your
  bets** (next slide): *"No ankles. Can he walk?"* Thumbs up or down, count the room out loud, press →
  and the walking GIF starts from its first frame. Everyone has now made a prediction in the first ten minutes.

> Keep it tight. This block exists to set up "walking is hard" — resist rabbit holes.

---

### Topic 2 — Meet Duckbert: anatomy of a robot (20 min)

**Goal:** every abstract robot word maps to a thing students can touch.

- 0–6m · **3-minute safety briefing (its own slide, before the robot leaves your hands), then the parts
  tour** (pass one around **powered off**; the body-plan slide is six one-job cards: Muscles, Brain,
  Inner ear, Face, Skeleton, Food):
  6 × SG90 servos (muscles), ESP32-C3 (brain),
  MPU-6050 gyroscope (inner ear), OLED (face), 3D-printed frame (skeleton), 2S LiPo + Mini560 5 V buck (see [`power/power.md`](power/power.md))
  (food). Show the printed parts and CAD on screen ([`print/`](../duckbert/print),
  [`cad/v1.3/`](../duckbert/cad/v1.3)).
  Say the three rules before the robot leaves your hands: **power off whenever it is passed
  around**, **fingers clear of the hip/knee linkages**, and **a buzzing or jammed servo means
  Stop now, then a 2-finger hot-servo check**. Full script:
  [`handouts/safety-and-crash-kit.md`](handouts/safety-and-crash-kit.md).
- 6–12m · Live walk on the floor. Point at the rock, the free foot, the step.
- 12–17m · The no-ankle problem, told as a story: hips tip the whole foot because there's no ankle
  to keep it flat; at full hip roll the centre of mass moves less than **3 mm** — less than a
  coin's width. That's his entire balance budget. ([`docs/walking-limits.md`](../duckbert/docs/walking-limits.md))
- 17–19m · 3D printing, two minutes flat (one merged slide with the open-source hand-off): Duckbert's parts came off a hobby printer (~200 g of PLA);
  the same tech prints flight-ready rocket parts and surgical implants. Time-lapse video or live
  printer in the corner — no deep dive.
- 19–20m · Hand-off: *"everything you just saw is in one open-source repo — including the walking
  rule. Later you'll break it and rewrite it."*

---

### Topic 3 — Lab 1: drive him (30 min, per group)

**Goal:** zero-code success. Everyone touches the robot in the first hour.

**Setup:** one laptop + one battery-powered Duckbert per group. Each group runs
`python3 control/duckbert_web.py` on their own laptop; the robot is found automatically (USB) or
via `duckbert.local` (Wi-Fi — set up beforehand with `control/wifi_join.py`).

- 0–10m · **Browser sim first** (safe, all groups at once):
  [simulation](https://thinking0things.github.io/duckbert/) — WASD/arrows to walk and turn, space
  to pause, reset button. Touchscreen works, so phones are fine as controllers. Everyone writes one bet
  first: *what will the sim get wrong?* It gives the debrief a stake.
- 10–25m · **Real robots, one group at a time on the mat**, others spotting: Wake up → hold ▲ →
  walk → ⟲ ⟳ → stop. Bonus moves if the group behaves: push-ups, the dance.
  **Each group hits ● record** during one run — it saves every joint angle + the gyroscope at
  50 Hz to `control/logs/`. Keep that CSV; Lab 2 charts it against the simulation.
  **Keep the room busy:** run **two floor mats in parallel** if you have the space and robots,
  or have waiting groups complete the browser-sim challenge log on their worksheet (three
  falls, one turn, one prediction) so two-thirds of the room is not idle during Stage B.
- 25–30m · Debrief: what surprised you? Where does he fall? (Falls feed straight into Topic 6.)

> Instructor note — Wi-Fi vs USB: the repo itself recommends USB for walking
> ([`control/README.md`](../duckbert/control/README.md): *"over Wi-Fi the radio draws current from
> the same 5 V as the servos, and the rock gets smaller"*), and the design notes warn of 250–300 mA
> Wi-Fi TX spikes possibly browning out the servos. **Plan assumes Wi-Fi works and will be tested
> before class**; if the rock visibly weakens over Wi-Fi, fall back to USB for the walking runs.

---

### Topic 4 — Simulation in research & industry + ROS 2 in 5 minutes (25 min)

**Goal:** simulators are the industry's crash-test lab; ROS 2 is the industry's nervous system.

**Part A — why simulate (20 min):**

- 0–4m · Motivation: you cannot learn to walk by falling 10,000 times on hardware — servos strip,
  parents complain. In simulation a fall costs nothing.
- 4–7m · Tool tour in one spoken line on the why-simulate slide (no separate slide): **MuJoCo** (DeepMind, physics engine — "the one running
  Duckbert's sim"), **Isaac Lab** (NVIDIA, GPU-parallel RL training — thousands of robots falling
  simultaneously), **Gazebo** (ROS's long-time simulator). All three are free and open — the same
  tools used in PhD labs.
- 7–13m · How robots got controlled — "five ways to control a robot", a ladder that builds one rung per
  press (this frames the whole day; say "PID" aloud once, it is not on the slide):
  1. **Open loop** — a music box: play the motions, hope for the best.
  2. **PID (1920s–today)** — *proportional–integral–derivative*: steer by error, e.g. "I'm 5° off
     course, push back in proportion". Still inside ~95% of industrial control loops, and inside
     every hobby servo — Duckbert's six SG90s each run a little PD loop internally
     (`kp`, `kv` in the MuJoCo model).
  3. **Hand-written heuristics** — Duckbert's rock-then-step rule: a human watched, reasoned, coded.
  4. **Optimization / search** — let a computer tune the human's parameters (how Duckbert's gait
     numbers were fitted).
  5. **Reinforcement learning** — skip the human rule entirely; learn the behavior from reward
     (Topic 8).
  *"Today you'll touch levels 2–4 with your own hands."*
- 13–15m · Sim-to-real gap in one slide: the simulator is a guess about reality (masses,
  friction); controllers that only work in sim "overfit to the dream". Duckbert's sim models his
  v1.2 body with PLA-density mass estimates — good enough to walk, honest about being estimates.
- 15–20m · Bridge to the lab: "MuJoCo is installed on your laptops. Next block, you break him."

**Part B — ROS 2 in 5 minutes (5 min, slides only):**

- One slide: ROS 2 = a group chat for robot programs. Middleware, the "nervous system" that lets programs
  (nodes) talk by passing messages on named channels (topics). Industry standard for real robots.
- One architecture slide, Duckbert-flavoured:

```
[joystick / nav node]  --/cmd_vel-->  [bridge node]  --USB serial-->  [ESP32: 6 servos + balance]
        ROS 2 side                                                        Duckbert side
```

- One sentence on why the split is nice: heavy thinking (path planning) on a big computer, tight
  balance loop stays on the ESP32 where the Wi-Fi lag can't make him fall. Mention micro-ROS
  exists (ROS on the microcontroller itself) — do not go deeper.

---

### Topic 5 — Lab 2: MuJoCo sandbox — break the gait (50 min, instructor-led)

**Goal:** students drive a *real research tool* and learn that gaits are parameters, not magic.

**Setup (pre-class):** sandbox per §4 on every group laptop: six notebooks, each laptop's own
`labs/my_gait.json` and `labs/my_robot.xml`. Instructor projects; students shout values; every
group runs the attempts on their own machine.

**Lab 2a · First flight (8m).** Notebook `lab2a_first_flight.ipynb`: the viewer cell opens a real,
interactive MuJoCo window and walks him for 12 s. Students change the `TURN` value and re-run
(left/right) after predicting what will happen; the cell ends with a SURVIVED/FELL verdict. A fallback
film cell plays the walk in the notebook (and saves it to `output/`) if a laptop refuses to open the
window.
Point out: physics engine solving contact every 2 ms (500 Hz), commands at 50 Hz — same rate as the
real robot's firmware.

**Lab 2b · The five dials (15m).** Notebook `lab2b_five_dials.ipynb`. The gait lives in
`my_gait.json`; you turn its dials **in-cell** (factors on the loaded values) — nobody
hand-edits the JSON. The 18 numbers come in three kinds:

- **five dials (seven numbers)** the class understands and turns,
- **four reflex gains** — wired to the gyroscope, they catch him when he tips (they're why the
  sim walks closed-loop, exactly like the browser demo — foreshadow Topic 6),
- **seven wave-shape numbers** — the fine shape of the step, fitted by a computer search. Untouched.

7 + 4 + 7 = the 18 numbers in the file. (The class-facing count is "five dials" because each
swing dial is stored as a sine **and** a cosine number.)

| In the file | Dial | What it does | Starting value |
| ----------- | ----------------- | ---------------------------------- | -------------- |
| 0 | `period` | seconds per gait cycle (s) | 0.49 |
| 1 | hip neutral | where hips sit | 0.086 (≈ 5°) |
| 2 | knee neutral | crouch depth | −0.228 (≈ −13°) |
| 3+4 | hip swing | stride amplitude (radians) | 0.15 (≈ 9°) |
| 7+8 | knee swing | knee lift amplitude (radians) | 0.19 (≈ 11°) |

**0.15 and 0.19 are combined sine + cosine amplitudes** — two numbers each in the file, one
dial in your head. The table shows the resulting swing size, not a single stored value. The slide shows
the same five dials with friendly names and degrees (step speed, hip position, crouch depth, stride size,
knee lift); in the notebook a picture of the five dials appears only after the baseline run.

Run each candidate through the notebook's runner cell (no viewer window; prints distance + fall
flag, then replays the run under the cell):
edit the `EDIT ME` value, run, look. Predict → edit → run. Class challenges, in order:

1. Double the stride (hip + knee swing × 2) — go on, bigger steps must be faster. *(He
   face-plants. Stride needs timing, not just amplitude.)*
2. Crouch him deep (`knee neutral` → −0.58). *(He face-plants in half a second — the fitted
   numbers only work near the pose they were fitted in. The real robot did like a crouch;
   real-robot wisdom doesn't transfer for free. Sim-to-real cuts both ways.)*
3. Walk as fast as possible. Class record goes on the whiteboard (m in 12 s). *(×0.9 and ×0.8
   are faster and survive; ×0.7 falls — the cliff is the lesson.)*

**Lab 2c · Make him fall on purpose (10m).** Notebook `lab2c_make_him_fall.ipynb` — same gait, plus a
shove, and a plot of what the *robot felt* through its inner ear:

```python
SHOVE = 2.0    # students try 2, 3, 4, 5 ... (he survives up to 4)
result = run(gait_controller(load_gait()), seconds=12, shove=SHOVE)
report(result, seconds=12)
plot_gyro(result)
```

The runner records the gyroscope sensor (`imu_gyro`) and the body height, saves
`output/gyro_trace.png`, and prints `FELL` vs `SURVIVED` + distance. Students read the trace:
*"here's the rock, rock, rock — then the shove — then chaos."* Tie-back line: the real robot's
firmware makes decisions from exactly this kind of signal. Which is Topic 6.

**Lab 2d · Bigger feet, easier life? (8m).** Notebook `lab2d_bigger_feet.ipynb`. The two feet are invisible
collision boxes in the physics model. Students turn two dials, `FOOT_LENGTH_MM = 54` and
`FOOT_WIDTH_MM = 41` (his real foot), up to clown-shoe big, **110 × 70**, after predicting what will
happen (walks normally / survives but strangely / still falls). The notebook writes a temporary copy of
the model with those feet (`make_feet`, saved as `_clown_tmp.xml`), leaving `my_robot.xml` untouched, and
runs it with `shove=5.0` (the shove that floored him in Lab 2c). Older students can open `labs/my_robot.xml`
and find `L_sole` / `R_sole` (`size=".027 .0205 .002"`, half-sizes in metres) to see where the numbers live:

Balance gets dramatically easier — he survives shoves that floored him in Lab 2c. But watch *how* he
moves: with platforms that big he's shuffling on skis, not walking (0.30 m in 12 s instead of 0.95 m, about −68%). The gait's stepping rule
assumes small feet. Lesson: **you can cheat balance with geometry, but then it isn't really
walking** — this is exactly why Duckbert's builder keeps the feet small and fights for every
millimetre ([`walking-limits.md`](../duckbert/docs/walking-limits.md) even lists bigger ideas:
curved "cradle" soles, ankle servos).

> Honest footnote for the class: the orange plates in the replay are the invisible physics boxes,
> drawn so you can see them. In simulation you can cheat like this; on hardware the feet are the feet.

**Lab 2e · Model vs reality — the builder's own troubleshooting chart (9m).** In Lab 1 every group
recorded a real walk to `control/logs/` (joints + gyro at 50 Hz). Notebook `lab2e_model_vs_reality.ipynb`
lists the recordings, charts the newest one (or the bundled `demo_walk.csv` if a group has none
yet), and saves the figure to `output/`. Above the chart, two puppets held in the air replay two
seconds of it in slow motion: **ASKED** beside **DID**. The bundled demo is a *clean* recording, so there is a **servo-lag dial**
(`SERVO_LAG_MS`, try 40–120): at 80 ms the knees lag most and the error table goes from "tight" to
"the servo is losing the plot". Duckbert's builder used the same trick in his build-log
videos while debugging why the physical robot didn't match the sim:

1. **Joint angles, expected vs actual** — the smooth sine-ish trajectory the model commands
   overlaid with the jagged path the real servos actually traced (backlash, half-tooth horns, load).
2. **Gyro trace, sim vs real** — the same rock, noisier and smaller in reality.

Closing question, answered in Topic 6: *"the model says one thing, the robot does slightly
another — so what does the robot actually compute 50 times a second to stay up?"*

> Optional 5-min break here if needed.

---

### Topic 6 — How he actually walks: `step_control()` (20 min)

**Goal:** open the black box. Walking = one simple rule + a sensor, repeated 50×/second.

- 0–5m · The sensor→decision→actuator loop on the whiteboard: gyro says *which way am I falling* →
  firmware decides *which foot is free* → hips push the rock along like someone pumping a swing.
- 5–15m · Read the rule together (project
  [`step_control()`](../duckbert/firmware/duckbert_walk/duckbert_walk.ino#L2300), simplified on the
  slide): when he's leaning onto his front foot, still moving that way, and will still be there in
  a tenth of a second — the back foot is free, so it steps. Then the rule fires on the other side.
  Emphasize: this is a hand-written rule a human designed — remember that, it matters in Topic 8.
- 15–20m · Closed vs open loop in plain words: open loop = a wind-up toy (blind); closed loop =
  feeling and reacting. Duckbert is closed-loop *side-to-side* (gyro) and open-loop *front-to-back*
  (the swing is a timed trajectory). And one level down, inside every SG90 servo, a little PD
  controller is already doing the "push until error is zero" job on each joint — Duckbert's
  firmware commands target angles, and each SG90 runs its own internal proportional/PD position
  loop on its control chip to chase them.
  Quick audience check: which parts of *you* are closed loop? (Everything. That's the point.)

---

### Topic 7 — Lab 3: be the controller — gait race (30 min, per group)

**Goal:** run his *actual* fitted rule blind, feel why walking is hard — then close the
loop with one line of feedback and feel the difference.

Each group opens `labs/lab3_race.ipynb`. It loads the **14 wave numbers** (the five dials' seven plus the seven shape numbers) from
`my_gait.json` (everything except the reflex gains) and **strips the four fitted IMU reflex
gains** — `params[14..17]`, the terms that normally catch him when he tips. In their place the
notebook exposes one student dial: `ROLL_GAIN`, a proportional gain on the body's **roll
angle**. The run loop passes each controller its sensors: `phase`, `gyro_roll` (falling rate),
`roll` (tipped angle) — as many as its signature accepts.

**Hard Mode (15–17):** the same rule plus a `ROLL_RATE_GAIN` **D-term** on `gyro_roll` and a
`PITCH_GAIN` front-to-back term. Ask students to explain why adding damping can rescue a gain
that otherwise oscillates.

**Phase 1 · blind (one attempt).** `ROLL_GAIN = 0` → **FELL after ~5.5 s.** A wind-up toy:
the wave plays, nothing catches him. One attempt is enough — the point lands.

**Phase 2 · hunt the gain (3–4 attempts, leaderboard).** Set `ROLL_GAIN`, re-run:

```python
ROLL_GAIN = 0.4    # hunt: 0.1, 0.2, 0.3 ... 0.7. Exactly one band walks well!

race(my_gait)
```

The sweet spot is **narrow** — on mujoco 3.17: 0.1 and 0.2 barely help (0.16–0.31 m),
0.3–0.35 fall, **0.4 survives ≈ 0.89 m**, 0.45–0.7 fall (the feedback fights the gait).
Teaching gold: *too little is half-blind, too much is worse than none* — the P gain is a
real engineering trade-off, not a straight line. (Exact numbers vary slightly between
MuJoCo versions — pin the fleet, see the internal labs roadmap (`docs/labs-roadmap.md` in the source repo).

Frame it: *"falling right? lean left, in proportion to the tip. That's the **P in PID** —
inside ~95% of industrial control loops, and inside every servo on the real robot."*
The narrowness is the second lesson: one line of feedback changed everything, but tuning
it took the whole class working together.

**Bonus for fast groups — level 4 stacked on level 2.** `P_FACTOR = 0.85` re-times the
wave on top of the feedback (validated: 0.4 + ×0.85 ≈ **0.98 m**, vs 0.89 plain; ×0.7
falls). Optimization and feedback aren't rivals — industry stacks them.

**Winner runs for real (last 10m):** the winning setting gets dialled into the real robot
(instructor, serial console) and it attempts the same 12 s walk on the mat. The firmware's
`ROLL_GAIN` equivalent is not one C++ variable — it scales its own fitted IMU feedback — so
transfer is **relative** (off → nominal → stronger), not a 1:1 number. Whether it walks or
falls, the lesson lands either way: *"hand-tuning barely worked in a perfect simulator — and
reality is messier than the simulator. So researchers made robots teach themselves…"*
Full 3-step procedure, command card and mapping table:
[`handouts/instructor-reference-and-serial-card.md`](handouts/instructor-reference-and-serial-card.md)
(replaces item 4 of the internal labs roadmap, `docs/labs-roadmap.md` in the source repo — rehearse once before class).

> `race()` internals (for the instructor, not on screen — it lives in `duckbert_common.py`):
> loads `robot.xml`, settles the body 150 steps like the browser sim, steps physics at
> 500 Hz with 50 Hz slew-limited commands (gait slew 3 rad/s), passes each controller its
> sensors (phase, gyro_roll, roll, pitch, gyro_pitch — as many as its signature accepts),
> reports `qpos[0]` (distance) and falls (`qpos[2] < 0.06`). Note the model's actuators are
> MuJoCo *position* servos with `kp="1.2" kv=".025"` — i.e. the simulation already runs a
> PD loop per joint, mirroring the real SG90 electronics. Students command targets;
> PD does the chasing.

---

### Topic 8 — RL demo + wrap-up (15 min)

**Goal:** connect the struggle they just felt to how frontier labs solve it — then close the loop.

- 0–4m · Reinforcement learning in 90 seconds: instead of a human writing the step rule, give the
  robot a *score* ("distance walked, minus falling") and let it try millions of times in
  simulation — thousands of parallel copies in Isaac Lab — until a strategy emerges. Show a
  pre-trained policy walking (curated clip, or a local MuJoCo rollout if one is prepared).
  No training in class: we *watch* learned behavior, we don't wait for it.
- 4–7m · The punchline tie-back: "The rule you tuned in Lab 3 was *your* brain, by hand, in 20
  minutes. RL does that job with math, at scale — and the result gets compressed (INT8
  quantization) until it's small enough to run on Duckbert's ESP32 itself."
- 7–12m · Wrap-up quiz (shout-out, 5 questions): name the muscles/brain/inner-ear of a robot ·
  why simulate first? · what does the gyro tell the firmware? · closed vs open loop · what does
  RL replace?
- 12–15m · Where to go next: the Duckbert repo is open-source — build one (~€40 of parts); MuJoCo
  and Isaac Lab are free downloads; robotics clubs/competitions. Q&A with a robot doing push-ups
  in the background.

---

## 6 · Instructor notes — known failure points

| Symptom | Cause | Fix |
| ------- | ----- | --- |
| Drive page can't find robot over Wi-Fi | `wifi_join.py` not run, or robot not on venue network | set up Wi-Fi before class (password goes over USB); robot looks for `duckbert.local` |
| Rock gets visibly weaker while driving | Wi-Fi TX current spikes share the 5 V rail with servos (per [`control/README.md`](../duckbert/control/README.md) — *to be validated in pre-class testing*) | plug USB back in for the walking runs; fresh battery |
| Serial port busy during calibration/setup | port held by another program | close Arduino Serial Monitor / other `duckbert_web.py`; one program per port |
| Robot lists to one side, circles | servo horn half a tooth off | run the guided calibration (`/calibrate` page) — 5 min, before class |
| Browser sim stuck on loading screen | needs cross-origin isolation for threaded WASM | use the GitHub Pages URL (has a service worker adding COOP/COEP), or serve `dist/` with `npm run serve`; needs a Chromium/Firefox browser |
| MuJoCo viewer won't open | no GL/driver issue on a group laptop | test all laptops the day before; fallback: the film cell in `lab2a_first_flight.ipynb` |
| Gait edits do nothing | students edited the wrong copy | `./reset.sh` and re-open the notebook; check edits went into `labs/my_gait.json` |
| Lab 3 gain hunt dead ends | 0.2–0.35 and 0.45–0.7 all fall | expected — the sweet spot is narrow; after two failed attempts hint "near 0.4" |
| Feet look the same in Lab 2d replay | the foot dials were not changed, or the cell was not re-run | check `FOOT_LENGTH_MM` / `FOOT_WIDTH_MM`; the orange plates grow with them |
| No replay under a cell, or "(no replay: ...)" | the laptop cannot draw offscreen | run Check Environment's render test; the score still counts |
| Replays take too long | weak graphics on that laptop | `REPLAYS = False` in `labs/duckbert_common.py`, restart the kernel |
| Lab 2e chart looks jagged/weird | that's the point — real servos vs clean model | let students describe the mismatch before you explain it |
| LiPo safety | punctured/swollen pack | spare battery on hand; stop, isolate, instructor handles it. Charge only via the balance lead on a B3 charger — procedure in [`power/power.md`](power/power.md) |
| Falls during Lab 1 | normal | foam mat; pick-up-reset; falls are data, not failure |
