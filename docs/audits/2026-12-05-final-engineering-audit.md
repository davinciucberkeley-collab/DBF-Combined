# T-131e Final engineering audit, concept A (O4b) at D-274, 2026-12-05

Fresh reviewer (Opus), branch `redesign/v1` at 03dccaaf plus the working tree. Three files were modified in the tree and not opened:
docs/session-log.md, docs/task-ledger.md and docs/audits/2026-12-05-hangar-reimport.md. The brief is AM-111 s4 and s14.
Criteria follow the LOCAL.md mapping of `standards/`: the CLAUDE.md hard constraints and working rules, `redesign/qp/A/REQUIREMENTS-A.md` (A-ids)
and `docs/reference/REVIEW-STYLE.md`. This repo has no `standards/` folder, no `review-scorecard.md` and no `plans/agent-log.jsonl`.
Not run, per brief: refresh.py, 3-D gates, FE, SITL and renders. Their latest outputs were read instead.

**Verdict.** The proof chain is internally consistent. run_all fails 0, and every thin-margin claim recomputes from its inputs:
29.79 m/s2 and GM 2.06 come back exactly from `T133_data/p3.json`, and 1.934 kg, 17.99 m/s, 214.9 s and 27.75 mm all recompute.
The status documents say plainly that the margins are thin and rest on estimates. Ten of the 18 findings of the 2026-12-04 audit
are fixed, M1 and M7 are fixed with residues, and M5 and M6 are carried. Two minors, m5 and m6, were not re-checked, and m7 is still open.
But D-274 has left the **FC soft mount unbuildable as written**. The build guide bonds the silicone pads with foam-safe CA only.
No silicone-capable adhesive or primer is in the BOM, and the bond is the only thing that holds the FC carrier (critical).
The next step tells the builder to screw the FC "into the boss nuts", which is the hard-mount stack, and that would short the isolator (major).
The motor-cup mass and the cup FEA use different print bases. A solid print would add 15 g predicted, and 15 g flips 1.3 Vs (major).
The stall claim passes by 1.5 g of predicted mass. The vibration gain margin of 2.06 omits a notch that is enabled in A.param.
And the governing vibration case sits on the lower edge of the analysed rpm sweep. **Verdict:** concept A is consistent and
honestly labelled as an analysis. It is **not ready to build the avionics mount**, and the cup print basis must be settled before parts are printed.

## Validators (run 2026-12-05)

```
python -I redesign/qp/A/proofs/run_all.py
  concept-a: 4 claims files, 599 nodes, 1291 edges
  status: UNVERIFIED 255, PROPOSED 20, CHECKED 324, VERIFIED 0; fails 0
  warning x4: CL-A-HORN-RIB-COUPON, -HORN-STALL-STEP, -ELEVON-TORSION-COUPON, -HORN-STALL-BENCH: value '-', not judged
  OK: every stored number re-computes
  CL-A-VIB-FC 29.79 m/s2 (+1 %), VIB-GM 2.06 (+3 %), VIB-GM-SHIFT 2.13, LANDING-STROKE 19.96 mm (+0 %), STALL-PRED 17.99 m/s (+0 %),
  CRUISE-AVAIL 215 s vs CRUISE-NEED 201.6 s (+7 %), PITCH-USE 0.55 (+8 %), MASS-GATE-ROOM 1.934 kg, WINDOW-MASS 1.971 kg,
  CG-TRIM-AFT 27.75 mm, COST-TOTAL 1983 USD (+1 %), ROLL-141 62.4 deg/s, ROLL-GATE 1.5 s, SCHED-SLACK 2 d, ASSY-STEPS 77, ASSY-PARTS 134
python -I redesign/qp/A/bom_a.py
  Goods 1,411.45 | Tax 144.67 | Shipping (EST) 73.83 | FAA 5.00 | Spend 1,634.95 | Crash reserve 348.47 | Total 1,983.42 | Margin 16.58
  Unverified goods (U + EST): 283.83 (20 % of goods); lines 18 of 57; +30 %: total 2,094.33, margin -94.33; G7 FAIL
  Subsystem caps sum 2005; room left to $2,000: -5
python -I tools/ledger_audit.py
  126 requirements, 134 tasks, {VERIFIED COMPLETE 108, BLOCKED 9, EXPLICITLY DEFERRED 5, NOT STARTED 1, READY FOR REVIEW 4, IN PROGRESS 7}; 0 errors
```
Gate outputs were read, not run. `cad/out/REPORT.md` (2026-12-05): PASS, 623 bodies / 134 parts, 0 wire ends.
`cad/out/ASSEMBLY.md:3`: 77 steps, 134 of 134 placed, 0 blocked. `mechanism/out/T134_data/refresh_t134.log`: gates re-run after T-134;
"still stale: status, bibliography, explorer"; film, sims and replays were not run.

---

## 1. Closure of the 2026-12-04 audit (2 critical, 9 major, 7 minor)

