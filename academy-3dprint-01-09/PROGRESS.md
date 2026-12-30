# Session Progress Log — WiraBot Academy 3D Printing Exposure Workshop

**Last Saved:** `2026-12-30 15:17 +08:00`  
**Project Folder:** `academy-3dprint-01-09/`  
**Status Snapshot:** [PROJECT-STATUS.md](PROJECT-STATUS.md)  
**Approved Redesign Spec:** [docs/specs/2026-12-30-exposure-workshop-redesign.md](docs/specs/2026-12-30-exposure-workshop-redesign.md)  
**Historical Spec (kept untouched):** [docs/specs/2026-12-26-full-day-3d-printing-workshop-design.md](docs/specs/2026-12-26-full-day-3d-printing-workshop-design.md)

---

## Session 2 — Visual Overhaul, Interactive 3D, Video, Content Simplification & Branding (`12:39–15:17 +08:00`)

### 1. Anti-Slop Editorial Slide Redesign (`slides/workshop-deck.html` → 17 Slides)
- Stripped all templated "AI slop" chrome: removed repeated `ACT X · HH:MM` pills, ALL-CAPS eyebrows, top-right repeated logos, slide footers, pastel rounded emoji cards, and repetitive layouts.
- Replaced with clean editorial typography (`Plus Jakarta Sans` / `Inter`), generous negative space, hairline structural dividers, full-bleed studio photography splits, and varied per-slide compositions.
- Wired in user-generated studio photos:
  - Slide 01 (Cover): `assets/images/hero-bagtag.jpg` (full-bleed)
  - Slide 09 (Icons Library): `assets/images/icon-pack.jpg`
  - Slide 16 (Snap Assembly): `assets/images/snap-assembly.jpg` (full-bleed)

### 2. Narrative & Pedagogical Refinements (Synced Across Entire Kit)
- **Added "What, Why & How" of 3D Printing:** Inserted **Slide 03** (*What is 3D printing? / Three superpowers over factories*) bridging directly into **Slide 04** (*How it works: like a robotic hot-glue gun*).
- **Removed `Y vs T` completely** (was confusingly conflated with text thickness on flat tiles):
  - **3 Tile Design Rules** (Slide 06 & all handouts/docs):
    1. **Touch the Tile** (spin sideways — zero air gaps underneath)
    2. **Keep It Thick** (bold `Sans` font & chunky icons — visual: thin serif `A` ❌ vs bold chunky `A` ✅)
    3. **Stay Inside the Edge** (never resize the outer tile border so it clicks into the baseplate)
- **Single Unified Activity ("Decorate & Remix"):** Removed the Ages 7–9 vs. 10–12 track split (no `Hole` / 3rd-colour track) on Slide 10 and across `LM2`, `table-reference-cards.html`, `course-flyer.html`, `00-course-overview.md`, `01-master-run-sheet.md`, and `README.md`.
- **Removed Bonus Round 2 (Hollow vs. Grid):** Deleted old Slide 16 and cleaned references from `student-workbook.html`, `LM3`, `01-master-run-sheet.md`, `02-prep-and-safety.md`, and `03-h2s-printing-playbook.md`.
- **Removed Take-Home Cards & Final Slide 18:** Deleted `printables/takehome-cards.html` and removed the hot-car PLA warning and closing Class Code slide — deck now ends cleanly on **Slide 17 (Playful A / B / C Lightning Recap Quiz)** with silly distractors, instant feedback, live score (`0 / 3` → `3 / 3 — Certified Makers!`), and `Reset`.

### 3. Interactive Three.js 3D Scenes (100% Offline via `slides/vendor/three.min.js`)
- Bundled `three@0.147.0` locally (`slides/vendor/three.min.js`, 594 KB) — works directly from `file://` with zero internet or CORS issues; active-slide-only render loop; static image fallbacks in `@media print`.
  - **Slide 04 (Animated 3D Printhead):** Refined X-gantry, finned red heatsink, heater block, dual ducts, glowing brass nozzle actively extruding a 6-layer 3D star onto a textured PEI bed (`Pause/Play`, `1×/2×`, `Restart`, 360° orbit).
  - **Slide 05 (Interactive 3D Bambu Lab H2S + AMS 2 Pro):** Proportional H2S chassis (`492 × 514 × 626 mm`), smoked hinged glass door, 5-inch front touchscreen, interior chamber lights, moving CoreXY toolhead, and top-mounted AMS 2 Pro with all 4 coloured filament spools (Blue/Red/Green/Orange) + rear PTFE tube (`Overview`, `AMS Spools`, `Inside`, `Open/Close Door`, orbit & zoom).
  - **Slide 13 (Funny Fails A & E + Interactive Fixes):**
    - *Case A (Spaghetti Cliff):* **`Fail: Cliff`** (nozzle extrudes past edge and molten strands droop under gravity) · **`Fix: Angle Up`** (45° ramp printing cleanly) · **`Fix: Supports`** (vertical support pillars build underneath first, then crisp flat roof).
    - *Case E (Floating Ghost):* Real oblong insert tile + star/blocks starting in locked **Top-Down view** · **`Peek Side`** (swings to eye level exposing air gap) · **`Fix: Drop Flat`** (fuses cleanly onto tile).
  - **Slide 14 (Funny Fails C & D + Interactive Fixes):**
    - *Case C (Leaning Tower):* **`Fail: Tall & Skinny`** (nozzle physically nudges top and tips tall part off bed) · **`Fix: Lay It Flat`** (exact part printed horizontally, rock-solid).
    - *Bonus D (Muddy Colour Bleed):* Red base + green hex charm + **translucent cutaway nozzle melt chamber** · **`Fail: Short Purge`** (leftover red mixes muddy brown on first layers) · **`Fix: Flush First`** (flushes into side purge chute until chamber turns pure green, then prints cleanly from Layer 1).
  - **Slide 15 (Snap Battle — Flat vs. Upright):** Opens **unloaded** (`Unloaded — Click Test Load!`) and resets cleanly on slide entry; clicking **`Test Load`** stacks steel washers onto both tabs until the **Upright** tab snaps cleanly along its vertical pancake seam while **Flat** holds.

