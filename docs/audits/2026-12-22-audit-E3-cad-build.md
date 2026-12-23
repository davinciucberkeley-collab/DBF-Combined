# Audit lane E3: CAD, drawings, build steps, wiring and BOM (T-291, AM-450, 2026-12-22)

Scope: do the CAD, drawings, build guide, wiring and BOM agree with each other and with the parameters, at design state D-288. This report changes no design file. Paths are relative to the repo root; `A/` means `redesign/qp/A/`. Raw outputs are in `A/mechanism/out/T286_data/E3/`, written `E3/` below.

**In short.** The geometry checks are sound and current. The shop paperwork is not. Three build-guide errors would scrap a part or build the wrong aircraft (E3-4, E3-5, E3-6), and one drawing error would spoil the hub (E3-7). The BOM leaves out signal wire and several consumables, and its lump sums are too small. After today's price reads there is $5.10 to pay for them. The car trunk has never been measured.

EST = estimate. Prices "with tax" are x 1.1025.

## 1. Checks run

| Check | Result | Raw output |
|---|---|---|
| `python -I tools/refresh.py --check` | Exit 1. Only `status`, `bibliography`, `explorer` stale (record edits). Gates, drawings, mass, wire table and build guide are current with the CAD | `E3/refresh.txt` |
| `python -I redesign/qp/A/bom_a.py` | Total 1,983.71, margin 16.29. With +30 % on the 11 unverified lines: 2,057.68, margin -57.68 | `E3/bom_a.txt` |
| My own re-add of `BOM-A.csv` and `ORDER-1.csv` | Goods 1,409.00, tax 144.42, shipping 76.82, FAA 5.00, spend 1,635.24, reserve 348.47, total 1,983.71. Order 1: 820.94 + 84.15 + 21.42 = 926.51. No line differs between ORDER-1 and BOM in quantity, price, item, status, date or URL | `E3/bom_readd.py`, `E3/bom_readd.txt` |
| `python -I redesign/qp/A/check_build_guide_stock.py` | PASS, but it does not check the spar length (E3-5) | `E3/check_build_guide_stock.txt` |
| `python -I tools/ledger_audit.py` | 0 errors | `E3/ledger_audit.txt` |
| `wire_inventory.py`, re-run without writing | 0.607 strand-m exposed, same as stored. Three hidden lengths differ by up to 7 mm (E3-24) | `E3/wire_inventory_rerun.txt` |
| Carbon-sheet nest (mine) | One tight layout found, see E3-3 | `E3/nest_t2.py`, `E3/nest_t2.txt`, `E3/nest_t2_mode1.txt` |
| CAD gate `collide_a.py`, stored | PASS: 626 bodies, 137 parts, 3 poses, 0 unseated wire ends, worst 0.034 mm against 0.05 | `A/cad/out/REPORT.md` (2026-12-08) |
| Build-sequence gate `a_assembly.py`, stored | 77 steps, 137 of 137 parts, 0 blocked. Not re-run: the last run took 2,715 s, over 30 minutes | `A/cad/out/ASSEMBLY.md` (2026-12-10) |
| Exported-model gate `collide_glb_a.py`, stored | 137 bodies, 0 overlapping pairs, 0 unseated wire ends, 0 entry failures | `A/cad/out/glb/glb_report.json` (2026-12-16) |
| CAD gate, re-run today | PASS: 626 bodies, 137 parts, 3 poses, 0 pairs over 0.05 mm, 0 loose wire ends, 1,380 s. Its geometry input is identical to the stored one, apart from the number of poses | `E3/collide_a.txt`, `E3/REPORT_collide_a_rerun.md`, `E3/job_compare.txt` |
| Exported-model gate, re-run today | No result. I stopped it at the 30-minute limit. The stored result still applies: the exported model file has not changed since 2026-12-09, the gate ran on 2026-12-16, and today's input file is identical to the stored one | `E3/collide_glb_a.txt` |

