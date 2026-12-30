<p align="left">
  <img src="assets/branding/wirabot-academy-logo.png" alt="WiraBot Academy Logo" width="110" />
</p>

# WiraBot 3D Printing Exposure Workshop (Ages 7–12 · 09:30–12:30)

> **Three Hours · One Printer · One Snap-Together Hero Bag Tag · Zero Stress**
>
> **Hold Real Base → Wonder → Play → Design Your Tile → Watch It Print → Explore → Snap It Together & Share**

A joyful, offline-ready, **3-hour (`09:30–12:30`, no lunch break)** hands-on **exposure to 3D printing** workshop built by **WiraBot** for up to **10 students aged 7–12**, powered by a single **Bambu Lab H2S + AMS 2 Pro**.

Instead of cramming a full CAD course into one morning, every student **picks a colourful pre-printed oblong baseplate at `09:30`**, designs their own **custom Name + Icon snap-in insert tile** in TinkerCAD, watches all 10 tiles print **live in ~18–26 minutes**, explores funny print fails and a cheering Snap Battle while waiting, and finishes by **snapping their custom piece straight into their bag tag (*CLICK!*)**.

---

## Workshop at a Glance

| Parameter | Specification |
|---|---|
| **Format & Goal** | **Exposure to 3D Printing** — spark curiosity, *low floor / wide walls*, zero jargon overload |
| **Schedule** | **09:30–12:30** (180 min total: ~60 min playful CAD + 10 min break + ~110 min tactile/hands-on, **no lunch break**) |
| **Target Ages** | **7–12 years old** (one unified **Decorate & Remix** flow for everyone) |
| **Group Size** | Up to **10 students** · 1 adult instructor (1 helper recommended) |
| **3D Printer** | 1× **Bambu Lab H2S** (340 × 320 mm textured PEI plate, 0.4 mm nozzle, chamber heater **OFF** for PLA, door closed, filter on, **no laser module**) |
| **Multi-Colour Unit** | 1× **AMS 2 Pro** — Slot 1 **Blue** · Slot 2 **Red** · Slot 3 **Green** · Slot 4 **Orange** (Bambu PLA Basic or Matte only) |
| **Student Take-Home** | **1 Snap-Together Hero Bag Tag:** (1) Pre-printed **oblong baseplate** (chosen in Blue/Red/Green/Orange at `09:30`) + (2) **Live-printed custom Name + Icon insert tile** + snap clasp *(optional beads/cord pull)* |
| **3 Tile Rules** | **1. Touch the Tile!** · **2. Keep It Thick!** · **3. Stay Inside the Edge!** |
| **Live Print Time** | **~18–26 minutes** for all 10 custom insert tiles on **ONE H2S plate** (huge reprint safety buffer!) |
| **STL Pipeline** | Students rename `<Name>` & auto-save; instructor pulls STLs silently from the **TinkerCAD Classroom dashboard** |

---

## 7-Act Flow (`09:30–12:30`)

```text
09:30–09:50 (20m)  Act 1 · Touch & Wonder       [Pick oblong base colour · Demo print 09:38]
09:50–10:15 (25m)  Act 2 · 3D Playground        [12m 3-move game · 5m sketch w/ base · 8m open tile]
10:15–10:55 (40m)  Act 3 · Design Your Tile     [Name + chunky icons inside fixed tile · 3 Kid Rules]
10:55–11:10 (15m)  Act 4 · Break + Slice Magic  [Snack/stretch · slice all 10 live → Print 11:10]
11:10–11:45 (35m)  Act 5 · Screen-Free Lab      [Printer watch · 3–4 Fails · Snap Battle · Swap]
11:45–12:15 (30m)  Act 6 · Reveal & Snap Build  [Pop fresh tiles · CLICK into base! · clasp + beads]
12:15–12:30 (15m)  Act 7 · Show & Celebrate     [Popcorn share · A/B/C quiz · photo · class code]
```

---

## Quick Start for Instructors

1. **Read the Core Playbooks:**
   - Start with [docs/00-course-overview.md](docs/00-course-overview.md) for the exposure pedagogy, 3 Tile Rules, and unified Decorate & Remix flow.
   - Print or keep open [docs/01-master-run-sheet.md](docs/01-master-run-sheet.md) as your minute-by-minute `09:30–12:30` command sheet.
2. **Prepare Classroom, Accounts & Day-Before Prints:**
   - Follow [docs/02-prep-and-safety.md](docs/02-prep-and-safety.md) for T-7 to Day-Of setup, TinkerCAD Classroom, BOM, and safety rules.
   - Follow [docs/03-h2s-printing-playbook.md](docs/03-h2s-printing-playbook.md) to **pre-print the oblong baseplate batch a day before class** (14–16 pcs across Blue/Red/Green/Orange — *final pocket CAD pending separate design/fit test*), plus Demo Print, Funny Fail props, and Snap Battle tabs.
3. **Present Offline (WiraBot Brand Deck):**
   - Open [slides/workshop-deck.html](slides/workshop-deck.html) directly in Chrome/Edge/Safari on the projector (zero internet required; `N` for speaker notes, `G` for grid, `F` for fullscreen) — or use [slides/workshop-deck.pdf](slides/workshop-deck.pdf).
