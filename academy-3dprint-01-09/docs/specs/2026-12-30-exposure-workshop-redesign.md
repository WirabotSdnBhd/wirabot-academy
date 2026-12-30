# WiraBot 3D Printing Exposure Workshop — Revised Flow Design

**Date:** 2026-12-30  
**Status:** Draft (updated with approved snap-in oblong baseplate pivot) — awaiting final go-ahead  
**Audience:** Ages 7–12 (up to 10 students · mixed ages)  
**Format:** Single half-day exposure workshop, **09:30–12:30** (180 min · no lunch break)  
**Replaces (once approved):** Dec 29 2-plate flow documented in `docs/00`–`03`, `modules/`, `slides/`, `printables/` *(Dec 26 full-day spec remains archived for reference)*

---

## 1. Intent & Why We Are Revising

The Dec 29 kit works logistically, but it reads like a **compressed CAD & slicing course**, not an **exposure to 3D printing** for 7–12 year olds:

- **Too much cognitive load too soon:** Kids absorb layers, printer anatomy, 3 safety rules, and 5 design rules *before* touching TinkerCAD, then endure 62 straight minutes of CAD packed with exact numerical specs (`Bevel = 0.25`, `Segments = 2`, `z = 3.0 → 4.6 mm`, `Layer 18 / 23 / 41`, `≤ 7.8 mm` vs `8.0–12.0 mm`).
- **Stressful 2-plate bottleneck:** Trying to design *and* print both a Name Tag and a Custom Charm on one H2S in 180 minutes forces harsh cutoffs (`10:22`, *"NO NEW IDEAS!"*, `11:00`).
- **Backwards feedback loop:** The Failure Museum happens *after* laptops close forever, so kids cannot apply what they discover to their own designs.
- **Disconnected wrap-up lab:** The Strength Smash Lab's ratio math (`B1 ÷ B2`) and 6-exhibit Detective Casebook feel like a separate physics lesson bolted onto the print wait.

This redesign applies **youth maker pedagogy** (Constructionism / *low floor, wide walls*, Cognitive Load Theory limits of 2–3 new ideas for ages 7–9 and ~4 for ages 10–12, physical-first learning, and 15–20 minute rhythm cycles) around a **two-part snap-together bag tag**:

> **Hold Real Base → Wonder → Play → Design Your Tile → Watch It Print → Test & Explore → Snap It Together & Share**

---

## 2. Goals, Non-Goals & Anti-Goals

### Goals
- Every child leaves holding **one custom snap-together Hero Bag Tag**: a **pre-printed oblong baseplate** (chosen in their favourite colour at `09:30`) paired with a **custom Name + Icon insert tile** they designed and printed **live** during the workshop, snapped in with a satisfying *click!*
- **Instant physical intuition:** Kids hold the real baseplate *before* opening TinkerCAD — seeing 1:1 scale right in their hands (*"Will my name fit inside here?"*).
- **Low floor, wide walls:** Ages 7–9 decorate quickly with their name + chunky ready-made icons; ages 10–12 customize layout, add `Hole` cutouts, or stack a 3rd colour layer on top.
- **Rules learned *by touch before CAD*:** Kids feel a sample snap-fit + 2 funny fail prints *before* opening TinkerCAD and follow only **3 simple visual rules** (plus `Y = Yes, T = Spaghetti!`).
- **Fast, relaxed live print:** Printing only the slim custom insert tiles takes **~18–26 min** for all 10 kids on **one H2S plate** — freeing up generous hands-on discovery time and a massive emergency reprint buffer.

### Non-Goals
- Designing the final oblong baseplate CAD geometry right now *(explicitly deferred — see Section 6)*.
- Teaching full CAD mastery, parametric tolerances, or slicing theory to kids.
- Producing two separate custom *designed* pieces per child.
- Covering all 6 forensic failure modes or calculating structural ratios (`B1 ÷ B2`).

### Anti-Goals (Failure Even If Everything Prints)
- **Shame or tears during CAD:** No kid hits a hard cutoff panicked or empty-handed; a 2-minute rescue combo guarantees a great tile.
- **Wall-of-talk lectures:** Never talk for more than ~5–7 consecutive minutes without kids touching, moving, guessing, or clicking something.
- **Broken snap fit:** If a kid stretches the outer footprint of their insert tile, it won't click into the pocket — keep the **outer footprint fixed** while everything *inside/on top* stays freely creative. *(Instructor quickly verifies footprint during the break.)*
- **Jargon overload on slides/handouts:** Keep instructor-only slicer specs (`0.20 mm`, flush multipliers, clearance tolerances) inside the instructor playbook, **off** kid-facing slides and handouts.