**Decisions after D-279.** D-280 to D-288 change no geometry, part or wire. D-283 changes a fluid name and constant. D-284, D-285 and D-287 change prices. D-286 and D-288 change arithmetic. So the stored gate results apply to the present CAD. `CLAUDE.md` dates them 2026-12-06; the stored runs are 2026-12-08, 12-10 and 12-16.

**Files I restored.** The CAD gate rewrote three tracked files that were clean before: `REPORT.md`, `_job.json` and `report.json` in `A/cad/out/`. I saved the diff (`E3/collide_a_outputs.diff.gz`) and restored each with `git checkout -- <file>`.

**Process.** This repo has no `plans/agent-log.jsonl`, so agent process was not scored.

## 2. Findings

### BLOCKER

### E3-1  The car trunk has not been measured
- **Status:** KNOWN OPEN (T-078, BLOCKED).
- **Evidence:** `A/REQUIREMENTS-A.md:12` gives the trunk size as "—". The 1.2 x 0.5 x 0.4 m box is an assumption (`A/params-A.json:295-303`: "the trunk itself is not measured"). The aircraft is 0.95 x 0.50 x 0.394 m (`params-A.json:2171`). The real depth is about 493.9 mm of 500, from a hand sum; `t083_bbox.py` was not re-run. `CL-A-BOX-FIT` reads 1.00 because the rounded 0.50 is divided by 0.50, so it cannot fail (`docs/audits/2026-12-05-T141-review.md:69`).
- **Cause:** the claim compares two assumed numbers.
- **Fix ($0):**
  1. Dillon measures the named car: trunk opening width and height, floor length and width, and height under the lid at the hinges.
  2. Put those numbers in `params-A.json` `box_limit_m` with the date and the car.
  3. Re-run `t083_bbox.py` and write the unrounded depth into `packed_m`.
  4. Re-run the proofs. Pass: all three aircraft dimensions fit through the opening and inside the trunk.
  5. Cheap proof first: tape a 0.95 x 0.50 x 0.40 m cardboard frame and put it in the car.
- **Owner:** Dillon (measurement), then DBF-Combined source.
- **Confidence:** high that it is unmeasured. I found no maker's figure for this car's opening.

### E3-2  Signal wire and consumables are missing, lump sums are too small, and $5.10 is left
- **Status:** NEW as a whole. T-150 already tracks the 11 unverified lines.
- **Evidence, margin:** today's page reads raise V03 by 5.16 and W02 by 4.99. The margin goes from $16.29 to **$5.10** (`docs/audits/2026-12-22-seller-pages-1.md`, "Order totals").
- **Evidence, too small** (`docs/audits/2026-12-22-seller-pages-3.md`, findings 3 to 7):
  - R05 is $10. It must cover 16 M3x14 screws, 16 M3 nyloc, 4 M5 nyloc, M2 screws and nuts, hinge tape and local epoxy. Nuts, a small epoxy and tape alone read $13.45.
  - R13 ($6), W09 ($2) and R11 ($10) are also short. G02 ($45.15) holds only at Amazon prices that nobody could re-read.
- **Evidence, in no BOM line** (whole of `BOM-A.csv` and `A/BUILD-GUIDE-A.md` read):

| Item | Needed for |
|---|---|
| 26 / 28 AWG signal wire | ESC ribbon 5 x 141 mm; right servo lead; airspeed 4 x about 640 mm; receiver 4 x 68 mm; GPS 6 x 154 mm |
| Solder, flux, cable ties | E3b, E6 |
| VHB or double-sided foam tape | steps E3, E3a, C9 |
| Peel ply or release film ("stock" in C2) | wing and elevon skins |
| Mixing cups, gloves, IPA, sandpaper | every bond; carbon dust |
| Syringe | damper fill, B4 |
| Servo tester, 1.90 mm drill | D1, D2 |
| 3 mm ply for templates | A1 |
| USB cable, prop balancer, cell checker | bench set-up |

  - In the BOM: threadlocker W06, heat shrink W05, SD card V07, CA R07, laminating epoxy T4, LiPo bags W03, straps W08, scale and caliper G02.
  - Assumed free from Jacobs Hall or the team (AM-015): solder station, multimeter, heat gun, drill press, bandsaw, clamps, common drills, laptop. I did not confirm this with Jacobs.
