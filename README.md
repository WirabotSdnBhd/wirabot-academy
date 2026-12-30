<p align="left">
  <img src="academy-3dprint-01-09/assets/branding/wirabot-academy-logo.png" alt="WiraBot Academy Logo" width="96" />
</p>

# WiraBot Academy

Curriculum, slides, printables, and lab kits for WiraBot Academy hands-on workshops.

## Courses

| Folder | Workshop | Audience | Highlights |
| --- | --- | --- | --- |
| [`academy-3dprint-01-09/`](academy-3dprint-01-09/README.md) | 3D Printing Exposure Workshop | Ages 7–12 · 3 hrs (`09:30–12:30`) | 17-slide interactive deck (Three.js + videos), A4 printables, 17 watertight STLs, H2S + AMS 2 Pro playbooks |
| [`academy-duckbert-12_17/`](academy-duckbert-12_17/README.md) | Duckbert Robotics Course | Ages 12–17 · 4 hrs | Real robot + MuJoCo Jupyter labs, 3 HTML slide decks, handouts, Windows offline USB kit |

## GitHub Pages (Slides & Printables)

The **3D Printing Exposure Workshop** slide deck (`slides/workshop-deck.html`) and A4 printables (HTML + PDF) are automatically deployed to GitHub Pages via [`.github/workflows/pages.yml`](.github/workflows/pages.yml) on every push to `main` touching the slide assets, printables, or [`site/index.html`](site/index.html).

### First-time setup on GitHub

1. Create a repository on GitHub and push `main` to `origin`.
2. Open **Settings → Pages → Build and deployment**.
3. Set **Source** to **GitHub Actions**.
4. Wait for **Deploy 3D Printing Slides to GitHub Pages** to finish (or trigger it manually under **Actions → Run workflow**).

### Previewing the Pages site locally

```bash
rm -rf _site && mkdir -p _site/assets
cp site/index.html _site/index.html
cp -r academy-3dprint-01-09/slides _site/slides
cp -r academy-3dprint-01-09/printables _site/printables
cp -r academy-3dprint-01-09/assets/branding academy-3dprint-01-09/assets/images academy-3dprint-01-09/assets/videos _site/assets/
rm -f _site/assets/images/IMAGE-PROMPTS.md
python3 -m http.server --directory _site 8000
```

Then open `http://localhost:8000`. (`_site/` is gitignored.)

## Repository Notes

- `academy-duckbert-12_17/.gitignore` keeps its Duckbert-specific ignores (`*.pdf`, `build/`, `windows/dist/`, `labs/.venv/`, etc.) scoped to that folder so `academy-3dprint-01-09/` PDFs remain tracked.
- `.gitattributes` preserves CRLF line endings for Windows `.cmd` and `.bat` scripts.