| ID | Status | Evidence (file:line) | Owner / what closes it |
|---|---|---|---|
| C1 vibration not at the flying pack position | **Fixed** | T-123a re-ran the vibration at the real pack stops: 66.34 m/s2 at the aft stop, FAIL (`T123_vib_flying.md`). D-274 fixes it: worst 29.79 over 72 cases x both stops (`CHANGE-LOG.md:985`; recomputed in s2). TP-10b step 1 is now at the flying position (`TEST-PLAN-O4B.md:304`) | Physical confirmation: TP-10b 7b and first-tether VIBE (open; see N-M5, N-M6) |
| C2 tube cut list on wrong stock | **Fixed** | `BUILD-GUIDE-A.md:59-66`: arms R16 10x8, doublers R08 12x10, ribs R15 25x23, struts R10 8x6; :195, :201 give 25.0 g each / 50.0 g | - |
| M1 no forward flying-CG limit | **Fixed, residue** | A-P4 26 mm EST (`REQUIREMENTS-A.md:28`); `TEST-PLAN-O4B.md:355`; guide `:2720` says "at or aft of about 26 mm" but in the same line still has "1.918 kg ... predicted CG 26.87 mm" (n2) | SITL point at 26 mm (not run); balance check at the weigh-in |
| M2 landing claim from an older run | **Fixed** | `gen_params_a.py:249` now 19.96 mm, worst corner at the flying CG; the forward-stop FAIL is stated | TP-3 |
| M3 roll claims on superseded settings | **Fixed** | run_all: ROLL-141 62.4 deg/s vs 44.8, ROLL-GATE 1.5 s vs 1.7 (D-255 basis). The D-274 SITL gave 65.5 deg/s / 1.37 s; the claims keep the worse record (CHANGE-LOG D-274) | - |
| M4 schedule on a superseded plan | **Fixed** | run_all SCHED-SLACK / F01 2 d | - |
| M5 budget margin $2.35 | **Carried** | Margin is now $16.58, but G7 still FAILS (+30 %: -$94.33). There are still 18 unverified lines. The new S1 line is again priced from a search snippet, page 403 (`BOM-A.csv:58`). Ledger T-123 OPEN "M5 unverified prices (4 of 19 read)" | Conductor, price read-back before Order 1 (T-093); see N-M7 |
| M6 stall margin in turns (AIRSPEED_MIN 17, bank 45) | **Carried, no test bound** | `A.param:173` AIRSPEED_MIN 17 and `:181` ROLL_LIMIT_DEG 45 are unchanged. T-123 OPEN "M6 bank / AIRSPEED_MIN decision (Dillon)" | Dillon decision; TP-11 CLmax. See N-M3 |
| M7 status pages out of date | **Fixed, residue** | CLAUDE.md:33-41 and README.md:13-28, :152-161 are at D-274. **CLAUDE.md:38 says "cruise 218 s"; run_all says 215 s** (n1). The Explorer is being regenerated by another agent and was not audited here | Conductor |
| M8 claim text contradicts results | **Fixed** | `claims_a1_flight.py:298` "PASSES on the estimate" | - |
| M9 vibration margin on EST pads | **Fixed (plan); risk remains** | TP-10b 7b band and damping lines (`TEST-PLAN-O4B.md:311`) | TP-10b 7b; see N-M6 |
| m1 REQUIREMENTS-A stale | **Fixed** (spot-checked) | A-P17 bracket note 115 Hz (`REQUIREMENTS-A.md:55`); A-P13 flutter note (`:46`); A-P4 (`:28`) | - |
| m2 ASSY-STEPS counted 60 | **Fixed** | run_all ASSY-STEPS 77 | - |
| m3 sim inputs at older bases | **Fixed** (per T123c_report.md; landing and pitch spot-checked, `gen_params_a.py:189, :249`) | - | - |
| m4 records (28.15 mm etc.) | **Fixed** | `gen_params_a.py:189` carries the correction note | - |
| m5 Explorer 136 parts | Not re-checked | Explorer being regenerated | Conductor |
| m6 cards / vacuous MASS-PRED | Not re-checked | MASS-PRED still +90 % margin (run_all) | - |
| m7 bibliography stale | **Open** | `refresh_t134.log` final line "still stale: status, bibliography, explorer" | Conductor, `refresh.py --only bibliography` |

## 2. Thin margins, recomputed from inputs

The recomputations use `params-A.json`, `sitl/cad_mass.json` and `T133_data/p3.json`. "Flip" is the smallest single input change that turns the claim to FAIL.