- **Cause:** harness and hardware are weight lumps in the CAD, so no parts list was made from them.
- **Fix:**
  1. Remove T8 (closed-cell foam, $24.69, $27.22 with tax). TP-3 already names free packing PE as a candidate (`A/TEST-PLAN-O4B.md:206`), and the T8 listing may not be PE.
  2. Raise R05 from 10.00 to 20.00 EST (+$11.03 with tax). List its contents by size and count.
  3. Add one line, "26 AWG signal wire and shop consumables", $15.00 EST (+$16.54 with tax). Dillon first crosses off what the team or Jacobs already has.
  4. R13: delete the 0.5 mm cord. The BOM text itself says the preload strips were removed (D-271). Buy O-rings only.
  5. W09: use a 100 x 30 mm offcut of any 1 mm silicone sheet. Otherwise it needs about $15.
  - Arithmetic: 5.10 + 27.22 - 11.03 - 16.54 = **$4.75 left**. If W09 has to be bought, also borrow the anemometer (G05, $14.32 with tax).
  - Pass: `bom_a.py` margin at or above 0, and every item in the table above has a BOM line, or a named owner who has it in hand.
- **Owner:** Dillon decision (what is on hand), then DBF-Combined source.
- **Confidence:** high on what is missing. The $20 and $15 are my estimates, not read prices.

### MAJOR

### E3-3  One carbon sheet (T2) holds the parts only in a tight nest, with nothing for test coupons
- **Status:** NEW.
- **Evidence:** T2 is one 200 x 300 x 0.5 mm sheet (`BOM-A.csv:43`). The nest claim covers six bulkheads and four plates, "leaving a 50 x 300 strip" (`A/mechanism/out/T077_cad.md:779`). Added later: the FC carrier AVN-011 (86.4 x 87.1 mm) and four horn cheeks MEC-009. Part area is now 42,646 of 60,000 mm2. My nest placed everything once, with a 1 mm kerf and 2 mm edge, only when the carrier went in first and after 218 tries. With a 2 mm kerf and 5 mm edge, 250 orders with the carrier first and 250 without all left one part out. TP-13 also wants ten bulkhead coupons from T2 (`TEST-PLAN-O4B.md:294`).
- **Cause:** parts were added to the sheet and the nest was not redone.
- **Fix, options:**
  - a) $0, my choice: cut the parts from T2 using a drawn DXF nest with the carrier placed first, and make the TP-13 coupons from another carbon or glass laminate of the same surface. A reviewer must accept that substitute.
  - b) Buy a second sheet: $17.62 with tax. It does not fit unless T7 or T6 is also dropped.
  - c) Draw the carrier as bonded strips. This changes the CAD, so the gates and the vibration check must be re-run.
  - Pass: a saved 1:1 nest at the waterjet's real kerf with every part inside the sheet.
- **Owner:** DBF-Combined source; Jacobs for the kerf.
- **Confidence:** medium. The nest is a heuristic: a failure is not proof that it cannot fit. The script did not save the layout and ignores weave direction.

### E3-4  The hub machining text is for the old 12 mm arms
- **Status:** NEW.
- **Evidence:** `A/cad/a_build_steps.py:188`, `:191`, `:192` say tube bores 12.0 mm, doubler counterbore 14.0 mm, sleeves 16 mm across flats. The CAD has 10 x 8 arms, 12 mm doublers and 14 mm across flats (`A/cad/amodel/wing.py:108`, `:690-698`). Drawing CGE-001 cuts 10.00 and 12.00. Old text also remains in `wing.py:756`, `:1049`, `:1407`, `:1469`.
- **Cause:** T-115 / D-272 changed the arm size, but these strings are typed by hand.
- **Effect:** a hub made from the text is scrap, and the bar costs $43.29 (T1).
- **Fix:** in `a_build_steps.py` change 12 -> 10.0 mm (tube bores), 14 -> 12.0 mm (counterbore), 16 -> 14 mm (across flats), or format them from `ARM_OD`, `DBL_RO`, `SLV_R`. Keep the 16.0 mm bridge bore. Correct the counterbore range to the CAD `DBL_S0..` and sleeve end (11 to 32 mm). Correct the four `wing.py` strings (text only). Regenerate the guide and drawings with `tools/refresh.py`. Pass: a search of the guide and drawing CGE-001 finds no "16 mm across flats" and no 12.0 mm tube bore.
- **Owner:** DBF-Combined source. **Confidence:** high; text, CAD and drawing all read.

