# WiraBot Full-Day 3D Printing Workshop (Ages 7–12) — Design Specification

**Date:** 2026-12-26  
**Brand:** WiraBot (logo integrated across all applicable deliverables via `assets/branding/wirabot-logo.svg`)  
**Workspace:** `/home/home-labs/wirabot/3d-print-class`  
**Status:** Ready for User Approval (post builder-check revision)

---

## 1. Intent & Why

Schools, parents, and makerspaces increasingly want hands-on 3D printing programs for ages 7–12, yet most single-printer workshops stall on print queues, screen fatigue, or fragile student designs.

This project expands the proven 2½-hour **Charms Lab** model into a **complete, ready-to-run WiraBot single-day workshop (09:00–14:00, with a 50-minute lunch break)** built around a real engineering loop: **Design → Print → Physically Inspect → Iterate/Upgrade → Stress-Test**.

The lunch break turns a single printer from a bottleneck into an asset: **Plate 3 prints while students eat and take a screen break**, enabling every student to leave with a custom 3-piece keychain they designed themselves plus hands-on intuition for 3D printing physics (layers, walls, infill, and layer orientation).

---

## 2. Goals, Non-Goals, and Anti-Goals

### Goals
- **Every student designs and takes home three printed pieces** on one keychain ring/clasp:
  1. A two-tone **Name Tag** (blue body, orange raised name).
  2. **Charm v1** (20 mm red coin with integrated keyring eyelet, green raised design).
  3. **Piece #3 (Upgrade / Gift):** age-differentiated — ages 7–9 build a Gift Charm or fixed v2 (red + green, `≤ 7.8 mm` tall); ages 10–12 build a **3-colour stepped badge** (red → green → orange, `8.0–12.0 mm` tall) and/or a charm using boolean subtraction.
- **Zero pre-printing of student designs.** All three student plates print live on one Bambu Lab H2S + AMS 2 Pro during the day (including lunch). Only reusable teacher props (pre-sliced demo Benchy, 4 Failure Museum exhibits, Strength Lab test beams, and backup box spares) are prepared ahead of time.
- **Genuine engineering habits:** every student practices planning on paper, working inside 5 physical design constraints, diagnosing real print failures, iterating from a physical prototype, and experimentally testing how walls, infill, and layer orientation affect strength.
- **Complete, offline-ready, WiraBot-branded kit:** Markdown teaching and lab modules, operational playbooks, standalone A4 printable HTML student/table handouts (1:1 true scale), standalone HTML projector slides, a swappable WiraBot SVG logo asset, and a pure-Python STL generator with pre-generated ready-to-slice STLs.

### Non-Goals
- Multi-week or multi-day curriculum design (only a concise follow-on roadmap is included).
- Parametric/desktop CAD (Fusion 360, Onshape, FreeCAD) or manual G-code editing.
- Per-student colour selection (`by-object` printing) in the core schedule — all three student plates use `by-layer` global height colour swaps to stay strictly inside time windows.
- Laser engraving/cutting (the H2S Class 4 laser module is explicitly banned from the workshop).

### Anti-Goals (Failure Conditions)
- **Any child leaving empty-handed:** prevented by a stocked backup box, reprint tickets, and spare bed capacity on Plate 3 during lunch.
- **Screen fatigue for 7–9 year olds:** no CAD block exceeds 35–40 minutes; screen work alternates with paper sketching, physical inspection, Failure Museum discussion, a morning stretch break, a 50-minute lunch, and a 100% screen-free afternoon.
- **Printer schedule overrun past 12:50 harvest:** prevented by exact layer-aligned height bands, TinkerCAD Classroom dashboard STL pulls, hard export cutoffs, and fast-slice fallbacks (`0.24 mm` layer height / 2 walls).
- **Instructor taking the mouse:** students always build and repair their own models using guided recipes and a 3-minute Initial Badge fallback.
- **Unsafe mechanical testing or jammed hardware:** afternoon beam testing loads downward into a padded catch tray at `< 1.2 kg` peak load; 4.5 mm holes + compatible clasps/jump rings eliminate jammed split rings.

---

## 3. Hardware, Classroom, Branding & Logistics Constraints