4. **Print A4 Handouts (100% Scale — "Actual Size"):**
   - [printables/student-workbook.html](printables/student-workbook.html) — 2-page playful **Maker Passport** (1:1 oblong sketch box, Funny Fail Mystery checkboxes, Snap Battle prediction)
   - [printables/table-reference-cards.html](printables/table-reference-cards.html) — **3 Tile Rules Card**, **6 Chunky Icon Ideas**, and **4-Step Decorate & Remix Checklist**
   - [printables/course-flyer.html](printables/course-flyer.html) — A4 marketing flyer (editable date, RM fee, venue, contact & QR)
5. **Regenerate STLs (Optional):**
   - **17** watertight binary STLs in `assets/stl/` (11 original templates/props + **6 new chunky Icon Library STLs**). Re-run `python3 assets/tools/generate_stls.py` anytime (Python 3 stdlib only).

---

## Complete Kit Directory

### Design Spec & Core Docs
- [docs/specs/2026-12-30-exposure-workshop-redesign.md](docs/specs/2026-12-30-exposure-workshop-redesign.md) — Approved Dec 30 exposure redesign spec *(Dec 26 full-day spec kept for reference)*.
- [docs/00-course-overview.md](docs/00-course-overview.md) — Exposure pedagogy, 3 Kid Rules, snap-together bag tag concept, and age split.
- [docs/01-master-run-sheet.md](docs/01-master-run-sheet.md) — Minute-by-minute `09:30–12:30` dual-track run sheet & recovery levers.
- [docs/02-prep-and-safety.md](docs/02-prep-and-safety.md) — T-7 to Day-Of checklist (incl. T-1 baseplate batch), TinkerCAD setup, MYR BOM, and safety rules.
- [docs/03-h2s-printing-playbook.md](docs/03-h2s-printing-playbook.md) — H2S + AMS 2 Pro recipes for T-1 baseplates *(interface spec)*, Demo Print, **single live Insert Tile plate**, Funny Fails, Snap Battle tabs, and fast-slice valves.

### Teaching & Lab Modules (`modules/`)
- [modules/teaching/TM1-how-3d-printing-works.md](modules/teaching/TM1-how-3d-printing-works.md) — **Act 1 (`09:30–09:50`):** Touch & Wonder (pick baseplate, What/Why/How, Demo Print, 3 Tile Rules).
- [modules/labs/LM1-bootcamp-and-name-tag.md](modules/labs/LM1-bootcamp-and-name-tag.md) — **Act 2 (`09:50–10:15`):** 3D Playground (12m 3-move video game, Demo Reveal, 1:1 sketch w/ baseplate, open tile).
- [modules/labs/LM2-charm-v1-design.md](modules/labs/LM2-charm-v1-design.md) — **Act 3 (`10:15–10:55`):** Decorate & Remix Custom Name + Icon Tile (single unified workflow, 2-min rescue, rolling 3-rule checks).
- [modules/teaching/TM2-print-detective.md](modules/teaching/TM2-print-detective.md) — **Acts 4–5 (`10:55–11:25`):** Break, Live Magic Slice (`11:10`), Printer Watch & 3–4 Funny Fail Mystery (with 3D fix demos).
- [modules/labs/LM3-assembly-and-strength-lab.md](modules/labs/LM3-assembly-and-strength-lab.md) — **Acts 5–6 (`11:25–12:15`):** Snap Battle (Flat vs. Upright), live AMS swap, Reveal & **Snap-In Assembly** (*CLICK!*).
- [modules/teaching/TM3-showcase-and-wrapup.md](modules/teaching/TM3-showcase-and-wrapup.md) — **Act 7 (`12:15–12:30`):** Popcorn Show & Tell, playful A/B/C lightning quiz, zero-PII circle photo, live Class Code.

### Slides, Printables, Branding & STLs
- **Slides:** [slides/workshop-deck.html](slides/workshop-deck.html) · [slides/workshop-deck.pdf](slides/workshop-deck.pdf)
- **A4 Printables:** [student-workbook.html](printables/student-workbook.html) · [table-reference-cards.html](printables/table-reference-cards.html) · [course-flyer.html](printables/course-flyer.html)
- **Branding & Artwork Prompts:** [assets/branding/wirabot-academy-logo.png](assets/branding/wirabot-academy-logo.png) · [assets/images/IMAGE-PROMPTS.md](assets/images/IMAGE-PROMPTS.md)
- **STL Generator & 17 Watertight Meshes:** [assets/tools/generate_stls.py](assets/tools/generate_stls.py)
  - **6 New Chunky Icons Library:** `icon_star.stl` · `icon_heart.stl` · `icon_bolt.stl` · `icon_rocket.stl` · `icon_paw.stl` · `icon_smile.stl`
  - **Funny Fail Props:** `fail_A_overhang_fin.stl` · `fail_C_tall_needle.stl` · `fail_E_floating_bridge.stl` · *(Exhibit D uses `charm_flower_example.stl`)* · *(bonus: `fail_B`, `fail_F`)*
  - **Snap Battle Props:** `strength_layer_tab.stl` · `strength_test_beam.stl`
  - **Legacy Templates (kept intact):** `name_tag_blank.stl` · `charm_coin_20mm.stl` · `charm_stepped_3color.stl`
  - **Pending Separate CAD Step:** Final **oblong snap-in baseplate** + matched **insert tile** STL (interface spec in `docs/03-h2s-printing-playbook.md`).