### E3-5  The cut list says to cut the spar 50 mm too short
- **Status:** NEW.
- **Evidence:** `A/make_build_guide_a.py:171` has a typed `900`. Step A2b says 950 mm (`a_build_steps.py:98`, `:105`), and so do the CAD and drawing WNG-002.
- **Cause:** D-278 lengthened the wing; this row is not computed. `check_build_guide_stock.py` does not look at the spar.
- **Effect:** the two 12x10 tubes (R08) make the spar and the doublers. A wrong cut leaves no spare.
- **Fix:** replace `900` with `m.B * 1e3`, as the other rows do. Add to `check_build_guide_stock.py`: spar row equals `B` and fits a 1,000 mm tube. Regenerate. Pass: the guide shows 950 and the new check fails when 900 is put back.
- **Owner:** DBF-Combined source. **Confidence:** high.

### E3-6  The elevon balance step gives two weights
- **Status:** NEW in the guide. T-123c corrected only the BOM note.
- **Evidence:** in `a_build_steps.py`, step C2 (from line 450): the check line and shop drawing say 10 x 0.83 x 106 mm, 10.0 g. The "Make it" text (`:458`) says cut from 1.3 mm sheet, "15.6 g +- 0.3 g", total 16.1 g, and `:463` repeats 16.1 g. `A/sitl/cad_mass.json` has 10.5 g each. `BOM-A.csv:39` (R11) buys 1.3 mm lead and names 2 x 15.6 g.
- **Effect:** following the text adds 5.6 g per elevon and builds a different flutter case from the one checked.
- **Fix:** at `:458` change to "10 x 0.83 x 106 mm, 10.0 g +- 0.3 g, total 10.5 g"; at `:463` change 16.1 -> 10.5 g. Change the C2 tool and need lines and R11 to about 0.8 mm sheet (1/32 in; 10 x 0.79 x about 112 mm gives 10.0 g). If only 1/64 in (0.4 mm) is sold, two layers give 0.8 mm. Check cap clearance: 0.5 mm or more at the stop. Pass: only 10.0 / 10.5 g remains.
- **Owner:** DBF-Combined source. **Confidence:** high on the conflict. I did not re-run flutter.

### E3-7  Drawing CGE-001 gives the bridge bore as 17.00 mm; it is 16 mm
- **Status:** NEW.
- **Evidence:** `A/drawings/make_drawings_a.py:95` prints the largest radius of a revolved cut. This bore has a 0.5 mm rounded mouth (`wing.py:1413-1417`, `BORE_MO_R`), so 16 mm prints as 17.00.
- **Effect:** boring to 17 leaves a 0.5 mm gap round the bridge tube where a thin bond line is intended.
- **Fix:** when a revolve profile has more than one radius, print the radius of its longest constant section and list the mouth and floor shapes separately. Re-make all drawings and compare every revolve row before and after. Pass: CGE-001 shows 16.00 with R 0.5 at the mouth.
- **Owner:** DBF-Combined source. **Confidence:** high for CGE-001. A scan of every revolved feature on the made parts (`E3/revolve_scan.txt`) found no other wrong bore.