### 4. TinkerCAD 3-Move Looping Screencast (`assets/videos/` — Slide 07)
- Split user's 49s screencast via `ffmpeg` into 3 tight looping H.264 clips + full demo + PDF poster frame:
  - `assets/videos/move1-spin.mp4` (`00:00–00:17.2`) — *1. Spin the camera*
  - `assets/videos/move2-resize.mp4` (`00:17.2–00:30.2`) — *2. Stretch & squish*
  - `assets/videos/move3-stack-undo.mp4` (`00:30.2–00:44.5`) — *3. Stack & undo (Ctrl + Z)*
  - `assets/videos/tinkercad-all.mp4` (*Play All 3*) + `assets/videos/tinkercad-poster.jpg`

### 5. WiraBot Academy Logo Rollout & Shareable PDF Previews
- Converted user's **WiraBot Academy** circular emblem into an anti-aliased transparent-background PNG: `assets/branding/wirabot-academy-logo.png` (`768 × 768`).
- Replaced **100%** of old `wirabot-logo.svg` / `wirabot-shield.png` references across the slides, all 3 printables, `README.md`, and `docs/00–03` (**0** old logo references remaining).
- Exported & visually verified shareable PDF previews via WeasyPrint:
  - `slides/workshop-deck.pdf` (**17 pages**, `960 × 540 pts` 16:9)
  - `printables/student-workbook.pdf` (**2 pages**, A4)
  - `printables/table-reference-cards.pdf` (**1 page**, A4)
  - `printables/course-flyer.pdf` (**1 page**, A4 — tightened layout + dark-on-yellow readable `[EDIT: ...]` tags so entire flyer including bottom CTA/QR fits on 1 page)

---

## Session 1 — Exposure Pedagogy Redesign & Icon STLs (`09:30–12:30 +08:00`)
- Researched ages 7–12 maker pedagogy (Constructionism *low floor / wide walls*, cognitive load limits, 15–20 min rhythm cycles, physical-first learning).
- Locked in **two-part snap-together Hero Bag Tag**: T-1 day pre-printed oblong baseplates (14–16 pcs across Blue/Red/Green/Orange) + single fast live-printed Name + Icon insert tile plate (`~18–26 min`).
- Extended `assets/tools/generate_stls.py` with 6 chunky watertight Icon Library STLs (`icon_star`, `icon_heart`, `icon_bolt`, `icon_rocket`, `icon_paw`, `icon_smile`) — verified **17/17 STLs PASS**.
- Created `docs/specs/2026-12-30-exposure-workshop-redesign.md` and rewrote all 6 modules (`TM1–3`, `LM1–3`), core docs (`docs/00–03`), printables, and slide deck.

---

## Verification Summary (Current State)
- **STLs:** `17/17 PASS` (watertight 2-manifold, outward normals, exact bbox).
- **Deck JS & Links:** Inline JS syntax `OK` (`node --check`), **0 broken relative links** across active kit, **0** stale `wirabot-logo.svg` / `wirabot-shield.png` / `Y vs T` / `takehome-cards` references.
- **PDF Previews:** All 4 PDFs exported & visually inspected (`workshop-deck.pdf` 17p, `student-workbook.pdf` 2p, `table-reference-cards.pdf` 1p, `course-flyer.pdf` 1p).

---

## Remaining Next Steps
1. **Design & test-fit the oblong snap-in baseplate + matched insert tile STL** *(deferred until ready)*:
   - Target `~60–70 × 26–30 × 4.5–5.5 mm`, `4.5 mm` keyring bore, recessed pocket (`~1.8–2.2 mm` deep, `~0.20–0.30 mm` clearance/side).
   - Print 1 fit coupon on H2S to verify crisp thumb *CLICK!*, then batch 14–16 pcs across Blue/Red/Green/Orange a day before class.
   - Plug final dimensions & exact AMS colour-swap layer into `docs/03-h2s-printing-playbook.md` and upload `Insert Tile — TEMPLATE` + `Icons Library` to TinkerCAD Classroom.
2. **Pre-class logistics:**
   - Fill `[EDIT: ...]` placeholders (date, RM fee, venue, contact, QR/URL) in `printables/course-flyer.html` and re-export `course-flyer.pdf`.
   - Create private TinkerCAD Classroom (nicknames only), write 9-digit Class Code on whiteboard.
   - Pre-print Demo Print, Core 4 Funny Fails (`A, E, C, D`), Snap Battle tabs (`B1/B2`), 1–2 sample snapped tags, and A4 handouts at **100% scale ("Actual Size")**.