| Claim | Recomputed | Limit: sound and sourced? | EST or measured | Single input that flips it | Sensitivity stated where a reader sees it? |
|---|---|---|---|---|---|
| FC vibration CL-A-VIB-FC | **29.794 m/s2**, the max over all 288 records x cfg rows x {sweep, window} x {0.5 %, 1 %} in p3.json. Governing record: D30b, fly stop, zeta 0.14, f x1.1, "nominal/al6061", kind hi, at **6,025 rpm**. 6 of 72 cases are above 25.5 (p3_table.txt). Matches. | 30 m/s2 (A-P10 (b), D-185 / BOARD QP-3). This is the ArduPilot VIBE guidance level, but the model output is a forced-response amplitude at 0.5 % structural damping, not a VIBE statistic. The equivalence is assumed, not shown. | EST: pad modulus (Gent 1.142 vs BS 903 0.731 MPa), zeta, imbalance 1.0 g mm | Mount frequency about 1 % above the x1.1 row: at zeta 0.14 the sweep goes 20.81 / 25.00 / 29.79 for x0.9 / 1.0 / 1.1, about +0.48 m/s2 per +1 %. Damping above 0.14 also flips it. **The worst case sits at the first rpm point of the sweep**, so lower rpm is unbounded (N-M5) | Partly. CLAUDE.md:35 and README:24 say "thin" and "EST". The 1 % frequency sensitivity and the sweep-edge location are not stated |
| Gain margin CL-A-VIB-GM | **2.0624**: roll, x1.0 shift, D30 fly, zeta 0.14, f x0.9, "lower/petg", kind hi. Matches 2.06 | 2.0 (A-P10 (c)). A conventional 6 dB margin, sourced to D-191 | EST, model `sitl/fu_cage.py` | An unmodelled enabled filter (INS_HNTCH, N-M4), or f below x0.9 | No. The INS_HNTCH omission is stated only in an A.param comment (`:229`) and the CHANGE-LOG "Open" text |
| Landing stroke | 19.96 mm (stored D272 run, worst corner Fp 37.5 N / zeta 0.02; `gen_params_a.py:249`). Not re-run (sim) | 20 mm stroke available (A-P13 geometry). Sound | EST: foam plateau and zeta unmeasured (TP-3) | Damping below 0.02, CG forward (20.07 mm at 23.12 mm), or mass up. **A solid cup print (+15 g, N-M2) probably also flips it** | Yes for CG and zeta (TEST-PLAN M-4 list, CLAUDE.md:37). Mass sensitivity not stated |
| 1.3 Vs | 1.3 sqrt(2 x 1.93385 x 9.807 / (1.20 x 0.22 x 0.75)) = **17.993 m/s** | 18 m/s cruise (A-P6). This is a self-chosen cruise speed (D-255), not a physical limit. **AIRSPEED_MIN 17 (A.param:173) lets the aircraft fly below the 1.3 Vs the rule protects** (M6) | EST: CLmax 0.75 (VLM 0.96-1.02, D-266) | **+1.5 g predicted mass (+1.3 g CAD basic)**, or CLmax 0.7494 | No. CLAUDE.md:38 and A-P6 give "17.99 vs 18" but not that about 1.5 g flips it (N-M3) |
| Cruise time | Usable 29.837 Wh; hover 304.08 W x 161.7 s = 13.659 Wh; Etr 2.616 Wh; Ecl 0.409 Wh; Pc 180.4 x (1.93385 / 1.37)^0.58 = 220.3 W; **(29.837 - 16.684) / 220.3 x 3600 = 214.9 s** | 201.6 s from the 300 m lap geometry (A-D2). Sound | EST: eta_p, hover power, usable fraction 0.9 x 0.8 | Hover power +6.0 %, or cruise power +6.6 %, or usable energy -2.7 % (0.81 Wh) | Hover +6 % is in the 12-04 audit and the TEST-PLAN M-1 list. **CLAUDE.md:38 says 218 s** (n1) |
| Pitch use | 0.55 stored, the worst of five D-274 SITL runs (`gen_params_a.py:189`). Not re-run | 0.60 of the 15 deg basis (D-245). Sourced | SITL, one sample per case; repeat scatter about 0.03 | CG forward to about 25.8 mm (interpolated, A-P4), or NP aft of 47 mm | Yes, A-P4 and TEST-PLAN:355. The 0.05 margin is under 2x the scatter; the note says so |
| BOM margin | 1,411.45 x 1.1025 + 73.83 + 5.00 + 348.47 = **1,983.42**, margin 16.58 | $2,000 hard constraint (CLAUDE.md). Sound | 18 lines U / EST ($283.83) | **+5.3 % on the 18 unverified lines** (16.58 / (283.83 x 1.1025)), or any unbudgeted item such as the pad adhesive / primer (N-C1) | The +30 % case is stated (README, A-U1). The 5.3 % flip is not |
| Mass | 1.68857 x 1.1174 + 0.032 x 1.47 = **1.9338 kg** | 1.971 kg flyable mass (CL-A-WINDOW-MASS), from the window formula. Sound. The overrun term is still tied to the retired 1.47 kg gate (n10) | EST: growth 1.1174 and overrun UNVERIFIED | +33 g CAD basic flips the window. Stall flips first, at +1.3 g | Window mass is stated. That stall governs mass long before 1.971 kg is not stated |
| CG at the aft stop | 23.11 + 270 x 29 / 1,688.57 = **27.75 mm**. If the growth mass sits at the CAD CG: 23.11 + 270 x 29 / 1,933.8 = **27.16 mm** | Aft: 31.35 band / 31.75 hard (NP 44 lowest cited - 5 %): sourced. Forward flying: 26 mm, EST, from two single SITL points | EST (CAD); measured at the weigh-in | 1.2-1.8 mm forward of the CAD CG reaches 26 mm; for example +12 g of nose items | Yes. TEST-PLAN:355 says the as-built CG decides. The 27.16 / 27.75 ambiguity is not stated |