### E3-8  Wing skin step tells students to tape first and then glass over it
- **Status:** NEW.
- **Evidence:** step A1 "Make it" ends with "Tape skin: both surfaces" and says to weigh the taped core at 105.7 g. Its "Fit" text then lays glass over |y| <= 400 mm. Laminating epoxy does not bond reliably to packing tape. The core weight includes tape at 24.2 g per 0.9 m of span (`wing.py:989-991`), and the glass skin WNG-011 is counted as well.
- **Fix:** say: glass goes on bare sanded foam for |y| <= 400 mm; tape only on the tip panels and trailing-edge strips, after the glass cures. Split the weigh check into bare core and skinned wing. Then recompute the tape share in WNG-001 for the tip area only. The likely change is about 20 g less (EST), aft or forward effect on CG not computed, so re-run `cad_mass` and the CG claims. Pass: no step puts tape under glass, and the tape mass matches the taped area.
- **Owner:** DBF-Combined source. **Confidence:** high on the order conflict; medium on the double count.

### E3-9  Servo and airspeed leads are shorter than their routes
- **Status:** NEW. The guide mentions an extension; the BOM has none. The GPS plug question is KNOWN OPEN (`knowledge/order-risk-2026-12-05.md:73`).
- **Evidence:** servo wire is 240 +- 8 mm (`order-risk-2026-12-05.md:60`). The right route is 350.3 mm (`A/cad/out/EXPOSED-WIRING.md:17`), so it is about 110 mm short. The guide says "about 75 mm" (step D0). The left route is 201.6 mm and fits. The airspeed cable is 15 cm (`order-risk:57`) for a 621 mm route (`EXPOSED-WIRING.md:21`). The GPS plug is not stated by the seller.
- **Fix:** in step D0 say the right lead needs a 3-wire extension of about 150 mm; in E3b add the airspeed splice (4 wires, about 500 mm). Put the splices where the groove is wide enough and add them to the CAD wire list. Buy the wire under E3-2. Before ordering, look up the TBS M10Q plug and the FC GPS port pin order.
- **Owner:** DBF-Combined source. **Confidence:** high on lengths; plug types not checked.

### E3-10  The packs are given the plug half with exposed live pins
- **Status:** NEW.
- **Evidence:** steps E4p and E4a (`a_build_steps.py:803-820`) solder the XT90 **male** on both packs and the female on the aircraft. A web search showed the usual practice is female on the battery; sources are informal and not unanimous.
- **Effect:** a charged 4S pack with bare pins can short on any metal.
- **Fix ($0):** W10 has three of each half. Put females on the two packs, males on the aircraft tail and charge lead. Swap the words in E4p, E4a, E4, E7 and the CAD names; swap the two drawn halves; re-run the CAD and sequence gates. Also state which adapter joins the charger and watt meter (G01) to XT90; the BOM names none.
- **Owner:** DBF-Combined source; Dillon may veto. **Confidence:** medium. Look at the received packs' own XT60 half: copy that gender.

### E3-11  Props go on early, but every bench power-up needs them off
- **Status:** NEW.
- **Evidence:** B1b fits the props (`a_build_steps.py:313`) before the wing, wiring and avionics steps. The safety text says props off for every bench power-up (`:33`). P02 is one four-pack, so there is no spare.
- **Fix:** move B1b to after the first power-up and motor-direction test. Re-run `a_assembly.py` (about 45 minutes). Pass: 0 blocked steps and no power-up step after "Props on" without "props off".
- **Owner:** DBF-Combined source. **Confidence:** high on the order; the new order was not swept.

### E3-12  CAD-to-BOM map points the arms at the wrong tube
- **Status:** NEW.
- **Evidence:** `A/cad/parts_links_a.py:83` takes the first prefix match. The general entry `CGE-002` (R08, 12x10) comes before `CGE-002-A/-B` (R16, 10x8). So `A/cad/out/parts-a.csv:47-48` says the arms are cut from the 12x10 tube.
- **Fix:** delete the general `CGE-002` entry. In the same file: HRN-002 W05 "XT60 and 14 AWG" -> W10 / W11 XT90 and 12 AWG; HRN-001 add W10 and W11; CGE-010 drop "price not found" (R14 is $2.30); WNG-015 / WNG-016 epoxy R05 -> T4. Regenerate `parts-a.csv`. Add a check that no MAP entry is hidden by an earlier prefix.
- **Owner:** DBF-Combined source. **Confidence:** high.