---

## 3. Fixed Constraints & Hardware Assumptions

- **Schedule:** `09:30–12:30` (180 min, no lunch break).
- **Group:** Up to **10 students**, ages **7–12**, 1 instructor (1 helper recommended).
- **Printer:** 1× **Bambu Lab H2S** (340 × 320 mm textured PEI, 0.4 mm nozzle, chamber heater **OFF** for PLA, door closed, filter ON, no laser module).
- **AMS 2 Pro Spools (unchanged):** Slot 1 **Blue** · Slot 2 **Red** · Slot 3 **Green** · Slot 4 **Orange** (PLA Basic/Matte).
- **Pre-Class Prep:** Batch of **oblong snap-in baseplates printed the day before class** (across all 4 colours, ~14–16 total including spares) so they are ready to hand out immediately at `09:30`.
- **External USB/wireless mice** on all student laptops; pre-configured **TinkerCAD Classroom** accounts.
- **Offline-ready deliverables:** HTML projector deck + PDF backup + A4 100%-scale printables + pure-Python `generate_stls.py` + portable relative paths.
- **Privacy:** Zero-PII celebration photo (hands-in-a-circle holding finished snapped bag tags).

---

## 4. Approaches Considered

| Approach | Summary | Trade-off | Verdict |
|---|---|---|---|
| **A. Pre-Printed Oblong Base + Live Snap-In Custom Tile** | Day-before batch of colourful oblong baseplates with recessed pocket; kids design & live-print matching Name + Icon insert tile (~18–26 min!), then **snap together** (*click!*). | Final oblong baseplate pocket/tolerance tuned separately; fixed outer tile footprint needed for snap fit. Huge payoff: instant 1:1 prop, super-fast live print, no glue mess, tons of assembly delight. | **Selected** |
| **B. One-Piece Remix Hero Bag Tag (Full Print Live)** | Print entire 45–50 mm tag + base live (~35–42 min). | Good freedom, *but* slower live print, no tactile baseplate at `09:30`, and kids don't get to pick from 4 baseplate colours or snap parts together. | Superseded by user idea |
| **C. Keep 2 Live Plates (Name Tag + Charm)** | Original Dec 29 2-plate design, reordered. | Still a tight single-printer schedule for 10 kids in 180 min — feels like a compressed course. | Rejected |

**Joining method options considered:**
- **Snap-in recessed pocket** *(selected)* — zero glue mess, neat border, satisfying *click!* (optional tiny dab of adult-applied gel glue only as backup if a single unit feels loose).
- Flat baseplate + clear mounting tape / glue — simpler tolerance, allows overhang past base edge, less satisfying than a true snap fit.

---

## 5. Redesigned 3-Hour Flow (`09:30–12:30`)

```text
09:30–09:50 (20m)  Act 1: Touch & Wonder        [Pick oblong base colour · Demo print 09:38]
09:50–10:15 (25m)  Act 2: 3D Playground         [12m 3-move game · 5m sketch w/ base · 8m open tile]
10:15–10:55 (40m)  Act 3: Design Your Tile      [Name + chunky icons inside fixed tile · 3 Kid Rules]
10:55–11:10 (15m)  Act 4: Break + Slice Magic   [Snack/stretch · slice all 10 live → Print 11:10]
11:10–11:45 (35m)  Act 5: Screen-Free Lab       [Printer watch · 3–4 Fails · Snap Battle · Swap]
11:45–12:15 (30m)  Act 6: Reveal & Snap Build   [Pop fresh tiles · CLICK into base! · clasp + beads]
12:15–12:30 (15m)  Act 7: Show & Celebrate      [Popcorn share · Y/T clap quiz · photo · cards]
```

### Act-by-Act Breakdown

1. **Act 1 · Touch & Wonder (`09:30–09:50`, 20m — Physical-First)**
   - `09:30–09:38` (8m): Laptops stay shut. Lay out the colourful pre-printed **oblong baseplates** (Blue, Red, Green, Orange) — **every kid picks their favourite base colour!** Pass one completed sample tag so they hear/feel the *snap!* Two-sentence mission: *"Today you're designing the custom top plate that clicks straight onto the tag in your hand!"*
   - `09:38–09:44` (6m): Start pre-sliced tiny **Demo Print** (Blue PLA, ~10–12 min — mini Benchy or WiraBot coin) so the H2S wakes up live. Quick 3 safety call-outs (*toes behind tape, eyes only, tell teacher*).
   - `09:44–09:50` (6m): Pass **2 Funny Fails** (*Floating Ghost E* + *Spaghetti Cliff A*). Kids guess why they broke, discovering the **3 Kid Rules** + stand-up **`Y = Yes, T = Spaghetti!`** check.