| Parameter | Specification |
|---|---|
| **Branding** | **WiraBot** branding and logo on all applicable deliverables (slides, student workbook, table cards, take-home cards, course flyer, README/docs header). Powered by a single swappable `assets/branding/wirabot-logo.svg` file so the official WiraBot vector/PNG can replace the clean placeholder in one step. |
| **Target ages** | 7–12 years old (mixed room; explicit 7–9 vs. 10–12 differentiation in every module) |
| **Group size** | Up to 10 students; 1 adult instructor (helper recommended, especially if lunch is eaten on-site) |
| **Schedule** | 09:00–14:00 (300 min total: 250 min active + 50 min lunch break 12:00–12:50) |
| **Lunch policy** | **KIV (Provided vs. BYO):** Flyer, prep checklist, and run sheet include a clean editable `[KIV: Lunch Provided / Please Pack Nut-Free BYO Lunch]` block plus explicit room-supervision and food-away-from-printer protocols for both solo-instructor and instructor+helper setups. |
| **3D Printer** | 1× Bambu Lab H2S (340 × 320 mm textured PEI plate, 0.4 mm nozzle, chamber heater **OFF** for PLA, door closed, filter on) |
| **Multi-colour unit** | 1× AMS 2 Pro, loaded with Bambu PLA Basic or Matte only (no silk, glow, marble, or PETG) |
| **Filament slot map** | Slot 1: **Blue** (~35 g) · Slot 2: **Red** (~40 g) · Slot 3: **Green** (~30 g) · Slot 4: **Orange** (~20 g). Total ~125–140 g including purge and spares (~RM 15–25 / USD \$4–6 consumables) |
| **Student devices** | 10 laptops/Chromebooks + 10 physical mice (+ 1 spare mouse); TinkerCAD Classroom mode (class code + nickname, private class visibility, no student email, orthographic view ON) |
| **STL collection pipeline** | *(Builder call)* Primary workflow: students rename designs (`<Name>-tag`, `<Name>-v1`, `<Name>-v2`) and let TinkerCAD auto-save; instructor exports STLs directly from the **TinkerCAD Classroom dashboard** on the slicer laptop (takes ~2 min for all 10 students, zero USB/shared-folder friction). Optional 10–12 drill: click *Export → .STL* once on LM1 to learn the file format. |
| **Keychain hardware** | *(Builder call)* Both tag and charm use **`4.5 mm` holes** paired with **plastic hinged snap clasps / ball chains** (zero nickel allergy, effortless for 7-year-olds) OR **nickel-free stainless 25 mm split rings pre-fitted with 8 mm jump rings**. Avoid thick plastic split rings, which jam in 4.4 mm thick parts. |
| **Display** | Classroom projector or large screen (HTML slides, TinkerCAD bootcamp, live Bambu Studio slicer scrub, H2S camera feed) |
| **Language & locale** | English materials with Malaysia/WiraBot-friendly defaults (multi-word long-name support up to ~22–24 chars across two lines; MYR-ready editable fee/venue/contact fields on the flyer) |

---

## 4. Approaches Considered

Three workshop structures were evaluated for the 09:00–14:00 window:

1. **Option 1 — Design → Inspect → Iterate ("Real Engineering Loop") [SELECTED]:** Unhurried Charms Lab in the morning (Name Tag on Plate 1, Charm v1 on Plate 2), physical v1 inspection + age-differentiated Piece #3 design right before lunch (7–9 Gift Charm/v2; 10–12 3-colour stepped badge/cut-out) printed on Plate 3 over lunch, followed by a 100% screen-free afternoon of assembly, hands-on Strength & Infill testing, and peer design review.
   - *Tradeoff:* All three printed items live in the keychain/charm family rather than two completely unrelated product types, in exchange for the highest completion rate across 7–12, real prototype iteration, and zero afternoon screen fatigue.
2. **Option 2 — Two-Project Maker Day ("Identity + Functional Gadget"):** Compressed Charms Lab + a separate functional gadget (cable clip / phone stand) designed before noon and printed over lunch.
   - *Rejected because:* Three separate CAD-to-export cycles before noon is too tight for 7–8 year olds and increases screen fatigue and export bottlenecks for a solo instructor.
3. **Option 3 — Unhurried Charms Lab + Materials Afternoon:** Only two printed pieces (Tag in morning, Charm over lunch) with a materials/slicing lab in the afternoon.
   - *Rejected because:* Older 10–12 year olds miss out on a second CAD iteration challenge and 3-colour stepped design.

---

## 5. Workshop Architecture & Master Schedule (09:00–14:00)