### E3-13  Shop files are not ready for machining
- **Status:** NEW as a list; partly stated in `A/cad/step/README.md:15-16`.
- **Evidence:** STEP files are faceted meshes. Thirteen parts are not closed solids, including the machined centre node CGE-006 and the four motor cups. There is no DXF for the waterjet parts. Drawings say "Tolerances: not set in the CAD". Drawing FIN-003 lists both a 16.2 mm bore and "16.00 [drill / cut on assembly]" for the same hole. Drawing FIN-005 lists large "cut" boxes that would remove the bulkhead top if followed.
- **Fix, before Jacobs reopens, not before ordering:**
  1. Write tolerances for bonded bores and tubes on CGE-001, CGE-006 and FIN-003 after coupon C-5.
  2. Make true solids (OpenCASCADE is already used for the hub) for CGE-001, CGE-006 and FIN-003.
  3. Export DXF outlines for WNG-013, FIN-005, FIN-009, AVN-011 and MEC-009.
  4. Hide assembly-only cuts from the feature tables.
- **Owner:** DBF-Combined source. **Confidence:** high on the files; Jacobs' accepted formats not checked.

### E3-14  TP-12 needs a tube that is not bought, and its result changes nothing
- **Status:** NEW.
- **Evidence:** TP-12 uses offcuts of R09 (`TEST-PLAN-O4B.md:284`). R09 has quantity 0 (`BOM-A.csv:26`). A pass does not adopt the smaller rib; a fail keeps the drawn rib.
- **Fix:** withdraw TP-12 and delete the R09 row. In TP-5 change R09 offcuts to R16 / R08. In TP-4 change the 12x10 arm tube to 10x8. Re-run `bom_a.py`: total unchanged.
- **Owner:** DBF-Combined source. **Confidence:** high.

### E3-15  Shipping for the largest seller group is assumed to be $0
- **Status:** KNOWN OPEN (T-093; T-088 for the EU tube).
- **Evidence:** `A/bom_a.py:15` sets RMRC to 0.0 while its own text (`:7`) says $15.00. The group is $755.20 of goods and has 1 m tubes. Free shipping needs a code at checkout and a rate under 5 % of the order; backordered items hold a whole order (`2026-12-22-seller-pages-1.md`, finding 1). R15 shipping is $25 EST; US delivery and duty are unknown.
- **Effect:** one paid $15 shipment is more than the present $5.10 margin.
- **Fix:** put the RMRC cart in the checkout estimator without paying and record the rate. Get the R15 quote after the seller reopens on 2027-01-04. Then set `SHIP` from those reads and correct the header text.
- **Owner:** Dillon. **Confidence:** high that it is unproven.

### E3-16  Thirteen BOM lines link to a page that is not the product
- **Status:** NEW as a full list; T-294 has replacement links for several.
- **Evidence** (`E3/bom_readd.txt`):
  - Search pages: R03, G05, T6, T7, T8, T9. T7 and T8 share one URL.
  - Category pages: R07, R10, R14, R16, T5. Price lists: T4, T12.
  - Wrong product: W05 links to 14 AWG wire (`BOM-A.csv:9`).
  - "Verified" with no URL: V06 (`BOM-A.csv:19`).
  - Unverified: W06, W09, R01, R05, G02, G03, G04, B04, R11, R13, T10.
  - T11 is "verified" but still has flag U.
- **Fix:** use the product links in `2026-12-22-seller-pages-1.md` (V06, W05), `-2.md` (R07, R10, R14, R16, T5) and `-3.md` (Amazon options). Mark the six search-page lines `unverified` until a person reads a product page. Copy the changes to `ORDER-1.csv`. Pass: a rule in `bom_a.py` that rejects `verified` with a search URL or no URL.
- **Owner:** DBF-Combined source. **Confidence:** high.

