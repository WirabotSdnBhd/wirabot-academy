<p align="left">
  <img src="../assets/branding/wirabot-academy-logo.png" alt="WiraBot Academy Logo" width="104" />
</p>

# 02 — Preparation, Classroom Setup, BOM & Safety

**Program:** WiraBot 3D Printing Exposure Workshop (Ages 7–12 · **09:30–12:30**, 3 hours, no lunch break · Up to 10 Students)
**Printer:** 1× Bambu Lab H2S + AMS 2 Pro (PLA only, chamber heater OFF, **no laser module**)

---

## 1. Countdown Preparation Checklist

### T-7 Days (Setup, Props & Account Check)
- [ ] **Brand & Flyer:** Confirm [assets/branding/wirabot-academy-logo.png](../assets/branding/wirabot-academy-logo.png); fill date, venue, RM fee, contact, and QR on [printables/course-flyer.html](../printables/course-flyer.html).
- [ ] **Verify STLs:** Confirm all **17** binary STLs exist in `assets/stl/` (run `python3 assets/tools/generate_stls.py` anytime — pure Python 3 stdlib).
- [ ] **Pre-Print Reusable Classroom Props** (see [03-h2s-printing-playbook.md](03-h2s-printing-playbook.md)):
  - [ ] **Funny Fail Exhibits (Core 4):**
    - `fail_A_overhang_fin.stl` (*Spaghetti Cliff*)
    - `fail_C_tall_needle.stl` (*Leaning Tower*)
    - `charm_flower_example.stl` (*Muddy Colour Bleed* — Exhibit D, low flush + Prime Tower OFF)
    - `fail_E_floating_bridge.stl` (*Floating Ghost*)
    - *(Optional extra props in drawer: `fail_B_thin_wall.stl`, `fail_F_stringing_tiny_text.stl`)*
  - [ ] **Snap Battle Props (1–2 sets minimum, 3 sets for small squads):** `strength_layer_tab.stl` (**B1 flat** + **B2 upright** with `8 mm` brim). Label ends with marker.
  - [ ] **1–2 Completed Sample Snap-Together Tags:** Demonstrate the exact *click!* feel at `09:30`.
  - [ ] **Spare Emergency Tiles:** 3–4 generic fun tiles (`MAKER`, `STAR`, `WIRA`) just in case.

### T-1 Day (Baseplate Batch, Accounts & Printouts)
- [ ] **PRE-PRINT OBLONG BASEPLATE BATCH *(Required!)*:** Print **14–16 oblong snap-in baseplates** across all 4 AMS colours (**~4 Blue, ~4 Red, ~4 Green, ~4 Orange**) using the final baseplate STL *(to be designed & test-fitted separately — print 1 fit coupon first!)*. Place in a colourful tray ready for kids to pick at `09:30`!
- [ ] **Pre-Slice Tiny Demo Print:** Blue PLA mini Benchy or small WiraBot coin (**~10–12 min**) saved straight on H2S internal storage.
- [ ] **TinkerCAD Classroom Setup (Section 2):** Private class, nickname-only seats (no student emails), publish **Insert Tile — TEMPLATE** *(once finalized)* + **Icons Library** (6 chunky icons).
- [ ] **Optional Pre-Typed Templates for 7–8s:** For registered young learners who type slowly, pre-drop their nickname in `Sans` on a duplicate tile.
- [ ] **Print A4 Handouts** (**"Actual Size / 100% — Do NOT Fit to Page"**):
  - [ ] 11× [printables/student-workbook.html](../printables/student-workbook.html) (2-page **Maker Passport**).
  - [ ] 5× [printables/table-reference-cards.html](../printables/table-reference-cards.html) (1 per 2 students; sleeve or laminate).
  - [ ] 1× [01-master-run-sheet.md](01-master-run-sheet.md) on clipboard.

### T-0 Morning (`09:00–09:30` Room Setup)
- [ ] **Welcome Table:** Spread the **14–16 colourful pre-printed oblong baseplates** + 1–2 assembled sample tags ready to snap!
- [ ] **Printer Zone:** H2S on sturdy table away from AC drafts/snacks. Bright **60 cm safety perimeter** taped on the floor. AMS 2 Pro order: **1: Blue · 2: Red · 3: Green · 4: Orange**. Chamber heater **OFF**, textured PEI wiped with IPA, purge chute empty.
- [ ] **Student Stations (10 Seats):** 10 charged laptops + **10 external scroll-wheel mice** (+ 1 spare!). Open Chrome to `https://www.tinkercad.com/joinclass`, lids **CLOSED** until `09:50`.
- [ ] **Projector & Slicer Laptop:** Open [slides/workshop-deck.html](../slides/workshop-deck.html) (`N` = speaker notes) or PDF backup. Open **TinkerCAD Classroom dashboard** + **Bambu Studio** on slicer laptop.
- [ ] **Adult Rescue Pouch:** Flush cutters, small tube of **clear gel superglue** *(adult-only backup for any loose snap fit!)*, wet wipes, spare snap clasps.
- [ ] **Attendance & Photo Consent:** Track nicknames, allergies, parent pickup numbers, and photo consent at drop-off.

