# Instructor tools

Scripts that regenerate course material. They are **not** installed on student
laptops: `windows/prepare-bundle.py` leaves `tools/` out of the Windows bundle.

Run them from the repo root with the labs virtualenv:

```sh
# Rebuild lesson-plan.pdf (needs weasyprint; output goes to build/)
python3 tools/build_lesson_plan_pdf.py

# Redraw labs/pictures/ from the robot model (needs offscreen GL)
labs/.venv/bin/python tools/make_pictures.py
labs/.venv/bin/python tools/make_pictures.py feet      # one picture

# Re-render slides/assets/ GIFs and the sim-vs-reality chart (needs offscreen GL)
labs/.venv/bin/python tools/make_gif_assets.py
labs/.venv/bin/python tools/make_gif_assets.py walk_baseline   # one asset

# Synthesise stand-in timer sounds (needs ffmpeg; the slides now play gameshow.mp3 and gong.mp3)
python3 tools/make_quiz_audio.py
```

| Script | What it writes |
| --- | --- |
| `build_lesson_plan_pdf.py` | `build/lesson-plan.pdf` (gitignored) |
| `make_pictures.py` | `labs/pictures/*.png` |
| `make_gif_assets.py` | `slides/assets/*.gif`, `slides/assets/model_vs_reality.png` |
| `make_quiz_audio.py` | `slides/assets/quiz_countdown.ogg`, `slides/assets/quiz_cymbal.ogg` (not used by the slides) |

After changing a student notebook, keep its `labs/pristine/` copy identical so
`reset.sh` restores the same version.