## 3. Cross-consistency at D-274

| Item | CAD | BOM | Build guide | Test plan | Params | Requirements / claims | Result |
|---|---|---|---|---|---|---|---|
| Pad material / size | silicone 30A, SB_S 2.865 mm, SB_L 6.35, E 1.142 MPa, zeta 0.14, rho 1.2 EST (`electrical.py:633, :639, :770-771`) | S1 E-James 2830-1/4P, 2.865 x 2.865 x 6.35 (`BOM-A.csv:58`) | 2.87 drawn; cut 3.6 then trim to the 29.3-35.8 Hz bench band (`:2264`) | 7b band 29.3-35.8 Hz, zeta 0.035-0.14 (`:311`) | - | A-P10 D-274 note | Consistent. Pad mass CALC 4 x 2.865^2 x 6.35 x 1.2 = 0.25 g (CAD 0.2 g, rounding) |
| Pad adhesive | edges "glued" / "bonded" (`electrical.py:1045-1046`) | **none**: no primer, RTV or silicone adhesive line; S1 note "adhesive ... not confirmed" | **"CA (foam-safe)"** (`:2256`) | no bond coupon | - | - | **Inconsistent: N-C1** |
| FC screws / nuts | nuts under the carrier plate (`electrical.py:962-964`) | R05 | **"into the boss nuts", "through the board, the tape pad and the boss"** (`:2333-2334, :2350`); HWC-003 label "in the boss hex pockets" (`electrical.py:1002`) | - | - | - | **Inconsistent: N-M1** |
| Spacers AVN-012 | 2 mm x 4 | S1 note: "Nylon spacers from R05 hardware" | "bought, S1 Zoro" (`:2247`) | - | - | - | Minor mismatch (n4) |
| Notch / filters | - | - | flash A.param (`:2260`) | first-tether VIBE | INS_HNTC2 120 / 40 / 30 dB, HMNCS 1; Q_A_RAT_RLL_FLTD 20; INS_HNTCH 115 throttle-ref, HMNCS 3; GYRO 60 (`A.param:110, :215-236`) | D-274 = A.param | Consistent. The GM model omits INS_HNTCH (N-M4) |
| Pack position / CG | trim 0.029, trim_fwd 0.0, cg_x 23.11 (`cad_mass.json`) | - | `:2720` "1.918 kg; predicted CG 26.87 mm" (stale) | 27.76 / 26 mm limit (`:355`) | cg band 19-31.35 | CG-TRIM-AFT 27.75 | Guide line stale (n2) |
| Motor cup mass | label **4.3 g** (`wing.py:990`); roll-up **11.58 g** via the printed_mass.json override (`common.py:193`); solid 11,782 mm3 x 1.27 = **14.96 g** | R03 | 11.6 g (`:80, :509`); **no infill / perimeter setting** (`:521`) | - | - | Cup FEA: solid isotropic PETG, E 2.1 GPa, allowables 20 / 9.5 MPa (`fea_arm.py:97-99`) | **The mass basis (77 % of solid, T-067 shell + infill) and the FEA basis (solid) disagree: N-M2**. The roll-up uses 11.58 g |
| Tube stock | 10x8 arms, 12x10 doublers, 25x23 ribs, 8x6 struts | R16, R08, R15, R10 | `:59-66` | - | - | - | Consistent |
| Step / part count | 77 / 134 (`ASSEMBLY.md:3`, REPORT.md) | - | "Step 62 of 77" | - | - | ASSY-STEPS 77, ASSY-PARTS 134 | Consistent. CLAUDE.md:38 still says "gates PASS at D-272"; they were re-run 2026-12-05 (n1) |
| Mass basic | 1,688.57 g (`cad_mass.json`) | - | running totals | - | 1.68857 | 1.934 kg | Consistent |

## 4. Findings