2. **Act 2 · 3D Playground (`09:50–10:15`, 25m — Low Floor, Zero Fear)**
   - `09:50–10:02` (12m): Laptops open (already on TinkerCAD Classroom + **external mice**!). Playful **3-move warm-up** (*Spin the view cube · Make it tall/flat · Stack + `Ctrl+Z`*). Zero rules lecture!
   - `10:02–10:07` (5m): **Screen reset + Demo Reveal!** Pop the cooled demo print off the PEI plate and pass it around. Kids place their **real oblong baseplate** next to their **1-page Maker Sheet** and doodle their name + 1–2 icons inside the 1:1 pocket outline!
   - `10:07–10:15` (8m): Open the **Insert Tile Template** in TinkerCAD Classroom (plus browse the chunky Icon Library).

3. **Act 3 · Design Your Custom Name + Icon Tile (`10:15–10:55`, 40m — Wide Walls, No Panic)**
   - `10:15–10:38` (23m): **Create on top of the tile!**
     - **Ages 7–9 (Decorate):** Add name/initials (using chunky rounded font) + 1–2 pre-sized ready-made icons inside the tile area.
     - **Ages 10–12 (Upgrade):** Full name layout, optional **`Hole` cutout** into the raised layer, or stack a **2nd raised colour tier** (3rd colour accent!) on top.
     - Remind kids gently: *"Keep the bottom rectangle frame the exact same size so it clicks into your baseplate!"*
   - `10:38–10:45` (7m): **Gentle check-in!** Anyone stuck pivots effortlessly to **Rescue Combo**: big chunky initial/nickname + 1 favourite icon (done in 2 minutes, looks awesome!).
   - `10:45–10:55` (10m): **Rolling 3-Rule visual checks** (*Side View: Touching? Chunky? Fits inside the frame?*) → rename `<Name>` → instructor pulls STLs silently from Classroom dashboard as each student finishes.

4. **Act 4 · Break + Live Slice Magic (`10:55–11:10`, 15m)**
   - `10:55–11:05` (10m): **Laptops close permanently!** Screen-free stretch, water, toilet, snack ≥ 2 m from printer. Instructor pulls any last STLs & verifies outer tile footprints + shared base slab height.
   - `11:05–11:10` (5m): Gather at projector for **"Magic Slice"** — drop all 10 kids' custom tiles onto the H2S plate together, scrub the layer slider so every kid spots *their* name as stacked plastic pancakes, and press **Print at `11:10` sharp!** *(Est. ~18–26 min → finishes **`~11:30–11:36`**, cools by **`11:42`**!)*

5. **Act 5 · Screen-Free Maker Discovery (`11:10–11:45`, 35m — While It Prints)**
   - `11:10–11:25` (15m): **Printer Window + Funny Fail Mystery (3–4 Cases)** — Watch Layer 1–2 go down live on the H2S, then pass **A** (*Spaghetti Cliff*), **E** (*Floating Ghost*), **C** (*Leaning Tower*), and optional bonus **D** (*Muddy Colour Bleed*) — fast team vote: *"Design Oops or Printer Oops?"* (No 6-exhibit workbook grind!)
   - `11:25–11:40` (15m): **Snap Battle: "Which Print Wins?"** *(pause 2 min around `~11:25` to watch the live AMS colour swap purge!)* — Lively group cheer test using **B2 (Upright) vs. B1 (Flat)** (*the Pancake Rule!*) with gentle washers & padded tray. Optional fast Round 2: **A2 (1W 35% Grid) vs. A3 (3W Hollow)** if time/energy permits! Zero calculators or ratio math.
   - `11:40–11:45` (5m): Gather as the fast plate **finishes & cools** — quick pit-crew table reset & grab snap clasps (+ optional bead/cord trays)!

6. **Act 6 · Big Reveal, Snap-In Assembly & Lanyard (`11:45–12:15`, 30m)**
   - Flex the cooled PEI plate **together** (satisfying pop!) and hand out each kid's **custom Name + Icon tile**.
   - **THE BIG MOMENT:** Press the tile firmly into the **oblong baseplate** they picked at `09:30` — ***CLICK!*** *(Adult station has a drop of clear gel glue only if any tile fits slightly loose.)*
   - Clip onto **snap clasp** (+ optional colourful paracord / pony beads zipper pull) and clip it straight onto their school bag!
   - *Giant emergency solo-reprint buffer (`11:50–12:10`):* Any single lifted/glitched tile reprints solo in **~5–6 minutes** before showcase!