### E3-17  Several drawn parts still use estimated sizes
- **Status:** KNOWN OPEN in part (T-137, W-1 for motors and X-mounts). It means the "CAD looks exactly like the aircraft" constraint is only partly met.
- **Evidence:** the CAD marks these EST: XT90 body (20.8 x 9.9 x 15 mm), FC pad positions, receiver board thickness, GPS patch and holes, MS4525 board and barbs, pitot probe and block, servo ears and output boss, servo arm, DuBro clevis, ESC board thickness, strap and pad thickness, pack corner radius. FC and ESC connectors are not drawn. The cove strip is drawn 6 x 0.5 mm (`wing.py:187`) but the part bought is 3 x 1 mm (T5, `BOM-A.csv:46`): same area, wrong shape.
- **Fix:** redraw the cove strip as 3 x 1 mm now ($0) and re-run the gates. Add one "measure on arrival" table to the test plan with a blank for each EST size, and hold foam pockets, wedges and carrier cutting until it is filled in.
- **Owner:** DBF-Combined source, then bench measurement. **Confidence:** high for the list; it may not be complete.

### E3-18  MANUFACTURING-STRATEGY.md body has old money figures
- **Status:** NEW detail; `CLAUDE.md` already notes 356.91.
- **Evidence:**

| Item | Body (`A/MANUFACTURING-STRATEGY.md`) | `bom_a.py` today |
|---|---|---|
| Goods | 1,418.83 (`:11`) | 1,409.00 |
| Spend | 1,643.09 (`:15`) | 1,635.24 |
| Total / margin | 1,991.56 / 8.44 (`:17`) | 1,983.71 / 16.29 |
| Left after one aircraft | 356.91 (`:112`) | 364.76 |
| Order 1 | 930.71 (`:106`) | 926.51 |
| ESC price | 45.66 (`:79`) | 46.11 |

  `CLAUDE.md`, `README.md:18` and `SCHEDULE-A.md:39` match `bom_a.py`. All of them change when today's prices go in.
- **Fix:** apply the T-294 prices first. Then regenerate with `mfg_strategy_build.py` and run `tools/check_mfg_strategy.py`. Remove the stacked update notes at the top.
- **Owner:** DBF-Combined source. **Confidence:** high.

### MINOR

### E3-19  Bay cover thickness has three values
CAD 0.4 mm (`A/cad/amodel/electrical.py:270`); guide print list 0.6 mm (`make_build_guide_a.py:193`); step E7 says 0.4, vacuum-formed. **Fix:** format 0.4 mm from `COV_T` everywhere and state one process. **Status:** NEW. **Owner:** DBF-Combined source. **Confidence:** high.

### E3-20  The spar-plug pusher cannot be made from the named offcut
Step A3 wants a rod of at least 485 mm (`a_build_steps.py:117`). One 1 m tube less two 290 mm struts leaves about 417 mm. **Fix:** use the full 8x6 tube (R10) as the pusher before the struts are cut from it in B0a, or name a 3/8 in or 8 mm wood dowel at least 600 mm long. **Status:** NEW. **Owner:** DBF-Combined source. **Confidence:** high.

### E3-21  Old weights and names in the guide
**Status:** NEW. All in `a_build_steps.py` unless stated.
- `:296` weights: hub 18.3 g, cup 9.0 g, clamp 1.5, saddle 2.0, tray 3.8. The same guide gives the hub as about 61.5 g and drawing CGE-003 gives a cup as 14.96 g.
- `:336` "4 cups 46.3 g" should be 59.8 g, so the 225.4 g sum is wrong.
- `:149` plugs 1.2 g each; CAD 1.42 g.
- Step D1 says three servos; the BOM buys two. The crash reserve holds the spare.
- C7 tools say PETG for the Onyx shoes. C9 says there is no foam line, though T7 and T8 exist.
- `BOM-A.csv:27` pin lengths 15-16 / 29 mm; CAD 12.5-13 / 37.5 mm.
- Open items on the pitot route, foam line and STL files are already solved.

**Fix:** format weights from `cad_mass.json`, delete solved open items, regenerate. **Owner:** DBF-Combined source. **Confidence:** high.