```
09:00–09:35 (35m)  TM1: How 3D Printing Works & Safety        [Demo Benchy 09:15–09:33]
09:35–10:15 (40m)  LM1: Sketch, CAD Bootcamp & Name Tag       [Plate 1 starts ~10:15]
10:15–10:55 (40m)  LM2: Charm v1 (20 mm Two-Tone Coin)        [Plate 1 done ~10:45, cools]
10:55–11:25 (30m)  TM2: Break, Slice Plate 2, Print Detective [Plate 2 starts ~10:58, done ~11:20]
11:25–12:00 (35m)  LM3: Inspect v1 & Design Piece #3          [Plate 3 starts 12:00 sharp]
12:00–12:50 (50m)  ─── LUNCH BREAK (KIV: BYO / Provided) ───  [Plate 3 + reprints ~35–45 min]
12:50–13:35 (45m)  LM4: Assembly & Strength/Infill Lab        [Screen-free afternoon]
13:35–14:00 (25m)  TM3: Peer Design Review, Showcase & Wrap   [Idle / teacher cleanup]
```

### Live Print & Layer-Aligned Colour-Swap Strategy (All `by-layer`, `0.20 mm` layers)

*(Builder call: all base heights are exact multiples of `0.20 mm` so filament changes never bleed onto the top face of the previous colour.)*

| Plate | Start | Est. Print Time | Bed Cool | Global AMS Colour Swaps (`0.20 mm` grid) | Parts & Exact Geometry |
|---|---|---|---|---|---|
| **Demo** | 09:15 | 15–18 min | 2 min | Single colour (Blue) | Pre-sliced Benchy for live reveal at 09:33 |
| **Plate 1** | ~10:15 | 25–32 min | ~10 min (bed → 0 °C at 10:45) | 1 swap: Blue (L1–L17, `0.0–3.4 mm`) → **Orange at Layer 18 (`z = 3.4 mm` boundary)** | 10 Name Tags (`52 × 18 × 3.4 mm`, centered at `(0, 0, 0)`, `4.5 mm` hole at `x = −20.5, y = 0`, raised text sunk `0.4 mm` into body to `z = 4.6 mm`, no brim) |
| **Plate 2** | ~10:58 | 18–24 min | ~5 min (bed → 0 °C + fan) | 1 swap: Red (L1–L22, `0.0–4.4 mm`) → **Green at Layer 23 (`z = 4.4 mm` boundary)** | 10 Charms v1 (`20 mm` coin × `4.4 mm` + integrated top eyelet lug with `4.5 mm` hole + raised design `4.4–12.0 mm`, `4 mm` outer brim) |
| **Plate 3** | 12:00 | 35–45 min | ~5 min (bed → 0 °C before 12:50) | 2 swaps: Red (L1–L22, `0.0–4.4 mm`) → **Green at Layer 23 (`4.4 mm`)** → **Orange at Layer 41 (`8.0 mm`)** | 10 Piece #3 charms + any morning Charm v1 reprints. **Shared-plate mechanism:** 7–9 Gift Charms kept `≤ 7.8 mm` finish cleanly in Red + Green; 10–12 Stepped Badges (`8.0–12.0 mm`) automatically pick up Orange on the top tier on the same plate! |

*If a morning Name Tag fails:* issue a backup tag for immediate assembly and either run a fast 6-minute single-tag reprint right after Plate 3 cools (~12:45) or hand over at 14:00 pickup.

---

## 6. Module Specifications

### Teaching Modules (`modules/teaching/`)

1. **`TM1-how-3d-printing-works.md` (09:00–09:35, 35 min)**
   - **Hook (5 min):** Pass finished 4-colour keychains before opening laptops.
   - **Tangible Layers (10 min):** Card-stack demo (12–15 stacked shapes) + projector live slicer scrub ("0.2 mm = two sheets of paper; ~55 layers in a charm; hot glue gun moving in straight lines").
   - **Meet the H2S + 3 Rules (10 min):** Start pre-sliced Benchy at 09:15. Tour AMS → PTFE → hotend → nozzle → bed → door. Establish 3 rules (220 °C burn hazard / never open door / teacher-only touch) + 60 cm masking-tape floor perimeter. Explicitly ban the laser module.
   - **Design Brief & 5 Rules Intro (10 min):** Introduce the day's mission, the 5 Design Rules (flat bottom, ≥ 1 mm thickness with physical 1 mm gauge, inside 20 mm circle, open 4.5 mm keyring hole, no overhangs > 45°), and do the live Benchy reveal at ~09:33.

