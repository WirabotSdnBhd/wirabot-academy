# Duckbert course power architecture — FINAL (2026-11-04)

Canonical doc for the robot power system. Decisions here supersede the original
"flat LiPo 2S 7.4 V ~65×55×10 mm + unspecified 5 V buck" spec in the internal
`bom.csv` / [`../../duckbert/README.md`](../../duckbert/README.md).
Prices are AliExpress search-level snapshots (±20 %, drifts daily).

## Final architecture

**2S 7.4 V RC LiPo pack → SM 2.0 pigtail → 5 A blade fuse → Mini560 5 A buck
(fixed 5.0 V) → 5 V servo rail (+ 1000 µF buffer cap).**
Charging is external: **IMAX B3 balance charger** on the pack's JST-XH
balance lead.

![Wiring diagram — all components](power_wiring.svg)
*Rendered from [`power_wiring.dot`](power_wiring.dot) (graphviz). Re-render after
edits: `dot -Tsvg -o power_wiring.svg power_wiring.dot` (also PNG/PDF variants).*

```
[2S 7.4V LiPo pack]                        [Mini560 buck — FIXED 5.0V variant]
   │ SM 2.0 discharge plug                     IN+ ◄── red ──[5A blade fuse]──◄ pack (+)
   │  (+) red ───────────────────────────────► IN+            IN− ◄── black ──◄ pack (−)
   │  (−) black ─────────────────────────────► IN−            OUT+ ──► 5V rail
   └─ JST-XH 3-pin balance lead ──► IMAX      OUT− ──► GND rail
      B3 charger ONLY (never in-robot)

5V RAIL ──┬────────────────► Shield VCC pads ──► 6× servo header pins (+)
          ├───[1000µF/16V cap]──┐
          └────────────────► SuperMini "5V" pin
                                │
GND RAIL ◄── Mini560 OUT− ──────┴──► Shield GND pads ──► servo header pins (−)
Cap sits across 5V↔GND as close to the servo headers as possible.
All ground common (Mini560 IN− and OUT− are internally common).

[ESP32-C3 SuperMini — plugged into the expansion shield]
   "5V" pin ◄── 5V rail      GND ◄── GND rail      (onboard LDO makes the 3V3)

   SERVO SIGNAL wires — 3-pin headers on the shield (V+ / GND fed by the rails):
      GPIO3 → L hip roll      GPIO4 → L hip pitch    GPIO6 → L knee *
      GPIO0 → R hip roll      GPIO1 → R hip pitch    GPIO2 → R knee
      * GPIO5 skipped on this build (firmware header note; 'P 2 5' comment)
      ⚠ servo V+ comes from the 5V rail — NEVER the board's 3V3 pin

   GY-521 MPU-6050 (addr 0x68) — hardware I2C bus:
      VCC → 3V3    GND → GND    SDA → GPIO8    SCL → GPIO9
      (module pull-ups double as C3 strapping-pin pull-ups — per firmware note)

   OLED 1.3" SH1106, 4-pin (addr 0x3C) — its OWN two pins, bit-banged,
   NOT shared with the IMU bus (firmware: "the face gets its own two pins"):
      VCC → 3V3    GND → GND    SDA → GPIO10   SCL → GPIO7
```

## Why this architecture (decision log)

- **Get-up is a stall event.** Duckbert falls constantly; rising needs 3–4
  servos near-stall ≈ 2.5–3.5 A spikes, all-6 stall ≈ 5–6 A at 5 V, plus
  Wi-Fi TX bursts.
- **IP5328P power-bank boards rejected:** hard 3.1 A OCP trips exactly on
  those spikes; stock boards are 1S-only (cannot take a 2S pack).
- **1S + boost (TPS61088, 10 A switch) viable but second-best:** needs a
  high-drain unprotected cell (cheap-pack PCM strips limit 2–5 A and re-create
  the same trip), boost stress peaks at end-of-charge, and high-drain 18650
  cells (⌀18 mm) do not fit the flat chassis.
- **2S + buck wins:** at a 4 A/5 V spike the buck draws only ~2.7 A from the
  pack (≈2 C for 1500 mAh, ≈3.5 C for 800 mAh — trivial for 20–30 C RC
  packs); regulation holds until 6 V; Mini560 is RM4.
- **Pack placement: main compartment, not the cassette.** Cassette cavity
  measured from `15_battery_cassette.stl` is 65.8 × 55.8 × 11.2 mm — only the
  flat 903462 format fits it. Dropping the cassette constraint frees the pack
  choice; mount in the free floor strip in front of the servo shield
  (see youtubeArchive images 133931/134027), strap flat, low and centred.
- **800 mAh vs 1500 mAh:** same electronics. 800 mAh ≈ 28–32 min continuous
  walking and ~45–55 g (lighter = easier walking); 1500 mAh ≈ 55–60 min and
  ~85–95 g. Pick per lesson rhythm; both use identical wiring.