### E3-22  Vx voltage is to be measured before anything is powered
Step D0 (`a_build_steps.py:602`) asks for the Vx pad voltage before servos are connected, but the first power-up is after E7 (`:851`), with the servos already soldered. **Fix:** add a bench step before E3b: FC alone, current-limited supply, set the jumper, read 8 V, unplug. **Status:** NEW. **Owner:** DBF-Combined source. **Confidence:** high.

### E3-23  No second try on tubes, wire or straps
R02 uses 0.89 of 1 m and R08 needs 0.95 m in one piece. Phase wire needs 5.26 m of the 6.10 m bought, less than one motor's redo (about 1.3 m). The aircraft uses both straps in the W08 pack, while `BOM-A.csv:12` says "1 on the aircraft + 1 spare". **Fix:** correct the W08 note, and add "dry-mark and have a second person check" before each tube cut. The crash reserve holds a tube set. No purchase. **Status:** NEW. **Owner:** DBF-Combined source. **Confidence:** high.

### E3-24  The wire inventory is not regenerated with the CAD
`tools/refresh.py:120` treats `wire_inventory.json` as an input and never remakes it. The stored file is from 2026-12-03. A re-run gives E-HRN-08 0.207 m against 0.2016 stored; exposed total unchanged. **Fix:** run `cad/wire_inventory.py` first in the `wire_table` target. **Status:** NEW. **Owner:** DBF-Combined source. **Confidence:** high.

### E3-25  STEP folder text is one design state behind
`A/cad/step/README.md:1-19` says D-272 and 134 parts. The files were regenerated 2026-12-21 with 137. **Fix:** write the design state and count from the generator. **Status:** NEW. **Owner:** DBF-Combined source. **Confidence:** high.

### NOTE

### E3-26  Jacobs Hall assumptions are not confirmed
Onyx feet at $0, foam on the ShopBot, PETG on Jacobs printers, and carbon in the waterjet are all assumed. **Status:** KNOWN OPEN in part. **Fix:** one email to Jacobs asking all four, before ordering T2 and R03. **Owner:** Dillon. **Confidence:** no Jacobs reply seen in the files I read.

### E3-27  Things that could be removed
TP-12 and R09 (E3-14), T8 (E3-2), the 0.5 mm silicone cord in R13, hand-typed numbers in the guide, and the stacked update notes in the strategy file. Standard 10x8 tube at $11.44 instead of the 3K tube at $14.50 (R16) would free about $13.49 across BOM and reserve. Check its real diameters and modulus first; I did not. **Status:** NEW. **Owner:** Dillon decision.

## 3. Checked and found sound

- 137 parts in the CAD, sequence gate and exported-model gate.
- Mass: the part table adds to 1,714.24 g, equal to `cad_mass.json` 1.71424 kg.
- CG: 22.96 mm with the pack forward, plus 270 g x 29 mm / 1,714 g = 4.57 mm, gives 27.53 mm.
- Sideways CG -3.57 mm against a 5 mm limit.
- CAD matches the parameters for span 0.95 m, arm 10x8, strut 8x6, rib 25x23, ground plane 340.5 mm and pack stop 29 mm.
- Exposed wire 0.607 strand-m; every exposed run has a stated reason.
- BOM and Order 1 arithmetic, tax included.
- Motor, prop, ESC, servo and pushrod quantities. Glass cloth and PETG amounts. T1 and T11 bars fit their blanks.
- ORDER-1 rows match their BOM rows in every shared field I compared.

Mass basis: motors, props, pack, servos, FC and GPS use vendor weights. Structure is calculated from CAD volume. Harness (87.1 g) and hardware (27.87 g) are estimated lumps, and W-1 (T-137) must weigh the motors and X-mounts.

## 4. Not covered

- The build-sequence gate was not re-run (over 30 minutes), and the exported-model gate re-run was stopped at 30 minutes. Their stored outputs were read.
- Flight, landing, FE, flutter and vibration were not run.
- About eight of the part drawings were opened, not all.
- Amazon, Zoro and RaceDayQuads prices could not be read by T-294, so they are not confirmed here.
- XT90, GPS and servo plug details were not checked against maker drawings.
