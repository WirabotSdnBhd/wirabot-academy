# Build a Walking Robot: 4-Hour Robotics Module

**A beginner-friendly, hands-on robotics session** for 12–17 year olds, built
around [Duckbert](../duckbert/README.md) — a tiny open-source 3D-printed biped that walks on six
of the cheapest servos you can buy. Students drive the real robot, break it in simulation, then
close the control loop themselves.

- **Audience:** 12–17 yr olds, no robotics or programming assumed
- **Length:** 4 hours (240 min), including 3 × 10 min breaks
- **Groups:** 3–4 students — one robot + one laptop per group
- **Software:** MuJoCo + JupyterLab on the group laptops; CPU only, no GPU needed

## What students leave able to do

1. Name a robot's main parts — actuators, controller, sensors, structure, power — and point at
   each one on Duckbert.
2. Explain closed-loop control in plain words, using Duckbert's "rock, then step" rule.
3. Change a gait's parameters, predict what will happen, and check it in MuJoCo.
4. Say what reinforcement learning is and where ROS 2 would sit in a real robot.

## The four hours

| Clock | Block | Time |
| ---------- | ------------------------------------------- | ---- |
| 0:00–0:10 | History of robotics | 10m |
| 0:10–0:30 | Meet Duckbert: anatomy + live walk | 20m |
| 0:30–1:00 | **Lab 1** — drive him (sim → real) | 30m |
| 1:00–1:10 | *Break* | 10m |
| 1:10–1:35 | Simulation in industry + ROS 2 in 5 minutes | 25m |
| 1:35–2:25 | **Lab 2** — MuJoCo sandbox: break the gait | 50m |
| 2:25–2:35 | *Break* | 10m |
| 2:35–2:55 | How he actually walks: `step_control()` | 20m |
| 2:55–3:25 | **Lab 3** — be the controller (gait race) | 30m |
| 3:25–3:35 | *Break* | 10m |
| 3:35–3:50 | RL demo + wrap-up quiz | 15m |
| 3:50–4:00 | Slack / overrun | 10m |

## The three labs

**Lab 1 · Drive him (30 min, per group).** Browser sim first, all groups at once; then real robots
on the mat, one group at a time, spotted by the others. Each group records one run — joint angles
and gyro at 50 Hz — and keeps it for Lab 2.

**Lab 2 · Break the gait (50 min, instructor-led).** Five dials stand in for the gait's 18 numbers:
double the stride, crouch him, chase a speed record, shove him over, give him clown-shoe feet.
Gaits are parameters, not magic.

**Lab 3 · Be the controller (30 min, per group).** His real rule with the reflex gains stripped out
and one dial in student hands: `ROLL_GAIN`. At 0 he falls in ~5.5 s; one narrow band (≈0.4) walks.
Too little is half-blind, too much is worse than none.

## Before class

- Test every laptop: MuJoCo viewer, notebook imports, baseline gait (≈0.95 m walked).
- Assemble and calibrate one Duckbert per group; charge batteries; pack spares (SG90, ESP32-C3,
  Mini560, 2S LiPo).
- Print the student handout, instructor card and safety briefing; verify venue Wi-Fi with a phone
  hotspot as backup.
- Rehearse the Lab 3 winner-on-hardware step once.

## Safety

> Power off while passing · fingers clear of the hip and knee linkages · a buzzing or jammed servo
> means **stop now** · LiPo packs charge in a bag, never unattended.

Duckbert is open source — build one for about €40; full plan, labs and handouts in the course
repository.