| ID | Rank | Finding and evidence | Smallest fix or closing test |
|---|---|---|---|
| N-C1 | **Critical** | **The FC pad bond is not specified with an adhesive that bonds silicone, and nothing tests it.** Step E3e bonds wedges, silicone pads and carrier with "CA (foam-safe)" as the only adhesive (`BUILD-GUIDE-A.md:2235, :2256, :2264`). BOM-A has 0 matches for primer / RTV / silicone adhesive (grep), and S1 says "adhesive ... not confirmed on a page" (`BOM-A.csv:58`). TEST-PLAN has no pad bond coupon (its only "primer" is "—" for the CF tube bond, `:87`). The CAD edges make the bond the only retention of the carrier and FC (`electrical.py:1045-1046`, CT-GEL-PAD; no screw passes the pads). Cured silicone is a low-surface-energy substrate. Plain CA is not a reliable bond to it without a primer (reviewer judgement; a WebSearch result list on 2026-12-05 shows Henkel selling LOCTITE SF 770 as a CA primer for hard-to-bond substrates; the page was not opened). A peeled pad frees the FC in flight. Second problem in the same step: the pads are bonded between wedges and carrier and then "trimmed equally until the TP-10b step 7b bench check reads 29.3-35.8 Hz". TP-10b runs on the finished airframe (`TEST-PLAN-O4B.md:311, :314`), so trimming means cutting bonded pads in place or breaking the bond | (1) Name the adhesive system (CA plus a polyolefin / silicone primer, or a silicone-to-plastic adhesive) and add a BOM line; the budget has $16.58. (2) Add a bond coupon to TEST-PLAN: silicone strip on a printed PETG wedge, pull and peel at room temperature and cold, pass line set from the FC inertial load. (3) Reorder: tune the pad size on a bench fixture (or the carrier before final bond), then bond once. Or add a mechanical capture (a lip on the wedge) so the bond is not the only retention |
| N-M1 | Major | **The FC screw step is still the hard-mount text and would short the isolator.** E3a: "Four M2 screws ... down through the FC board into the boss nuts" (`BUILD-GUIDE-A.md:2334`) and "through the board, the tape pad and the boss into the nuts" (`:2350`). The HWC-003 part label reads "in the boss hex pockets" (`electrical.py:1002`). The CAD puts the nuts under the carrier plate (`electrical.py:962-964`, `_nut_bottom` = SB_ZC - nut). The AVN-010 FC bosses still print with 4.2 mm hex pockets and 2.2 mm holes (`:78, :2189`). A builder who follows the text bolts the FC through to the wing, and D-274 then does not apply | Generate the E3a text and the HWC-003 label from `FC_SOFT` (screws through board and spacers into the carrier nuts). Remove the FC boss nut pockets or mark them "not used, soft mount". Add a checkpoint: "FC moves freely on the pads; no screw touches a boss" |
| N-M2 | Major | **The motor cup mass and the cup FEA assume different prints, and the build step settles neither.** The roll-up uses 11.58 g per cup: printed_mass.json overrides the 4.3 g label (`common.py:193`; `wing.py:990`). That is 77 % of the solid 14.96 g (11,782 mm3 x 1.27 g/cm3), the T-067 shell-plus-infill basis (`t077_write_printed_mass.py:1`). The cup FEA models solid isotropic PETG with solid allowables (`fea_arm.py:97-99`). The cup step gives only the orientation (`BUILD-GUIDE-A.md:521`). If printed solid: +13.5 g basic, +15.1 g predicted, mass 1.949 kg, and **1.3 Vs 18.06 > 18 m/s, FAIL** (CALC); the landing stroke at 19.96 of 20 mm probably fails too. If printed at the mass basis, the FEA stiffness and strength basis is unconservative by an unknown amount | Put the print settings in the cup step (walls, infill %, material). Make printed_mass.json and the FEA basis the same (solid is the conservative choice for a structural part; then accept the stall consequence, see N-M3). Re-run run_all. Fix the 4.3 g label (n3) |
| N-M3 | Major | **The stall claim passes by less than its inputs can resolve.** It flips at +1.5 g predicted / +1.3 g CAD basic, or at CLmax 0.7494 (s2). The basic mass carries 41.6 g of EST cuts and an UNVERIFIED growth factor (`params-A.json` mass.*). The status text says "17.99 vs 18" without the flip. AIRSPEED_MIN 17 (`A.param:173`) is below the 1.3 Vs the rule protects; M6 is still open | Label CL-A-STALL-PRED "decided by TP-11 (CLmax >= 0.75 at the weighed mass), not by the model" in A-P6 and CLAUDE.md, and state the 1.5 g flip. Dillon's M6 decision (bank 35 deg or AIRSPEED_MIN 18) closes the operating side |
| N-M4 | Major | **The 2.06 gain margin omits an enabled notch.** A.param enables the throttle-tracking INS_HNTCH: 115 Hz, BW 40, HMNCS 3, so notches at about 115 and 230 Hz in hover (`A.param:218-224`). The GM model "still NOT" includes it (`A.param:229`; CHANGE-LOG D-274 "Open"). In hover it overlaps the modelled fixed notch (100-140 Hz). CALC with a second-order notch at Q about 2.9: at the 35 Hz roll mode, which sets the minimum GM, it adds about 6.6 deg of lag (115 Hz) plus 3.1 deg (230 Hz). The modelled F14 notch adds about 6.3 deg. The rigid-PM screen also used Q 3.0, not the firmware 2.73 ("not re-screened"). Unmodelled lag of this size on a 3 % margin can move GM either way | Add INS_HNTCH to `fu_cage.py` (one more filter in the same chain; no FE) and re-run the p3 rows. Or disable INS_HNTCH while INS_HNTC2 covers hover and cruise 1P (100-140 Hz contains 115-130 Hz) |
| N-M5 | Major | **The governing vibration case sits on the lower edge of the analysed rpm range.** The worst 29.79 m/s2 is at 6,025 rpm, the first sweep point (p3.json recomputed), on family B, about 100 Hz, hit by 1P (CHANGE-LOG D-274 residual (a)). Flight below 6,000 rpm is not analysed: QLAND descent, back-transition throttle cuts and Q_M_SPIN_MIN 0.15 (`A.param:69`; CALC with THST_EXPO 0.55 gives about 3,500 rpm, EST). `spinup_d30.txt` shows 41-44 m/s2 at 2,250-2,375 rpm (zeta 0.14, fwd), and 208 m/s2 steady-state at 1,025 rpm (zeta 0.035). That is above the ArduPilot accelerometer range (16 g = 157 m/s2), steady-state only. **Ledger T-133 reports this as "about 92 m/s2 near 1,100 rpm"** (n5) | Extend the p3 sweep (modal data already stored) down to the minimum airborne rpm from the T133 SITL logs, or to SPIN_MIN. In TP-10b / first tether, log VIBE and accel clip counts through spin-up, idle and a throttle-down descent |
| N-M6 | Major | **The TP-10b acceptance band is the analysed corner, so a bench "pass" can still sit 0.7 % under the limit.** 7b accepts translations 29.3-35.8 Hz with zeta 0.035-0.14 (`TEST-PLAN-O4B.md:311`). Those are exactly the x0.9-x1.1 / zeta rows of p3. Their corner (x1.1, zeta 0.14) gives 29.79. No measurement uncertainty is budgeted: a log decrement on a short ring-down at zeta 0.14 is coarse. Per s2, +1 % frequency flips it | Re-run the set with the measured f and zeta every time (cheap, no FE), not only when out of band. Or tighten the band where zeta > 0.10 (for example f <= 34 Hz) |
| N-M7 | Major (carried M5) | Budget margin $16.58 against $283.83 of unverified goods (18 lines). +5.3 % on those lines flips the $2,000 hard constraint (CALC). The N-C1 adhesive / primer and a pad-bond coupon are unbudgeted. S1 is priced from a snippet, page 403 (`BOM-A.csv:58`). Subsystem caps sum to $2,005 (bom_a.py) | Read back the unverified lines before Order 1. Price the adhesive. Name the crash-reserve items that absorb an overrun |
| n1 | Minor | CLAUDE.md:38 "cruise 218 s" vs CL-A-CRUISE-AVAIL 215 s (run_all; recomputed 214.9; Explorer app.html:467 says 215). CLAUDE.md:38 "3-D gates PASS at D-272": they were re-run 2026-12-05 after T-134 (REPORT.md, refresh_t134.log) | Conductor edits the status paragraph |
| n2 | Minor | `BUILD-GUIDE-A.md:2720`: "270 g pack in a 1.918 kg aircraft; predicted CG 26.87 mm" (current 1.934 kg, 27.75 mm) | Regenerate from cad_mass / params |
| n3 | Minor | `wing.py:990` cup label "QP-4 FIXES 5 -> 4 g, EST" while the model uses 11.58 g. The part text in the parts list misleads (raised in T134_report s4 and not acted on) | Drop the number from the label |
| n4 | Minor | AVN-012 spacers "bought, S1 Zoro" (`BUILD-GUIDE-A.md:2247`) vs S1 "Nylon spacers from R05 hardware" (`BOM-A.csv:58`) | Map AVN-012 to R05 |
| n5 | Minor (honesty) | Ledger T-133 "spin-up ... about 92 m/s2 near 1,100 rpm" understates the record: 208 m/s2 at zeta 0.035, 88.9 at 0.14 (CHANGE-LOG D-274 (b); spinup_d30.txt) | Quote the range in the ledger |
| n6 | Minor (honesty) | Commit 31fb9fc6 is titled "FC vibration fix verified". It is model-only; no test record exists, and run_all says VERIFIED 0 | Say "verified on the model; TP-10b decides" in session-state / the CHANGE-LOG (a commit message cannot be changed) |
| n7 | Minor | The T-134 loft start moved 3.45 -> 3.5 mm. `fea_arm.py:291` reads the same sections, and the T115 cup FEA was not re-run. Volume is identical (11,782.23 -> 11,782.25 mm3, T134_report s4), so the effect is negligible. It is declared only in T134_report s3, not where the cup FEA result is shown (T115_cup_fea.md) | One dated line in T115_cup_fea.md |
| n8 | Minor | Bibliography still stale (carried m7). WNG-008-LU / -RU and CGE-006 are not closed solids (T-134 open) | refresh `--only bibliography`; T-134 follow-up |
| n9 | Minor | The status documents list "VERIFIED 0" only as a count (README.md:22, :156). They do not say it means **no claim has a physical test record; every PASS is a model or estimate**. redesign/README.md:5 "Nothing is bought, built or flown yet" is plain | Add that sentence to CLAUDE.md and README status |
| n10 | Minor | The overrun term 0.032 x 1.47 kg is still tied to the retired 1.47 kg gate (`params-A.json` mass.overrun_frac). The cg_lo note says "band 19-26 mm" while the value is 19 / 31.35 | Re-base the note or the term |

