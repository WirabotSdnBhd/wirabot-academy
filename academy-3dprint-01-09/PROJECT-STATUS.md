# Project Status & Handoff — WiraBot Academy 3D Printing Exposure Workshop

**Snapshot Date:** `2026-12-30 15:17 +08:00`  
**Project:** WiraBot Academy 3D Printing Exposure Workshop (Ages 7–12 · `09:30–12:30`, 3 hours, no lunch break)  
**Design Spec:** [docs/specs/2026-12-30-exposure-workshop-redesign.md](docs/specs/2026-12-30-exposure-workshop-redesign.md) *(Dec 26 full-day spec kept archived)*  
**Full Session Log:** [PROGRESS.md](PROGRESS.md)  
**Version Control:** Not currently a Git repository

---

## Current State (Kit Polished & Preview PDFs Ready)

The workshop kit is complete as a joyful, low-stress **7-Act Exposure Workshop** built around a **two-part snap-together Hero Bag Tag**:
- **Day-Before (T-1) Batch:** Colourful pre-printed **oblong baseplates** (Blue/Red/Green/Orange) with recessed snap-in pocket + `4.5 mm` keyring bore.
- **Live In-Class Print (~18–26 min):** Every student follows one unified **"Decorate & Remix"** workflow to build a **custom Name + Icon insert tile** inside the matching fixed tile border, then **snaps it in (*CLICK!*)** at assembly.

### Deliverables Ready Now
- **Branding (`assets/branding/`):** Transparent circular **WiraBot Academy** emblem (`wirabot-academy-logo.png`, `768×768`) rolled out across 100% of slides, printables, and docs.
- **Slide Deck (`slides/`):**
  - [workshop-deck.html](slides/workshop-deck.html) — **17 slides**, clean editorial design, offline-ready (`N` notes, `G` grid, `F` fullscreen):
    - Real studio photography (`hero-bagtag.jpg`, `icon-pack.jpg`, `snap-assembly.jpg`)
    - **What, Why & How** 3D printing narrative (Slides 03–04)
    - **3-Move TinkerCAD looping screencast** (`assets/videos/move1-spin.mp4`, `move2-resize.mp4`, `move3-stack-undo.mp4`, `tinkercad-all.mp4`) on Slide 07
    - **Interactive Three.js 3D scenes** (bundled offline at `slides/vendor/three.min.js`): Live Animated 3D Printhead (Slide 04), Interactive Bambu Lab H2S + AMS 2 Pro with Open Door & camera presets (Slide 05), Live 3D Funny Fails + Interactive "How It's Done" Fix Demos (Slides 13–14), and Unloaded-Start Flat vs. Upright Snap Battle (Slide 15)
    - **Playful A / B / C Lightning Recap Quiz** with live score (Slide 17)
  - [workshop-deck.pdf](slides/workshop-deck.pdf) — **17 pages** (16:9), ready to share with colleagues.
- **A4 Printables & PDF Previews (`printables/`):** *(Take-Home Cards intentionally removed)*
  - [student-workbook.html](printables/student-workbook.html) · [student-workbook.pdf](printables/student-workbook.pdf) — 2-page **Maker Passport** (A4)
  - [table-reference-cards.html](printables/table-reference-cards.html) · [table-reference-cards.pdf](printables/table-reference-cards.pdf) — **3 Tile Rules**, **6 Chunky Icons**, and **4-Step Decorate & Remix Checklist** (A4)
  - [course-flyer.html](printables/course-flyer.html) · [course-flyer.pdf](printables/course-flyer.pdf) — A4 marketing flyer (editable `[EDIT: ...]` placeholders preserved)
- **Core Docs & Modules (`README.md`, `docs/00–03`, `modules/`):** Fully synced to the 17-slide deck, **3 Tile Rules** (*Touch the Tile · Keep It Thick · Stay Inside the Edge*), single Decorate & Remix flow, and no Bonus Round 2 / no Take-Home Cards.
- **3D STLs (`assets/tools/generate_stls.py`, `assets/stl/`):** **17/17 watertight binary STLs** (including all 6 chunky Icons Library STLs).

---

## Remaining Items Before Running the Workshop

### 1. Design & Test-Fit the Oblong Baseplate + Insert Tile *(Deferred by User)*
- Design the final **oblong snap-in baseplate** (`~60–70 × 26–30 × 4.5–5.5 mm`, `4.5 mm` keyring bore, recessed pocket) and matching **insert tile** STL (`[POCKET_W] × [POCKET_H] × 1.8–2.0 mm`).
- Print 1 fit coupon on the Bambu Lab H2S to verify crisp thumb-snap clearance (`~0.20–0.30 mm` per side).
- Plug final dimensions & exact colour-swap layer into `docs/03-h2s-printing-playbook.md`, upload `Insert Tile — TEMPLATE` to TinkerCAD Classroom, and batch-print **14–16 baseplates** across Blue/Red/Green/Orange a day before class.

### 2. Pre-Class Logistics
- Fill `[EDIT: ...]` placeholders (date, RM fee, venue, phone/email, QR code/URL) in `printables/course-flyer.html` and re-export `course-flyer.pdf`.
- Create the private **TinkerCAD Classroom** (nicknames only), write the 9-digit Class Code on the whiteboard, pre-slice the Demo Print, and print A4 handouts at **100% scale ("Actual Size")**.
- Pre-print reusable **Core 4 Funny Fail props (`A, E, C, D`)** and **Snap Battle tabs (`B1/B2`)**.

---

## Quick Verification
```bash
python3 assets/tools/generate_stls.py
```
Open `slides/workshop-deck.html` directly in any modern browser (offline-ready, zero server required).