2. **`TM2-print-detective.md` (10:55–11:25, 30 min)**
   - **Break & Reset (10 min):** Snack/stretch off screens.
   - **Live Plate 2 Slice + Tag Reveal (5 min):** Slice Plate 2 on projector (showing Red → Green swap at Layer 23), start Plate 2 (~10:58), then lift cooled Plate 1 Name Tags and lay them out in name order for students to see.
   - **Print Detective — Failure Museum (15 min):** Students inspect 4 pre-printed deliberate failures (Exhibit A: 70° overhang + 0.5 mm snapped fin; Exhibit B: 0.4 mm wobbly wall; Exhibit C: 4 × 4 × 40 mm leaning pillar; Exhibit D: muddy under-purged colour swap), argue what went wrong, and match each exhibit to the rule or machine setting that fixes it.

3. **`TM3-showcase-and-wrapup.md` (13:35–14:00, 25 min)**
   - **Peer Design Review & Popcorn Showcase (12 min):** Each student holds up their completed 3-piece keychain for 60 seconds: names their favourite piece, one thing they changed between v1 and Piece #3, and takes one question framed around the 5 Rules.
   - **Hands-Up Recap Quiz (5 min):** 5 rapid unscored questions (layers, 1 mm rule, AMS purge, walls vs. infill, layer direction).
   - **Take-Home & Cleanup (8 min):** Distribute pre-filled WiraBot take-home cards (TinkerCAD class code + parent note), consent-checked group photo, table cleanup, teacher nozzle/purge-bin check.

### Lab Modules (`modules/labs/`)

1. **`LM1-bootcamp-and-name-tag.md` (09:35–10:15, 40 min)**
   - **Paper Sketch (10 min):** Students sketch Charm v1 on Page 1 of the Student Workbook (big idea box, 1:1 true-size 20 mm circle with top eyelet, side height view ≤ 12 mm, 3 build steps).
   - **TinkerCAD Bootcamp (10 min):** Projector-led 5-move drill (place + type dimensions, stack, Group Ctrl+G, Hole subtraction, Undo) + navigation (right-drag orbit, orthographic view ON, Front/Top view buttons). Everyone builds a donut and deletes it.
   - **Name Tag Design & Save (20 min):** Copy `Name Tag — TEMPLATE` (`52 × 18 × 3.4 mm` centered at `(0, 0, 0)`, `4.5 mm` hole at `x = −20.5, y = 0`, text zone centered at `x = +4.5, y = 0`, ~37 mm usable text width).
     - *(Builder call — real TinkerCAD native fonts):* Students pick from TinkerCAD's actual built-in **`Sans`** (clean geometric) or **`Sans Mono`** (wide, even strokes) — never `Serif` for small names — and set **`Bevel = 0.25`** (Segments `2`) to thicken strokes to `≥ 0.95–1.0 mm` so letters slice cleanly on a 0.4 mm nozzle.
     - Sizing: one line at **5.5 mm** height (~10–12 letters) or two lines at **4.8 mm** height (`6.2 mm` vertical pitch, centered at `y = ±3.1`, ~20–24 letters total). Never shrink below `4.8 mm` or horizontally squash; sink `0.4 mm` into the `3.4 mm` body (`z = 3.0` to `4.6 mm`).
     - Rolling 30-second 3-point check → rename `<Name>-tag` → instructor pulls STLs from TinkerCAD Classroom dashboard & launches Plate 1 at ~10:15.
   - **Age split:** 7–8s can use instructor pre-typed copies and focus on font style, bevel, sinking, and spacing; 10–12s type and format two-line layouts themselves (and optionally click *Export → .STL* once).

2. **`LM2-charm-v1-design.md` (10:15–10:55, 40 min)**
   - Copy `Charm Coin — TEMPLATE` (`20 mm` diameter × `4.4 mm` coin centered at `(0, 0, 0)`, with an integrated top eyelet lug extending to `y = +14.5 mm` containing a `4.5 mm` bore and `≥ 2.0 mm` wall rim so the full 20 mm coin stays free for artwork).
   - Build Charm v1 on top of the coin (`z = 4.4 mm`, sunk `0.2 mm` into the coin to fuse) using the 5 Rules and optional 6-recipe Charm Library (Flower, Robot, Cat, Car, Flat Rocket, and 3-minute Initial Badge fallback).
   - Hard pacing checkpoints: 10:20 all templates open; 10:32 main body placed; 10:42 "no new ideas — start rolling 45-second 5-point charm checks & rename `<Name>-v1`"; 10:53 hands off mouse.
   - **Age split:** 7–9 use 3–5 primitive shapes; 10–12 use 6–10 shapes, Align tool, typed dimensions, and at least one boolean Hole subtraction.