## 5. New risks from D-274 and T-134

| Risk | Assessment | Covered by |
|---|---|---|
| Spin-up through the 32.5 Hz mount resonance | Crossed at about 900-1,200 rpm (2P of about 17 Hz). Steady-state 208 / 88.9 m/s2 at zeta 0.035 / 0.14, transient only. Idle at SPIN_ARM / SPIN_MIN (about 2,800-3,500 rpm EST) sits near a secondary peak of 41-44 m/s2 at about 2,300 rpm (zeta 0.14, fwd stop) | N-M5; not tested |
| Roll D filter 20 Hz | About 9x the rigid crossover (about 2.2 Hz, `A.param:102`), below the 60 Hz gyro filter. Screened PM change -0.4 deg (CHANGE-LOG D-274). SITL roll faster (62.4 -> 65.5 deg/s). Consistent; no finding | - |
| Fixed notch 120 Hz vs rotor 1P | BW 40 covers 100-140 Hz. Hover 1P is about 115 Hz (6,890 rpm), cruise 1P about 122-130 Hz (7,300-7,800 rpm): **1P sits inside the notch in both hover and cruise**. The gyro notch removes 1P from the rate loop, which is benign. It does not change the accelerometer VIBE, so it does not help A-P10 (b). Its cost is lag, counted in the GM model | - |
| Interaction with the throttle-tracking notch | INS_HNTCH 115 Hz tracks into the same band in hover, so the stacked lag is unmodelled | N-M4 |
| Pad creep / temperature | Static load: FC + carrier about 31 g on 4 x 8.2 mm2 = about 9 kPa, about 1 % strain at E 1 MPa (CALC), so creep is low. Winter and spring Berkeley temperatures (about 5-25 C, EST) move silicone stiffness less than the Gent / BS 903 spread already analysed (EST; no source opened). TP-10b does not record bench temperature | Add a temperature entry to 7b |
| Bonding silicone to PETG | Not specified, sourced or tested | **N-C1** |
| Cup 3.45 -> 3.5 mm | Volume-identical, gates re-run and PASS; FEA not re-run (negligible) | n7 |

