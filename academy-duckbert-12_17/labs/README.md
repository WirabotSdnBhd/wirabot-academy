# Duckbert labs

Six Jupyter notebooks that run the real Duckbert in the real MuJoCo physics engine,
on this laptop, CPU only. **Lab 2** is the five notebooks `lab2a`–`lab2e`; **Lab 3** is
`lab3_race.ipynb`.

## Setup (once per laptop)

Windows 11 x64: use the offline USB kit in
[`../windows/README.md`](../windows/README.md) instead of `setup.sh`/`reset.sh`.

Linux/macOS/WSL2:

```sh
./setup.sh
```

MuJoCo is pinned (`~=3.17.0`) — every lab number in the course is validated on it.
Upgrade the pin only together with a full notebook dry run.

## Run a lab

```sh
./.venv/bin/jupyter lab
```

Open a notebook (`lab2a` … `lab2e`, `lab3`), pick the plain **Python 3** kernel if asked,
run the cells top to bottom. Cells marked **EDIT ME** are the ones you change.

## After each group

```sh
./reset.sh
```

This copies the pristine notebooks and data back and empties `output/`. Ten seconds,
no questions. (If a laptop gets properly mangled: delete `.venv` and run `./setup.sh`
again, then `git -C ../../duckbert checkout .` from inside `course/labs`.)

## Files

| File | What it is |
| ---- | ---------- |
| `lab2a_first_flight.ipynb` | Lab 2a: walk him in the interactive MuJoCo viewer |
| `lab2b_five_dials.ipynb` | Lab 2b: tune the fitted gait's five dials, chase the speed record |
| `lab2c_make_him_fall.ipynb` | Lab 2c: shove him over, read what the gyroscope felt |
| `lab2d_bigger_feet.ipynb` | Lab 2d: turn two foot-size dials — do bigger feet make walking easy? |
| `lab2e_model_vs_reality.ipynb` | Lab 2e: chart model commands and gyro against a real recording |
| `lab3_race.ipynb` | Lab 3: run blind, rebuild the sideways balance reflex (P controller), then re-time the wave |
| `my_gait.json` | **Student-edited** copy of the fitted gait parameters |
| `my_robot.xml` | Copy of the MuJoCo model. The Lab 2d feet lab builds a temporary `_clown_tmp.xml` from it; open it to see where the foot sizes live |
| `demo_walk.csv` | A synthetic recording, so Lab 2e works before Lab 1 produces a real one |
| `duckbert_common.py` | Shared plumbing — students can ignore it. `REPLAYS = False` near the top turns replays off |
| `duckbert_replay.py` | Draws the replays under the cells; never changes a score |
| `pictures/` | Still pictures the notebooks show |
| `pristine/` | The untouched originals `reset.sh` restores from |
| `output/` | Every chart lands here |

Instructor tooling that redraws `pictures/`, rebuilds the slide GIFs and makes the
lesson-plan PDF lives in the source repo's `../tools/` folder. It is not installed
on student laptops.
