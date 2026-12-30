<p align="left">
  <img src="../assets/branding/wirabot-academy-logo.png" alt="WiraBot Academy Logo" width="104" />
</p>

# 03 — Bambu Lab H2S + AMS 2 Pro Printing Playbook

**Machine:** 1× Bambu Lab H2S (`340 × 320 mm` textured PEI plate, `0.4 mm` nozzle)
**Material System:** 1× AMS 2 Pro loaded with **Bambu PLA Basic or Matte ONLY**
**Safety Lock:** Chamber heater **OFF** · Front door **CLOSED** · Filtration **ON** · **Class 4 Laser Module BANNED**

---

## 1. AMS 2 Pro Filament Slot Map (Do Not Change)

| AMS Slot | Colour | Filament Type | Primary Role |
|---:|---|---|---|
| **Slot 1** | **Blue** | Bambu PLA Basic / Matte | T-1 baseplates (4 pcs) · Demo Print · Live tile slab option |
| **Slot 2** | **Red** | Bambu PLA Basic / Matte | T-1 baseplates (4 pcs) · Spare / exhibit colour |
| **Slot 3** | **Green** | Bambu PLA Basic / Matte | T-1 baseplates (4 pcs) · Optional 3rd-colour raised accent (10–12 track) |
| **Slot 4** | **Orange** | Bambu PLA Basic / Matte | T-1 baseplates (4 pcs) · Default raised Name + Icon colour |

*Est. filament per workshop (excl. reusable props):* ~60–80 g (T-1 baseplates) + ~40–60 g (live insert tiles + Demo Print) = **~100–140 g PLA (~RM 15–22)**.

---

## 2. Two-Part Snap-Together Bag Tag — Interface Spec *(Baseplate CAD TBD)*

> **Status:** Per user direction, final CAD geometry for the **oblong baseplate** and **matched insert tile** will be designed & tolerance-tested separately. Use the interface contract below when designing them so everything plugs cleanly into this playbook.

| Part | Target Rough Spec | Fit & Print Notes |
|---|---|---|
| **Part 1 — Oblong Baseplate** *(Pre-printed T-1 day!)* | `~60–70 × 26–30 × 4.5–5.5 mm`, rounded oblong silhouette, `4.5 mm` keyring bore, **recessed snap-in pocket** (`~1.8–2.2 mm` deep, subtle chamfer / friction lip) | Print **1 fit coupon first**! Tune pocket clearance around **`0.20–0.30 mm` per side** so kids can press firmly with thumbs for a crisp *CLICK!* without tools. Batch **14–16 pcs** across Blue, Red, Green, Orange (10 + spares) the day before class. |
| **Part 2 — Custom Insert Tile** *(Live-printed in class!)* | **`[POCKET_W] × [POCKET_H] × 1.8–2.0 mm`** outer slab + raised Name & Icon artwork **`+1.8–2.4 mm`** (sunk `0.4 mm` into slab to fuse) + optional 10–12 accent tier `+1.6–2.0 mm` | **Fixed outer X–Y footprint** so every kid's tile clicks into any baseplate! Keep font bold & chunky (TinkerCAD **`Sans` / `Sans Mono`**, `Bevel = 0.25` when possible). |

---

## 3. Global H2S Baseline Profile

Start from **`0.20mm Standard @BBL H2S`** + **`Bambu PLA Basic`** (or Matte):

- **Layer height / First layer:** `0.20 mm` / `0.20 mm` (clean integer colour-swap layers!)
- **Wall generator:** **Arachne** (preserves letter strokes cleanly!)
- **Wall loops:** `3` walls (or `2` walls for Fast-Slice Valve)
- **Top / Bottom shells:** `4` top / `3` bottom · **Infill:** `12–15%` Gyroid
- **Supports:** **OFF** · **Bed / Nozzle:** `55 °C` / `220 °C` · **Chamber Heater:** **OFF**
- **Colour sequence:** **`By layer`** (GLOBAL swaps — only 1–2 swaps per entire plate!)
- **Prime Tower:** **ON** (`35 mm`, `25 mm³`) · **Flush multiplier:** `0.85`
- **Auto-Calibration:** Run **once at `09:00` prep**; disable per-plate full recalibration before the `11:10` live plate to save ~5 min.

---

## 4. Live Workshop Slicing Recipes (`09:30–12:30`)

### Recipe 0 — Tiny Demo Print (`09:38–09:50`)
- **Filament:** Slot 1 (**Blue**), single colour.
- **Model:** H2S Speed Benchy (or a small flat WiraBot coin).
- **Target Time:** **10–12 min** + cools naturally during Act 2 (`09:50–10:02`). Store directly on H2S internal memory before class!