7. **Act 7 · Show & Celebrate (`12:15–12:30`, 15m)**
   - Casual **Stand-and-Show** (~20 sec each: *"Hold up your tag — tell us your base colour & favourite icon!"*).
   - **3-Question Clap / Y-vs-T Recap** (playful, zero test vibe).
   - Hands-in-a-circle zero-PII photo + **WiraBot Take-Home Card** (TinkerCAD Class Code + *Hot-Car PLA > 55 °C* tip) → **12:30 dismissal.**

---

## 6. Two-Piece Bag Tag — Interface Spec *(Baseplate Geometry TBD Later)*

> **Note:** Per user direction (*"We can design the oblong plate later on"*), exact CAD dimensions, corner radii, detent bumps, and snap tolerances for the **oblong baseplate** and **matched insert tile** will be designed and test-printed separately (e.g., on the H2S to verify exact *click* clearance). The rest of the curriculum uses the **interface contract** below so every doc/slide/handout stays clean and easy to finalize in one number swap.

### Hardware Interface Contract (Placeholders Pending Final Baseplate Design)
- **Part 1 — Oblong Baseplate *(Pre-printed day before class · 14–16 pcs across Blue/Red/Green/Orange)*:**
  - Chunky oblong rounded silhouette (rough target: **`~60–70 mm × 26–30 mm × 4.5–5.5 mm`**)
  - Built-in keyring hole (**`4.5 mm`** bore, reinforced rim)
  - **Recessed snap-in pocket** (`~1.8–2.2 mm` deep, corner lead-in chamfer + subtle snap nubs/friction lip; target clearance **`~0.20–0.30 mm`** per side — test-print 1 fit coupon before batching!)
- **Part 2 — Custom Name + Icon Insert Tile *(Designed & live-printed in class · 10 pcs on 1 plate)*:**
  - **Fixed outer slab** matching the recessed pocket (**`[POCKET_W] × [POCKET_H] × 1.8–2.0 mm`**), sitting flush or slightly proud once snapped in
  - **Raised custom design zone** (`+1.8–2.4 mm`, sunk slightly into slab to fuse cleanly; optional Track B 2nd raised accent tier `+1.6–2.0 mm`)
  - **AMS Colour Plan (existing spools — 1 or 2 global swaps):**
    - *Simple 1-colour tile option (fastest ~16–20 min):* All tiles printed in crisp contrasting colour vs. baseplate (e.g., Orange or Green tiles, or quick cohort pick).
    - *Recommended 2-colour tile option (~20–26 min):* Shared **slab colour** (`L1–L9`) → contrasting **raised Name + Icon colour** (`L10–L20`, e.g., Blue slab → Orange letters, or vice versa!) → optional Track B 3rd-colour top accent (`L21+`).
    - *(Exact swap layers finalized once insert tile thickness is locked after baseplate test-fit!)*

### Ready-Made Chunky Icon Pack (Pre-Sized STLs, `≥ 1.5 mm` Min Stroke)
Placed on a separate **`Icons Library`** TinkerCAD design so 7–9s decorate in seconds while 10–12s remix freely:
- `icon_star.stl` · `icon_heart.stl` · `icon_bolt.stl` · `icon_rocket.stl` · `icon_paw.stl` · `icon_smile.stl`

### Backup Join Contingency
- Instructor kit keeps **1 tube of clear gel superglue** *(adult-operated only!)* on standby in case a single tile is slightly loose after cooling, or a kid picks a looser tolerance test unit.

---

## 7. The 3 Kid Rules (Kid-Facing Vocabulary)

| # | Kid Rule | What It Replaces | Physical Check |
|---|---|---|---|
| **1** | **Touch It!** | Floating-gap rule + sink math + Front-View Z specs | Spin camera sideways — zero air gap above the tile! |
| **2** | **Keep It Chunky!** | `≥ 1.0 mm`, `Bevel = 0.25`, Arachne, tiny-text rule | Thicker than a coin / `Y = Yes, T = Spaghetti!` |
| **3** | **Keep the Frame!** | Fixed insert-tile outer footprint for snap-in pocket | Don't stretch or poke past the outer snap border! |

*(Exact dimensions, font recommendations like `Sans`/`Sans Mono`, and slicer settings live **only** in the instructor playbook — never on kid slides!)*

---

## 8. File-by-File Implementation Plan (When Approved)

