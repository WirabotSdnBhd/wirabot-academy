# Lab visuals: design

26 November 2026 · **Status: approved 26 November 2026, built (not yet tried on a classroom laptop)**

## Why

The labs are heavily text based, and you think most of your students take things in better by
seeing them. You suggested a visual helper inside the labs, for example every experiment launching
a simulation, and asked for a design covering all labs.

## What a student gets

The score line appears at once, as today. A moving replay then appears under the same cell.

```
 SHOVE = 5.0                          <- the student's dial
 FELL after _._ s - walked _._ m      <- score, instant
 +----------------------------------+
 | 0.19 m                   SHOVE!  |
 |              [robot]             |
 |  |    |    |    |    |    ‖ 0.95 |  <- floor lines, normal-walk line
 +----------------------------------+
 [ gyro chart, as today ]
```

| Lab | Moving | New still picture |
| --- | ------ | ----------------- |
| 2a first flight | live window stays; the no-window fallback plays in the notebook | the six joints, labelled |
| 2b five dials | replay after every run | what each of the five dials changes |
| 2c make him fall | replay after every run, shove marked | the shove and the fall line |
| 2d bigger feet | replay after every run, foot boxes drawn | 54 × 41 vs 110 × 70 mm feet, to scale |
| 2e model vs reality | two puppets: "asked" beside "did" | how to read blue vs orange |
| 3 be the controller | replay after every run | roll vs pitch; the tip, sense, push-back loop |

## Goals

- A student can see what happened without having to read the score line.
- There is less to read: pictures replace explanations, they are not added on top.
- Everyone gets it. Pictures alongside words help most students, so there is no separate version.

## Not doing

- No change to physics, gaits or any score. Every number in the lesson plan stays valid.
- No slide changes, no new Python packages, no sliders or interactive widgets.
- No side-by-side "ghost" of the normal walk. The floor line does that job.

## What would make this a failure

- A picture or caption that gives away something students are asked to predict. The Lab 3 gain
  sweet spot is the main risk.
- Students spending more time waiting for replays than watching them.
- A lab that stops working on a laptop that cannot draw.

## Approaches considered

| Approach | Good | Bad | |
| -------- | ---- | --- | - |
| A simulation window after every experiment | camera can be dragged | holds up the notebook; today's code has no shove; speed varies by laptop | kept for 2a only |
| **Replays in the notebook, plus still pictures** | visible results and shorter reading; stays beside the code | needs drawing on each laptop; cannot drag the camera | **picked** |
| Still pictures only | cheapest, nothing can fail to draw | results stay as text | rejected |

Replay format: **animated GIF**, because it needs nothing new. It cannot be paused or scrubbed.
Video would allow that but needs an extra package; a web player needs scripts that Jupyter may
block.

## How the replay behaves

These are my proposals.

1. **It is the scored run.** `run()` keeps the poses and the model it used; the replay draws those.
   The student's controller is not run a second time.
2. **The camera follows but never turns.** Today's GIF camera turns with him, which hides a veer.
3. **The floor has a line every 10 cm and a marked line at 0.95 m,** with a live distance readout.
   Today's floor is blank, so a following camera makes walking and marching on the spot look alike.
4. **Events are labelled:** `SHOVE!` at 2 s, `FELL` at the end.
5. **Falls are readable.** Some happen in half a second, so short runs play in slow motion. Show him
   landing (extra frames after the score is fixed) and hold the last frame.
6. **He is easy to see:** brighter colour in the replay, whole body in frame.
7. **The foot boxes are drawn.** They are invisible today, so 110 × 70 mm clown feet look exactly
   like real ones.
8. **It never breaks a lab.** If drawing fails, print one line saying so and carry on.
9. **It stays out of the way:** nothing is drawn outside a notebook, and one constant at the top of
   `duckbert_common.py` turns replays off.
10. **Budget:** on a classroom laptop it appears within 5 s of the score and is at most 1.5 MB. If it
    misses, reduce size or frame rate.

## Where it goes

- **`labs/duckbert_common.py`:** `report()` prints the score, then shows the replay. Most notebook
  code cells therefore stay as they are. The drawing itself sits beside it in
  `labs/duckbert_replay.py`.
  - The 2a window cell asks for no replay, since he has just been watched.
  - Film cells (`record_gif`, and `race(..., gif=...)`) show their film in the notebook, once, with
    the same look, and still save to `output/`.
  - Automatic replays are not saved to `output/`.
  - `tools/make_gif_assets.py` keeps the old look, so slide GIFs do not change if re-rendered.
- **2e:** `plot_compare()` shows the two puppets above the chart. Both bodies are held still in the
  air, played at half speed, driven by the same numbers as the chart, so they follow
  `SERVO_LAG_MS`. **Drop the puppets** if someone who does not know the setting cannot spot 120 ms
  of lag by eye.
- **Pictures:** PNG files in `labs/pictures/`, made by a script kept in the repo, with labels (not
  colour alone) and alt text.
- **Text:** the notebooks hold about 2,900 words of explanation (Lab 3 has the most, about 880). Aim
  to cut about a third. Keep every prediction prompt, instruction, Think question, takeaway and role
  line.
- **2d footnote:** "the visuals didn't change" becomes false. Say instead that the orange plates are
  the invisible physics boxes, drawn so you can see them.

## Also has to change

- `labs/pristine/` notebooks stay identical to the working ones, saved without outputs.
- `lesson-plan.md` (2b "prints distance + fall flag", the 2d footnote), the instructor card and
  `windows/TESTING.md`.
- `windows/verify-install.ps1 -RunNotebooks`: because drawing fails quietly, it must warn when an
  executed notebook has no replay in it.
- `windows/prepare-bundle.py`: it ships every file git does not ignore. `labs/pictures/` is therefore
  included automatically, and so would `docs/` (this file). Exclude `docs/`.
- Rebuild the USB kit and test it on a laptop.
- Many of these files already have uncommitted rev 1.2 changes. Build on top of them.

## Done when

- The runs on the instructor card score the same before and after.
- Every experiment shows its replay, apart from the 2a window cell (and 2e, if the puppets are
  dropped).
- Clown feet are visibly bigger.
- All notebooks still run with drawing deliberately broken.
- Reset restores the notebooks; the bundle has the pictures and not `docs/`.
- **On a classroom Windows laptop:** replays meet the budget, including after the 2a window has been
  opened and closed in the same notebook. This one needs you.

## Left to whoever builds it

Frame size and rate, exact colours, picture layout, function and argument names.