## 6. Stale records relative to D-274

| Record | Basis | Declared where shown? |
|---|---|---|
| Build film (a-build.mp4) | D-267, 67 steps | Yes: README.md:28, :46, :159; redesign/README.md:5 |
| Landing replays | T-098, 1.881 kg | Yes: README.md:28 |
| D272_sims landing / hover | D-272. D-274 changes basic mass by -0.2 g, so still valid; hover and forward runs re-run (T133_sitl.md) | n/a |
| Cup FEA (T115_cup_fea.md) | pre-T-134 loft start | No (n7) |
| DaVinci "Concept A" snapshot | D-267, 129 parts | Yes: redesign/README.md:5 |
| GLB, drawings, STEP, gates | Rebuilt 2026-12-05 (refresh_t134.log) | current |
| Explorer pages | Being regenerated (another agent) | not audited |

## 7. Honesty check

- Status documents: CLAUDE.md:35-36, README.md:22-28 and redesign/README.md:5 say "EST", "thin" and "TP-10b decides", and "Nothing is bought, built or flown yet". That is honest.
  What is missing is the plain sentence that VERIFIED 0 means no claim has a physical test (n9).
- The ledger T-133 row is VERIFIED COMPLETE. That is correct for the analysis task, but it carries the softened spin-up figure (n5).
  Commit 31fb9fc6 says "verified" (n6). T133_review2.md:3 says the review verdict was first NOT VERIFIED (a validator could not run). The ledger then
  records "verified on run_all exit 0", which this audit's run_all confirms.
- No statement was found that claims a measurement where only a model exists, apart from n6.

## Scorecard (human-judgment items, named criteria)