---

## 2. TinkerCAD Classroom Setup (Low Friction, Privacy-First)

1. Sign into WiraBot instructor TinkerCAD account → **Classes → Create New Class** (Visibility: **Private**).
2. Add seats using **first name + seat code** (e.g., `aisyah01`, `danish02`) — **no student emails or surnames**.
3. Write the **9-digit Class Code** on the whiteboard so kids can join easily at `09:50`.
4. Publish two starter items:
   - **`Insert Tile — TEMPLATE`**: Matched oblong insert slab *(final STL pending baseplate design)* — keep outer slab locked if TinkerCAD locking works cleanly, or remind kids of **Rule 3: Keep the Frame!**
   - **`Icons Library`**: Import all 6 chunky watertight icons from `assets/stl/`: `icon_star.stl`, `icon_heart.stl`, `icon_bolt.stl`, `icon_rocket.stl`, `icon_paw.stl`, `icon_smile.stl`.
5. **External mice are strongly recommended** — trackpads frustrate 7–9 year olds within minutes.
6. **STL Collection:** Kids simply rename `<Name>` and click the TinkerCAD logo (auto-save). Instructor downloads all 10 `.stl` files silently from **Classroom → Designs** (~2 min).

---

## 3. Bill of Materials (Malaysia / MYR Reference)

| Category | Item | Qty (10 Students) | Est. Cost (MYR) | Notes |
|---|---|---:|---:|---|
| **Filament** | Bambu PLA Basic/Matte — **Blue, Red, Green, Orange** (`~60–80 g` T-1 baseplates + `~40–60 g` live insert tiles + Demo Print) | 4 spools on hand | **RM 15–22** *(consumable share)* | Strictly PLA Basic/Matte (no Silk, Glow, Marble, Wood, PETG). |
| **Keychain Hardware** | Plastic hinged snap clasps / ball chains (`≤ 3.2 mm`) **OR** nickel-free stainless split rings w/ 8 mm jump rings | 12 sets (10 + 2 spares) | **RM 12–20** | Matches `4.5 mm` hole on oblong baseplate. |
| **Optional Lanyard Upgrade** | Colourful paracord loops + chunky pony beads | 10 sets | **RM 15–25** *(optional)* | Fun tactile add-on during `11:40–12:15`! |
| **Snap Battle Kit** *(reusable)* | 2–3× riser blocks, cups, string loops, padded towel catch trays + identical steel washers / 50-sen coins (`< 1.2 kg` max) | 1 demo or 3 squad sets | **RM 35–65** *(one-time)* | Low-energy safe break zone (`2–3 cm` drop). |
| **Adult Tools & Supplies** | 60 cm floor tape, IPA + cloth, flush cutters, marker, **1 tube clear gel superglue (adult backup!)**, pencils, A4 printouts | 1 kit | **RM 25–40** | Glue & cutters are **strictly adult-only**. |
| **Light Snack** *(optional)* | Nut-free Halal plain biscuits + water cups (`10:55` break) | 10 pax | **RM 15–25** | Keep ≥ 2 m away from H2S and laptops. |

---

## 4. Safety & Classroom Rules

- **Printer Safety (H2S):** 220 °C nozzle & 55 °C bed — **adult-only door opening & plate removal**. Toes behind the **60 cm floor tape**, chamber heater **OFF**, door **CLOSED**, filter **ON**, **no laser module** in the classroom.
- **Snap Battle Safety:** Load gentle weights at arm's length, faces above desk level, **2–3 cm padded towel catch tray**, cap total load at `< 1.2 kg`, collect broken PLA shards right after.
- **Gel Glue Safety (Backup Only):** If a single snap fit is loose, the **adult** applies one tiny drop at the front desk — never handed to students.
- **Privacy:** Private Classroom nicknames only; zero-PII **hands-in-a-circle** photo at `12:25`.