### Reused Assets
- **Official branding:** `assets/branding/wirabot-logo.svg`, `wirabot-shield.png` (unchanged).
- **Existing fail & strength STLs:** Keep `fail_A`, `fail_C`, `fail_E` (+ optional `fail_D` reusing `charm_flower_example.stl`), `strength_layer_tab.stl` (B1/B2), `strength_test_beam.stl` (A2/A3). Keep `fail_B` & `fail_F` as optional bonus props.
- **Deferred (not built in this pass):** Final **oblong baseplate & matched insert tile CAD** — user will design/tune later; keep a clear placeholder spec note in `03-h2s-printing-playbook.md` and `assets/tools/`.

### Updated Deliverables
1. **Icon Pack STLs (`assets/tools/generate_stls.py` → `assets/stl/`):**
   - Add the **6 chunky ready-made icons** (`icon_star`, `icon_heart`, `icon_bolt`, `icon_rocket`, `icon_paw`, `icon_smile`) — watertight, pure Python, ready to drop onto insert tiles.
   - *(Leave existing STLs intact so nothing breaks; add oblong baseplate + insert tile once designed later.)*
2. **Core Docs (`README.md`, `docs/00`–`03`):**
   - `README.md` — Update headline, 7-act schedule, 2-part snap-in Hero Bag Tag description, and file index.
   - `docs/00-course-overview.md` — Exposure pedagogy, 3 Kid Rules, snap-in oblong base + live insert tile, 7–9 vs 10–12 split.
   - `docs/01-master-run-sheet.md` — New `09:30–12:30` minute-by-minute instructor + H2S dual-track sheet + fast-slice & loose-fit recovery levers.
   - `docs/02-prep-and-safety.md` — T-1 day oblong baseplate batching (4 colours, 14–16 pcs), TinkerCAD Classroom setup (`Insert Tile` + `Icons Library`), optional beads/paracord + backup adult gel glue in BOM.
   - `docs/03-h2s-printing-playbook.md` — T-1 baseplate batch placeholder spec, Demo Print, single fast **Live Insert Tile Plate** (~18–26 min), 3–4 Funny Fails, Snap Battle sets, fast-slice safety valves.
3. **Teaching & Lab Modules (`modules/`):** *(Keeping existing filenames for clean cross-links; updating titles & content)*
   - `TM1-how-3d-printing-works.md` → **Act 1: Touch & Wonder**
   - `LM1-bootcamp-and-name-tag.md` → **Act 2: 3D Playground**
   - `LM2-charm-v1-design.md` → **Act 3: Design Your Custom Name + Icon Tile**
   - `TM2-print-detective.md` → **Acts 4–5: Slice Magic, Printer Watch & 3–4 Funny Fails**
   - `LM3-assembly-and-strength-lab.md` → **Acts 5–6: Snap Battle, Reveal & Snap-In Assembly**
   - `TM3-showcase-and-wrapup.md` → **Act 7: Show & Celebrate**
4. **Printables (`printables/`):**
   - `student-workbook.html` → Lighter, playful **Maker Passport** (1–2 pages: 1:1 oblong sketch box + 4-case Funny Fail checkboxes + Snap Battle guess box, zero ratio math).
   - `table-reference-cards.html` → Kid-friendly **3 Rules Card**, **Icon Ideas**, and **Quick 7–9 / 10–12 Tips**.
   - `takehome-cards.html` & `course-flyer.html` → Sync copy to snap-together Hero Bag Tag exposure workshop (preserve editable placeholders).
5. **Projector Deck (`slides/workshop-deck.html` & `.pdf`):**
   - Update slides to match the 7-act snap-in bag tag flow (~16–18 visual slides, keeping WiraBot branding, `N` speaker notes, `G` grid, `F` fullscreen, editable Class Code). Re-export PDF if a browser print tool is available.
6. **Status Handover:** Update `PROJECT-STATUS.md` (explicitly noting the **pending oblong baseplate + insert tile CAD** as next step!).

---

## 9. Small Calls Made (Please Flag Any You'd Change)

1. **Keeping the oblong baseplate geometry out of this pass** (interface placeholders only), matching *"We can design the oblong plate later on."*
2. **Default live tile print:** Recommending a **2-colour slab + raised name/icons** (~20–26 min on H2S, big contrast boost over a plain single-colour slab) with a **1-colour fallback** (~16–20 min) if tight on time.
3. **Rule 3 updated** from *"Keep the Hole Open"* to **"Keep the Frame!"** — since the keyring hole already lives safely on the pre-printed oblong baseplate, the #1 kid-proofing check during CAD is now keeping the outer tile edge inside the snap pocket!
4. **Optional adult gel glue backup** in the prep kit just in case one snap unit prints slightly loose.
5. **Optional beads/paracord lanyard add-on** in the BOM (workshop still works great with plain snap clasps).
