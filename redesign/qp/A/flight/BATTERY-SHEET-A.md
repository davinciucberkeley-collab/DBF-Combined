# Battery sheet: concept A

Pack: RDQ 2,800 mAh 4S 100C, 270 g, 2 flight packs (BOM W01). **Normal LiPo: 4.20 V per cell, 16.8 V at most.** Never use LiHV mode. Do not use the K09-L battery sheet (4.35 V would overcharge these packs).
Status `PROPOSED`; no pack has arrived. One named battery lead: -.

## Connector

Packs come with XT60 and are re-terminated to XT90 (A-P16). **Sockets (female) on the packs; pins (male) on the aircraft and the charge lead**, so no live pins are bare. When the packs arrive, copy the gender half they already carry [1]. Cut and solder one lead at a time, never both.

## On arrival and every charge

- [ ] Arrival: no puffing, dent or lead damage; every cell 3.75 to 3.90 V, spread 0.02 V or less [3].
- [ ] A second person is present at every charge [3].
- [ ] A warm pack (34 C or more) is not charged: leave it bagged until at room temperature [3].
- [ ] Full: cell spread 0.02 V or less. **Quarantine** if over 0.05 V after 1 h rest, or any cell below 3.0 V [3].

## Charge

- [ ] Look first: no puffing, dent, damaged lead or balance plug.
- [ ] In the LiPo bag, on a non-flammable surface, sand within reach, attended, never in a car.
- [ ] Pack between 10 and 45 C [2].
- [ ] ToolkitRC M450 charger (BOM W02), mode **LiPo balance charge**, 4S, balance lead in. Screen shows 4 cells and 4.20 V.
- [ ] Current **2.8 A** (1C of 2,800 mAh, EST; the 50 W charger gives about 2.8 A at 16.8 V, CALC). The pack's own maximum charge rate is "-": read the label and never exceed it.
- [ ] Charge lead: the charger output is XT60. Solder one lead: XT60 (W15) to the third XT90 pigtail with pins (W10). Check the polarity with the multimeter before the first charge.
- [ ] Log pack id, mAh in, cell voltages.

## Store and carry

- [ ] Storage 3.80 to 3.85 V per cell (charger STORAGE mode) if not flying within 48 h.
- [ ] LiPo bag (W03) inside the metal ammo can (W04) **with its rubber gasket removed, so it vents**, room temperature, away from anything that burns.
- [ ] To the field: in the can, in the cabin, not left in a hot closed car. Not inside the aircraft.

## At the field

| Item | Value | Source |
|---|---|---|
| Arm only above | 16.0 V | PAR |
| Low: land | 790 mAh left or 14.4 V | PAR |
| Critical: down now | 420 mAh left or 14.0 V | PAR |
| Full 4S pack (4 cells) | 16.8 V | PAR |

- One full pack per flight. Never re-fly a part-used pack [2].
- Ammo can (**rubber gasket removed, so it vents**) and the opened sand bag (C10) 5 m from the pilot.
- After landing: unplug, check for heat or puffing, bag it, log mAh used.

## Damaged pack, crash or fire

1. Smoke or fire: step back. Do not carry the pack. Cover it with sand. Call 911 if it spreads.
2. Crash: unplug only if safe. A pack that is dented, puffed, hot or smells: into sand or the can outdoors, watch 30 min or more.
3. **Never charge or fly a damaged pack.** Tag it "damaged".
4. Injury or property damage: UCPD 510-642-6760 [3].

## Disposal

Retire a pack that is damaged, puffed or has lost capacity. Discharge to 0 V on a resistive load, bag it, take it to Alameda County household hazardous waste, 800-606-6606. **Call first**: whether they accept LiPo is not confirmed [3].

[1] Audit E3-10 and V4 (`docs/audits/2026-12-22-audit-verification-V4.md`); `../BOM-A.csv` W10. [2] `../REQUIREMENTS-A.md` A-P23. [3] `redesign/team/H3/BATTERY-PROCEDURE.md` sections 3 to 7 (team rules, carried over from the K09-L packs; contacts checked 2026-11-13).
PAR = `../A.param`. BOM = `../BOM-A.csv`.