| Criterion | Score | One-line reason |
|---|---|---|
| CLAUDE.md hard constraint: $2,000 total | PASS (thin) | $1,983.42; flips at +5.3 % on unverified lines; adhesive unbudgeted (N-M7, N-C1) |
| CLAUDE.md: flight-tested by end April 2027 | PASS (thin) | SCHED-SLACK 2 d (run_all) |
| CLAUDE.md: portable / trunk | PASS | 1.934 kg; BOX-FIT 1 |
| CLAUDE.md: 3-D gates, no exemptions | PASS | REPORT.md / ASSEMBLY.md 2026-12-05 after T-134 |
| CLAUDE.md: CAD looks like the real aircraft | FAIL (narrow) | The FC boss nut pockets and the "boss nuts" text belong to the hard mount (N-M1); the cup print state is undefined (N-M2) |
| CLAUDE.md working rule: estimates labelled, numbers sourced | PASS with residue | Thin margins labelled EST; flip sensitivities missing (N-M3, s2); CLAUDE.md 218 s (n1) |
| REQUIREMENTS-A A-P10 (b), (c) | PASS (EST, model) | 29.79 / 2.06 recomputed; GM model incomplete (N-M4); rpm floor (N-M5) |
| REQUIREMENTS-A A-P6 | PASS (EST, indeterminate) | 1.5 g flip (N-M3) |
| REQUIREMENTS-A A-P13 landing | PASS (thin) | 19.96 / 20 mm; cup basis risk (N-M2) |
| REQUIREMENTS-A A-P4 | PASS (EST) | 27.75 (27.16 alternative) vs 26 / 31.35 |
| REQUIREMENTS-A A-D2 cruise | PASS (EST) | 214.9 vs 201.6 s |
| REVIEW-STYLE: numbers trace to a file; unknowns "—" | PASS with residue | n1, n2, n4 |
| Build documentation fit for students (A-ids via BUILD-GUIDE) | FAIL | N-C1, N-M1 |

## What the team must measure (order)

1. Pad bond coupon (new, N-C1) before the FC mount is built.
2. TP-10b 7b with measured f and zeta, re-run p3 with them (N-M6), and record the temperature.
3. First tether: VIBE and clip counts through spin-up, idle, hover and throttle-down (N-M5).
4. Weigh-in: cup masses as printed (N-M2), total vs the 1.3 Vs flip (+1.5 g), CG at the aft stop >= 26 mm.
5. TP-11 CLmax >= 0.75 at the weighed mass (N-M3); TP-3 pad zeta >= 0.02; TP-1 hover power within +6 %.

## Process (agents.md via LOCAL.md)

- This review: reviewer role, Opus, fresh instance (T-131e). Nothing launched. Only this file was written.
- Reviewed batch, per the ledger: T-133 "O advisor + O builder" with two reviews (T133_review.md, T133_review2.md); T-134 "S builder + C".
  No `plans/agent-log.jsonl` exists, so steps per agent cannot be checked beyond the ledger rows (process miss carried from T-121).
- Process miss: T-134's own report flagged the cup mass discrepancy (4.3 / 11.6 / 14.96 g) for a conductor decision (T134_report s4).
  The ledger T-134 row does not carry it as open.
- `superpowers:requesting-code-review` (LOCAL.md) was not invoked: no skill tool in this session. The method was followed by hand (R-GEN-01: conductor to log).

## Non-blocking suggestions (simpler / removable)

- Remove the four FC boss nut pockets and holes from AVN-010. The soft mount does not use them, and removing them takes away N-M1's failure mode.
- Disable INS_HNTCH instead of modelling it: the fixed INS_HNTC2 band already covers hover and cruise 1P. That is one filter fewer (N-M4).
- Capture the pads mechanically (a lip on the printed wedge) so the bond carries no tension. This could make the primer unnecessary (N-C1).
- Generate every guide string that names fasteners or mount parts from `FC_SOFT`, as was done for the cut list in C2.
- Merge CL-A-MASS-PRED (+90 %, vacuous) into MASS-GATE-ROOM, and show the stall flip mass beside it, since stall governs mass.

Sources opened: CLAUDE.md:30-41; README.md (grep lines 13-28, 46, 152-161); redesign/README.md:5; docs/reference/agent-standard/LOCAL.md;
docs/reference/REVIEW-STYLE.md; docs/audits/2026-12-04-engineering-audit.md; docs/task-ledger.md (T-121, T-123, T-131, T-133, T-134);
redesign/params/CHANGE-LOG.md:985; redesign/qp/A/{A.param, BOM-A.csv, BUILD-GUIDE-A.md, TEST-PLAN-O4B.md, REQUIREMENTS-A.md, params-A.json,
sitl/cad_mass.json, proofs/gen_params_a.py, proofs/claims_a1_flight.py, proofs/out/CHAIN.md, cad/amodel/{common.py, wing.py, electrical.py,
printed_mass.json}, cad/out/{REPORT.md, ASSEMBLY.md}, structures/fea_arm.py, mechanism/out/{T134_report.md, T133_review2.md, T115_cup_fea.md,
T133_data/{p3.json, p3_table.txt, mk_p3.py, spinup_d30.txt, refresh_d274b.log}, T134_data/refresh_t134.log, T077_data/t077_write_printed_mass.py}};
redesign/site/app.html:467; git log / git show 3310868a. WebSearch "Loctite 770 primer cyanoacrylate bonding silicone rubber" (2026-12-05,
result list only, no page opened).