**Why these numbers.** Six simultaneously stalled SG90s can pull **5–6 A peak**,
but normal walking draws only **0.6–0.9 A**, and the get-up spikes
(**2.5–3.5 A**) last **under 250 ms**. That is comfortably inside the Mini560's
**5 A** rating — the **1000 µF** reservoir capacitor covers the short transient —
*provided* students stop the robot promptly if it falls into a stalled pose and
all six servos start pushing against the floor. That is why the safety briefing
and the hot/stalled-servo rule matter electrically, not just mechanically.

## Parts list (per robot) — AliExpress, verified search-level 2026-11-04

| Part | Spec / ordering note | Link | Price (RM) |
|---|---|---|---|
| Battery, 2S 7.4 V 800 mAh 20–30 C | WLtoys K969/K989-class; SM 2.0 + JST-XH leads; **pack-only variant, skip bundled trickle charger**; confirm balance lead in listing photos | [item 1005005257375104](https://www.aliexpress.com/item/1005005257375104.html) | 4.59 promo, ~13–18 steady |
| alt battery | same, other seller | [item 1005005250255706](https://www.aliexpress.com/item/1005005250255706.html) | 9.69 |
| alt battery (fits cassette too) | 903462 flat 1500 mAh, 9×34×62 mm | [item 1005011530386348](https://www.aliexpress.com/item/1005011530386348.html) | 19.16 |
| Buck | **Mini560 5 A, FIXED 5.0 V output variant**, 6–36 V in | [item 1005008093473790](https://www.aliexpress.com/item/1005008093473790.html) · 5-pk: [item 1005006537133858](https://www.aliexpress.com/item/1005006537133858.html) | 4.19 · 13.39/5 |
| SM 2.0 2-pin pigtail pair | female side mates pack plug; solder to Mini560 input | [item 4001293346544](https://www.aliexpress.com/item/4001293346544.html) | 3.06/5 pr |
| Inline blade fuse holder | ATO/ATC 18 AWG, fits 5 A fuse | [item 1005008990065938](https://www.aliexpress.com/item/1005008990065938.html) | 4.32 |
| Spare 5 A fuses | mini blade, 100-pc class stock | [item 1005009594581063](https://www.aliexpress.com/item/1005009594581063.html) | 4.59 |
| Buffer cap | 1000 µF/16 V low-ESR electrolytic, 10-pc | [item 1005006778860282](https://www.aliexpress.com/item/1005006778860282.html) · NCC KY: [item 32859315997](https://www.aliexpress.com/item/32859315997.html) | 3.37 · 4.59 |

**Per class:** IMAX B3 2S/3S balance charger — [item 1005006860976209](https://www.aliexpress.com/item/1005006860976209.html)
(promo RM4.59, steady ~15–25; 3K+ sold, 4.9★). Faster alt: E3 30 W
[item 1005011743722514](https://www.aliexpress.com/item/1005011743722514.html) RM25.72.
Buy 2 per class (one spare).

**Per-robot total ≈ RM16–28** (+ ~RM5 charger amortised).

## Charging procedure

1. Robot off. Unplug the SM 2.0 discharge plug.
2. Plug the JST-XH 3-pin balance lead into the B3; select LiPo/BALANCE.
3. **Never charge unattended.** Stay within sight, charge on a non-flammable surface (or inside a LiPo-safe bag) away from student tables.
4. Stop using any swollen, punctured, or hot pack immediately
   (see [`lesson-plan.md`](../lesson-plan.md) §6 LiPo safety row).
5. A 800 mAh pack charges in ~30–60 min on a B3 (10 W).

Do **not** use the bundled 8.4 V trickle chargers for fleet charging: they
cannot see individual cells (no balancing), which overcharges the weaker
cell over cycles. Acceptable occasionally; not for weekly class use.

## Wiring cautions

- Mini560 has **no reverse-polarity protection** — check + / − twice before
  first power-up; the 5 A fuse (slow-blow/automotive blade) is thermal and
  passes 1–2 s get-up spikes; it opens on real faults (jam/short).
- Cap voltage rating: 16 V on the 5 V rail (derating), minimum 10 V if placed
  on the battery input side (8.4 V max there).
- Keep battery→buck leads short, ≥20 AWG.
- **Pack C-rating:** the real pack is 25 C — a 20 A ceiling at 800 mAh, so the
  ~4 A get-up bursts are a non-issue. (The 5 C pack seen in testing sags during
  get-ups; fine for bench checks, not for class runs.)

## Traceability (superseded decisions)

- Original repo spec: "flat LiPo 2S 7.4 V ~65×55×10 mm" + unspecified buck —
  cassette cavity measured 65.8 × 55.8 × 11.2 mm (`15_battery_cassette.stl`).
- 2026-10-30: 2S inferred (buck ⇒ >5 V input); Cytron 5 V 2.5 A RM16.90 was
  the interim buck recommendation — **superseded** (2.5 A < get-up spikes).
- 2026-11-03/04: IP5328P (1S) and TPS61088 (1S boost) evaluated — see decision
  log. Final: 2S + Mini560, main-compartment mount, B3 balance charging.