### Recipe 1 — Live Plate: 10 Custom Name + Icon Insert Tiles (`11:10–11:36`)
- **Input:** 10× `<Name>.stl` pulled from TinkerCAD Classroom dashboard.
- **Break Check (`10:55–11:05`):** In Bambu Studio Front View, verify every tile rests flat at `Z = 0`, outer slab matches `[POCKET_W] × [POCKET_H]` and shared slab thickness (e.g., `2.0 mm`), no floating icons, and no razor-thin strokes.
- **Layout:** `2 rows × 5 columns`, `≥ 12 mm` spacing. **Brim:** **NONE** (flat slab sticks cleanly to IPA-wiped textured PEI).
- **Recommended 2-Colour Swap Plan** *(example for `2.0 mm` slab; adjust exact layer index once final slab height is locked)*:
  - Layers `1–10` (`0.00–2.00 mm`): **Slot 1 — Blue** *(or contrasting neutral slab)*
  - **Layer 11 (`z = 2.00 mm`)**: **Slot 4 — Orange** *(raised Name + Icons!)*
  - *Optional Track B 3rd-colour tier (`≥ 4.4 mm`, Layer 23+):* **Slot 3 — Green**
- **Est. Print Time:** **~18–26 min** (2-colour) → finishes **`~11:30–11:36`**, cools to `< 35 °C` by **`11:42`**!
- **Note on Colour Clash:** If a kid picked a **Blue** baseplate *and* the slab is Blue, the **bright Orange raised letters & icons** still pop boldly — or pick **Orange** slab / **Green** letters! *(Any high-contrast pairing works great.)*

### Fast-Slice Safety Valves (If Needed at `11:03`)
| Valve | Changes | Est. Time |
|---|---|---|
| **Tier 1 (2-Colour Fast)** | `2` walls · `10%` Gyroid · Flush `0.70` · Keep `0.20 mm` layers | **~16–22 min** |
| **Tier 2 (1-Colour Super Fast)** | Skip colour swap entirely — print all 10 tiles in 1 crisp high-contrast colour (e.g., **Orange**) | **~14–18 min** |
| **Tier 3 (`0.24 mm` Draft)** | Layer height `0.24 mm` (`First: 0.20 mm`), check exact swap layer in Preview | **~13–17 min** |

---

## 5. Pre-Workshop Reusable Props (Print Once, Reuse Every Cohort)

### A. Funny Fail Mystery Exhibits (Core 4 Used in Act 1 & Act 5a)
Label undersides with permanent marker (**`A`**, **`E`**, **`C`**, **`D`**). Keep 1 backup set in drawer.

| Exhibit | STL File | Slicing Trick (Deliberate Fail) | What Kids Feel/See |
|---|---|---|---|
| **A — Spaghetti Cliff** *(Act 1 + 5a)* | `fail_A_overhang_fin.stl` | `0.20 mm`, **Supports OFF**, Orange PLA | Droopy spaghetti loops under 70° ledge + bendy `0.5 mm` fin |
| **E — Floating Ghost** *(Act 1 + 5a)* | `fail_E_floating_bridge.stl` | `0.20 mm`, **Supports OFF**, **Slow bridges OFF**, Blue PLA | Loose tangled strands hanging underneath hovering plate |
| **C — Leaning Tower** *(Act 5a)* | `fail_C_tall_needle.stl` | `0.20 mm`, **Brim NONE**, Red PLA *(stop as soon as it leans!)* | Tiny `4 × 4 mm` base leans crooked / pops loose |
| **D — Muddy Colour Bleed** *(Act 5a bonus)* | `charm_flower_example.stl` | Red→Green L23, **Prime Tower OFF**, **Flush `20 mm³` (`0.15×`)** | Murky brown-red smudge on bottom green flower layers |

*(Optional extra props already in `assets/stl/`: `fail_B_thin_wall.stl` wobbly 0.4 mm wall & `fail_F_stringing_tiny_text.stl` cobweb stringing/vanishing micro bars — fun bonus curiosities on the front desk!)*

### B. Snap Battle Props (Used in Act 5b)
Print all test pieces in **one identical PLA colour** so kids can't guess by colour!
- **Main Event (Pancake Rule):** `strength_layer_tab.stl` (`70 × 6 × 1.4 mm`, `100%` Rectilinear infill)
  - **B1 ("Flat"):** printed flat on bed → holds ~850–1,050 g (~3× stronger!)
  - **B2 ("Upright"):** printed standing upright (`8 mm` brim, `50 mm/s`) → snaps cleanly at ~250–380 g!

---

## 6. Live Failure & Plan C Recovery

- **Single Tile Detaches Mid-Plate:** Tap **Skip Object** on H2S → reprint that 1 tile solo right at `11:48` (**~5–6 min** total!).
- **Whole Plate Lift (L1–3):** Cancel early, wipe PEI with IPA, restart with `Tier 1` or `Tier 2` — still finishes well before `12:00`!
- **Loose Snap Fit:** Adult station applies **1 tiny dot of clear gel superglue** inside the baseplate pocket corners.
- **Wi-Fi Drop:** Export `.gcode.3mf` onto FAT32 **USB / microSD** taped to the slicer laptop.
- **Printer Fault (Plan C):** Run full workshop (baseplates, CAD, Funny Fails, Snap Battle, Show & Tell), hand out spare tiles temporarily at `12:30`, and print/deliver custom tiles from saved Classroom STLs within 3–5 days.
