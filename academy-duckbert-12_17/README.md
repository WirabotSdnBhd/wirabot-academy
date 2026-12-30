# Duckbert robotics course

A 4-hour, beginner-friendly robotics module for 12–17 year olds, built around
[Duckbert](https://github.com/thinking0things/duckbert) — a tiny open-source 3D-printed
biped. Students drive the real robot, then break it, chart it and re-program it inside
the MuJoCo physics engine.

| What | Where |
| ---- | ----- |
| Full lesson plan (timings, talking points, instructor notes) | [`lesson-plan.md`](lesson-plan.md) |
| One-page course outline (audience, outcomes, timetable, prep) | [`course-outline.md`](course-outline.md) |
| Six hands-on Jupyter labs + sandbox scripts | [`labs/`](labs/README.md) |
| Three HTML slide decks (open in a browser; F fullscreen, → builds, T timer) | [`slides/`](slides/) |
| Printable handouts (student log, instructor/serial card, safety kit) | [`handouts/`](handouts/) |
| Power architecture and wiring diagram | [`power/power.md`](power/power.md) |
| Instructor tools (rebuild PDFs, pictures, GIFs) | `tools/` — source repo only |

`docs/` holds internal design notes and the lab roadmap; it is not installed on
student laptops. `tools/` is instructor-only for the same reason. Both are
described in their own README when working from a clone.

## Laptop layout — read this first

The labs load the robot model from the Duckbert repo, which must sit **next to this
folder, named exactly `duckbert`**:

```
parent/
├── duckbert/    ← the robot repo (model, meshes, control pages)
└── course/      ← this repo  (folder name doesn't matter)
```

This repo was built against duckbert commit `4d0f5d3` — use the same checkout on all
laptops so every machine simulates the same robot.

## Windows 11 — offline USB kit

For Windows 11 x64 laptops there is a self-contained, no-admin, offline
installer. It needs no system Python, no Git and no network on the target
laptop; everything lives under `C:\DuckbertCourse`, and the **Remove / PANIC**
button deletes that folder and its shortcut.

```sh
# once, on a machine with internet (python3 on Linux/macOS, python on Windows):
python3 windows/prepare-bundle.py

# copy windows/dist/DuckbertCourse-USB.zip to the USB, extract it, then:
#   DuckbertCourse-USB\1 - Start-Here.cmd     (choose 1 to install)
```

The installer creates JupyterLab, Lab 1 USB/Wi-Fi launchers, an offline copy of
the browser simulator and a **PANIC - Remove Duckbert Course** button. Full
details: [`windows/README.md`](windows/README.md); pilot test protocol:
[`windows/TESTING.md`](windows/TESTING.md).

The bash instructions below are for Linux/macOS/WSL2; on Windows use the USB
kit instead of `setup.sh` and `reset.sh`.

## One-time setup per laptop

Needs: Linux/macOS (or WSL2), git, Python 3.10+ with `venv`.

```sh
cd parent                                  # wherever you keep the pair
git -C duckbert pull                       # or: git clone git@github.com:thinking0things/duckbert.git duckbert
cd course                                  # this repo; folder name doesn't matter
git pull

# sanity check: the labs need the simulation assets
ls ../duckbert/dist/assets/robot.xml       # must exist; if not, sync dist/assets from the master laptop

cd labs
./setup.sh                                 # venv + jupyterlab + mujoco + matplotlib
./reset.sh                                 # make sure the sandbox starts pristine
```

## Run a class

From the repo root:

```sh
cd labs
./.venv/bin/jupyter lab
```

Open a notebook (`lab2a` … `lab2e`, `lab3`), pick the plain **Python 3** kernel, run cells top
to bottom. **EDIT ME** cells are the student-facing dials. Every chart lands in
`labs/output/`.

**Between groups / between attempts:** `./reset.sh` — restores pristine notebooks and
data, empties `output/`, takes seconds. If a laptop gets properly mangled: delete
`.venv`, re-run `./setup.sh`, and `git -C ../../duckbert checkout .`.

## Presenting the slides

Open `slides/1_meet_the_machines.html` (then `2_…`, `3_…`) in Chrome, Edge or Firefox and press **F**. The slide scales
to any projector. **Space or →** builds the next step and then moves on, **←** goes back, **R** reveals everything,
**N** shows the speaker notes. **T** starts a 30-second countdown with music (45 s on quiz question 4); it ends on a
gong, **T** again ends it early the same way, and a third press hides it. Turn the laptop's sound on. Dark slides
mean eyes up; light slides with an orange edge mean laptops open. Print to PDF from the browser for a handout copy.
Full run-of-show: [`lesson-plan.md`](lesson-plan.md).

## Updating the fleet

From the repo root:

```sh
git -C ../duckbert pull
git pull
./labs/reset.sh
```

Then run the Lab 2b baseline cell once per laptop — it should print a SURVIVED line with
**≈ 0.95 m walked** (MuJoCo is pinned in `labs/requirements.txt`; 0.9–1.0 m is healthy,
a fall means the pin or the `duckbert` checkout doesn't match).

## Troubleshooting

- Labs usage & file map: [`labs/README.md`](labs/README.md)
- Known failure points (Wi-Fi/USB, serial port conflicts, viewer issues, LiPo safety):
  [`lesson-plan.md`](lesson-plan.md) §6 instructor notes
