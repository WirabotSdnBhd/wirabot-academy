# Safety Briefing & Crash Kit

**Duckbert 4-hour course · deliver before Topic 2 · print for the robot table**

> The robots are small, the servos are strong, and the battery stores real energy.
> Five rules, three minutes, then the robots come out.

---

## 3-minute student safety briefing

Deliver this **at the start of Topic 2, before handing out any robot**. Have students
stand behind the mat, not around it.

### Rule 1 · Power OFF when passing by hand

A live servo can **pinch** or **strip its gears** if someone forces a joint. Flip the
**power switch** (the KCD11 rocker) **off** and wait for the **little face screen**
(the OLED) to go dark before the robot leaves the mat or changes hands. Never grab a
walking robot by a leg — call **Stop** first.

### Rule 2 · Fingers clear of hip & knee linkages

While the robot is awake or walking, keep fingers **out of the hip and knee mechanisms**.
The linkages close like scissors. If you need to pick him up, scoop the body from
underneath, not the legs.

### Rule 3 · Hot / stalled servo rule

If Duckbert falls, or a leg is jammed and you hear a **buzz**, hit **Stop immediately**.
A stalled servo pulls maximum current and gets hot fast. Then:

1. **Stop** the run (click the **Stop** button on screen, or have the instructor send `s` over USB).
2. **2-finger touch check** the servo cases — warm is normal, *hot* is not.
3. Give the robot a **2-minute cooldown** between group runs before the next attempt.

### Rule 4 · Mat on the floor, never on a table

Run only on the **foam mat on the floor**, with at least **2 × 1 m** of clear space.
Never on a table — a fall from table height breaks horns, brackets and toes.

- **Spotters kneel at the mat edges with hands back.** Let the foam catch the fall.
- **Do not grab moving legs.** Grabbing is how fingers get pinched and gears strip.
- Keep bags, chairs and cables outside the landing zone.

### Rule 5 · LiPo battery rule — instructor only

Students **never** unplug, puncture, crush, or charge the **2S LiPo** pack. Battery swaps,
charging and disposal are **instructor-only**. If a pack looks swollen, torn or smells
sweet, stop and tell the instructor — do not touch it.

> **Say it once, ask for a thumbs-up:** *"Power off to pass. Fingers out of the legs.
> Buzz means stop. Mat on the floor. Battery is instructor-only."*

---

## Instructor LiPo & hardware protocol

### Charging (IMAX B3 balance charger)

1. **Inspect first.** No swelling, punctures, crushed corners, torn shrink-wrap or sweet
   smell. A damaged pack is retired, not charged.
2. **Cool before charging.** Let a pack rest **20 minutes** after a run; never charge a hot
   pack. Do not charge below 0 °C.
3. **Balance lead only.** Plug the pack's **JST-XH 3-pin balance lead** into the B3; select
   **LiPo / BALANCE**. Never charge through the JST-RCY discharge leads.
4. **Bag and surface.** Charge inside a **LiPo-safe bag** on a non-flammable surface, away
   from student tables, paper and curtains.
5. **Never charge unattended.** Stay within sight and arm's reach. One pack per charger;
   no parallel charging; no daisy-chained extension leads.
6. **Stop at full.** Remove the pack when the charger finishes. Do not leave it connected
   as a "storage" solution.

### Voltage checker — the two numbers that matter

| Reading | Action |
| ------- | ------ |
| **3.6 V/cell** under load (≈ 7.2 V pack) | **Swap the pack.** Do not run below this; deep discharge damages it. |
| **3.8 V/cell** (≈ 7.6 V pack) | **Storage voltage** for packs going back in the box. |
| **4.2 V/cell** (≈ 8.4 V pack) | Full — remove from charger. |
| Any cell **> 0.1 V different** from its neighbour | Balance/re-check; retire the pack if it persists. |

Use a **cell voltage checker/alarm** at every swap. A pack that sags hard during get-up is
a bench pack, not a class pack.

### Hardware protocol

- **Power off before every hand-off**; wait for the OLED to go dark.
- **Do not force joints.** If a leg will not move freely with power off, find the jam —
  forcing it strips the SG90's plastic gears.
- **After every fall:** check horns, shins, feet, hip brackets and screws before the next
  run. Replace a cracked shin or foot rather than gluing it mid-class.
- **2-minute cooldown** between group runs, especially after a stalled fall.
- **One USB cable, one program per port.** Unplug USB before battery-powered walking.
- **Keep the mat clear** and the battery charging station on a separate, non-flammable
  table behind the instructor.

### If a pack vents or catches fire

Do not breathe the smoke. Clear students away, knock the pack off the surface with a
non-conductive tool if it is safe, smother with a fire blanket or dry sand, and call for
help. A LiPo fire is a metal fire — water may not extinguish it. When in doubt, evacuate
and call emergency services.

---

## Crash kit checklist

Keep this box at the instructor table. Tick each item before class and restock after.

### 3D-printed spares (PLA)

- [ ] **2 × PLA shins**
- [ ] **2 × PLA feet**
- [ ] **1 × PLA hip bracket**
- [ ] 1 × spare body/frame part (optional, for the "big fall" day)

### Servos and fasteners

- [ ] **3 × SG90 servos + horns** (round and cross horns, assorted arms)
- [ ] **M2 / M2.5 screw assortment** (self-tapping + nuts), ~30 screws
- [ ] Spare servo screws and rubber grommets
- [ ] Zip ties / small cable ties

### Tools

- [ ] **Hex driver** (2 mm / 2.5 mm)
- [ ] **Small Phillips screwdriver**
- [ ] **Flush cutters**
- [ ] **Electrical tape**
- [ ] Tweezers or needle-nose pliers
- [ ] Multimeter (continuity + DC volts)
- [ ] USB-C data cable

### Power and safety

- [ ] **LiPo-safe charging bag**
- [ ] **Cell voltage checker** (2S–6S)
- [ ] Spare **2S 7.4 V 650–850 mAh** pack (charged, storage-checked)
- [ ] Spare **5 A blade fuse** + inline holder
- [ ] Foam mat, 2 × 1 m minimum
- [ ] Fire blanket or dry sand (charging station)
- [ ] Paper towels and a small rigid tray for an isolated damaged pack

### Quick diagnosis

| Symptom | Likely cause | Fix |
| ------- | ------------ | --- |
| One leg limp / buzzing | horn loose, servo stripped, connector off | power off, reseat horn/connector, swap servo |
| Lists or circles | horn half a tooth off / roll trim | run the 5-step calibration pass |
| Random resets when walking | pack sagging or shared 5 V rail | swap pack; check `3.6 V/cell` rule |
| Gets hot in one spot | stalled servo / jammed linkage | stop, cool 2 min, find and clear the jam |
| Cracked shin/foot after fall | impact | replace from the printed spares; do not glue mid-class |

> Full expected simulation numbers and the serial finale procedure:
> [`instructor-reference-and-serial-card.md`](instructor-reference-and-serial-card.md).
> Power architecture and charging context: [`../power/power.md`](../power/power.md).