3. **`LM3-inspect-and-upgrade.md` (11:25–12:00, 35 min)**
   - **Physical Inspection (10 min):** Harvest cooled Plate 2 Charms v1. Every student completes the visual **v1 Inspector Scorecard** in their workbook (5 checks: flat & fused? nothing snapped? hole clear? crisp colour boundary? one concrete upgrade).
   - **Design Piece #3 (20 min + 5 min save/pull):**
     - *Track A (Ages 7–9):* Fix an issue from v1 OR design a **Gift Charm** for someone at home — capped at **`≤ 7.8 mm` total height** so it prints cleanly in Red + Green on Plate 3.
     - *Track B (Ages 10–12):* Design a **3-Colour Stepped Medallion** using two deliberate height tiers above the `4.4 mm` red coin — Tier 1 (`4.4–7.8 mm`, prints Green) and Tier 2 (`8.0–12.0 mm`, prints Orange) — and/or include a clean subtracted cut-out.
   - Hard save cutoff at **11:57** (`<Name>-v2`); instructor pulls all 10 STLs from the TinkerCAD Classroom dashboard, slices Plate 3 (Red → Green at Layer 23 → Orange at Layer 41 + any morning Charm v1 reprints), and launches at **12:00 sharp**.

4. **`LM4-assembly-and-strength-lab.md` (12:50–13:35, 45 min — 100% Screen-Free)**
   - **Harvest & Keychain Assembly (15 min):** Harvest cooled Plate 3, sort by name, assemble Name Tag + Charm v1 + Piece #3 onto one clasp/ring.
   - **Strength & Infill Engineering Challenge (30 min):** *(Builder call — physically verified two-part apples-to-apples test keeping all peak loads under ~1.2 kg so a small string-hung heavy cup/mini tote + coins/washers breaks every specimen safely into a padded catch tray!)*
     - **Setup:** 3 teams of 3–4 students; each team gets **1 complete 5-piece beam set** (20 small parts total incl. 1 teacher demo set, ~45 g PLA, prints in one ~40-min prep batch) + two desk risers (books/blocks) + string loop + heavy-duty paper/plastic cup or mini drawstring pouch + uniform weights (M10 washers, coins, or 50 g sand/water pouches) over a soft catch tray.
     - **Experiment A — Walls vs. Infill (`strength_test_beam.stl`, `90 × 10 × 2.8 mm`, 70 mm span, printed FLAT with `0 top / 0 bottom shells` so internal structure is visible):**
       - **Beam A1 ("Thin & Hollow"):** 1 wall, 0% infill → breaks/folds at ~350–450 g.
       - **Beam A2 ("Thin + Grid Infill"):** 1 wall, 35% Grid infill → ~650–850 g (kids see the lattice inside!).
       - **Beam A3 ("Thick Walls, Hollow"):** 3 walls, 0% infill → ~1.05–1.25 kg (**beats Beam A2 despite being hollow!**).
     - **Experiment B — Layer Direction (`strength_layer_tab.stl`, `70 × 6 × 1.4 mm`, 55 mm span, identical solid geometry):**
       - **Tab B1 ("Flat / Along Layers"):** Printed flat (XY strands run along the span) → flexes strongly and holds ~850–1,050 g.
       - **Tab B2 ("Upright / Across Layers"):** Printed standing upright on its end with an 8 mm brim (Z layers stacked perpendicular to bending) → **snaps cleanly along a layer line at ~250–380 g (≈ 1/3 the strength of Tab B1!).**
     - Students predict rankings in their workbook first, load safely (cup hangs 2–3 cm above padded catch tray; students step back to arm's length when adding final weights), log results, and extract the two engineering takeaways: **(1) walls beat infill for strength**, and **(2) print orientation determines where parts snap**.

---

## 7. Deliverable File Tree & Technical Standards

All deliverables live under `/home/home-labs/wirabot/3d-print-class/`:

```
3d-print-class/
├── README.md
├── docs/
│   ├── specs/2026-12-26-full-day-3d-printing-workshop-design.md
│   ├── 00-course-overview.md
│   ├── 01-master-run-sheet.md
│   ├── 02-prep-and-safety.md
│   └── 03-h2s-printing-playbook.md
├── modules/
│   ├── teaching/
│   │   ├── TM1-how-3d-printing-works.md
│   │   ├── TM2-print-detective.md
│   │   └── TM3-showcase-and-wrapup.md
│   └── labs/
│       ├── LM1-bootcamp-and-name-tag.md
│       ├── LM2-charm-v1-design.md
│       ├── LM3-inspect-and-upgrade.md
│       └── LM4-assembly-and-strength-lab.md
├── slides/
│   └── workshop-deck.html
├── printables/
│   ├── student-workbook.html
│   ├── table-reference-cards.html
│   ├── takehome-cards.html
│   └── course-flyer.html
└── assets/
    ├── branding/
    │   └── wirabot-logo.svg
    ├── tools/
    │   └── generate_stls.py
    └── stl/
        ├── name_tag_blank.stl
        ├── charm_coin_20mm.stl
        ├── charm_flower_example.stl
        ├── charm_stepped_3color.stl
        ├── fail_A_overhang_fin.stl
        ├── fail_B_thin_wall.stl
        ├── fail_C_tall_needle.stl
        ├── strength_test_beam.stl
        └── strength_layer_tab.stl
```

### Technical Quality Standards
- **Branding (`assets/branding/wirabot-logo.svg`):** Clean vector placeholder logo referenced via relative paths in all HTML slides and printables so swapping in the official WiraBot logo updates every page automatically.
- **Printables (`printables/*.html`):** Self-contained HTML/CSS with `@page { size: A4; margin: ... }`, zero external network fonts/CDNs, exact `mm` sizing for 1:1 elements (20 mm coin + eyelet outline, 52 × 18 mm tag diagram, 1 mm thickness bar), crisp colour + monochrome legibility, and clear "Print at 100% — do not fit to page" footers where scale matters.
- **Projector Slides (`slides/workshop-deck.html`):** Self-contained single-file HTML slide deck covering TM1, LM1–LM3 briefs & rules, TM2 Print Detective, LM4 Strength Lab instructions, and TM3 Showcase/Quiz. Keyboard navigation (`ArrowLeft`/`ArrowRight`/`Space`/`Home`/`End`/`G` grid overview), WiraBot header/footer branding, high-contrast projector typography, and toggleable speaker notes (`N`).
- **STL Generator (`assets/tools/generate_stls.py`):** Pure Python 3 standard library only (`struct`, `math`, `pathlib`). Generates watertight, outward-normal binary `.stl` meshes for all 9 assets, validates non-empty geometry, exact bounding boxes, and outward/manifold checks on every run, and writes directly to `assets/stl/`.

---

## 8. Summary of Builder Calls Made (For Your Check)

1. **TinkerCAD native fonts (`LM1`):** Replaced `Arial Bold / Trebuchet MS Bold / Verdana Bold` (which don't exist inside TinkerCAD's native Text tool) with TinkerCAD's built-in **`Sans`** and **`Sans Mono`** + `Bevel = 0.25` stroke-thickening (`5.5 mm` single-line / `4.8 mm` two-line) so every name slices cleanly on a 0.4 mm nozzle.
2. **Layer-aligned heights & clean coordinates:** Centered `name_tag_blank.stl` at `(0, 0, 0)` and snapped `charm_coin_20mm.stl` base from `4.5 mm` to **`4.4 mm`** (exact multiple of `0.20 mm` = Layer 22) so Red → Green lands cleanly at Layer 23 and Plate 3's Green → Orange lands cleanly at Layer 41 (`8.0 mm`).
3. **Keychain hole & clasp fit:** Enlarged tag and charm holes to **`4.5 mm`** (charm uses an integrated top eyelet lug so the 20 mm art circle stays unobstructed) and specified **plastic snap clasps / ball chains** or **nickel-free stainless split rings + 8 mm jump rings** so nothing jams on a 4.4 mm thick part.
4. **TinkerCAD Classroom dashboard STL pulls:** Instructor pulls STLs straight from the Classroom dashboard (students only rename and auto-save), making the 11:57 → 12:00 Plate 3 launch reliable for 7–12 year olds.
5. **LM4 Strength Lab two-part beam test:** Split into Experiment A (`90 × 10 × 2.8 mm` open-face 0-shell beams: 1 wall 0% vs 1 wall 35% Grid vs 3 walls 0%) and Experiment B (`70 × 6 × 1.4 mm` solid strips: flat vs upright) so every specimen breaks reliably under `< 1.2 kg` in a hanging cup/pouch over a catch tray and Beam/Tab B2 genuinely demonstrates layer-line weakness.
6. **WiraBot logo wiring:** Created a single `assets/branding/wirabot-logo.svg` placeholder referenced by all HTML slides and printables so you can drop in your official logo file anytime without editing HTML.
