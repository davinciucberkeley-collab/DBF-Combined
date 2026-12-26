"""a_build_steps.py - the build-guide content of concept A, one record per step of a_assembly_plan.STEPS (same ids, same order as the
film stages in showcase/concept-a/render_build_a.py). PURE DATA (no imports): read by
    qp/A/make_build_guide_a.py   -> qp/A/BUILD-GUIDE-A.md  (the written guide, generated so that guide and film never drift)
    showcase/concept-a/render_build_a.py   -> the cards, callouts and fabrication beats of the build film (also runs inside Blender).

Labels: every number is either from the CAD (qp/A/cad/amodel/*.py, part masses from a_model.PARTS), BOM-A.csv, MASS-GATE.md,
review/QP-5/ARMS.md, review/QP-5/HARNESS-ENCLOSED.md, review/QP-4/FIXES2.md, or the K09-L BUILD-GUIDE.md (process practice, such as 24 h epoxy
cures: labelled "K09-L practice"), or it is marked EST. "-" means not in the repo.
Per step:
  id, title            step id of a_assembly_plan and a short title
  line                 the one-line instruction on the film card (<= 100 characters)
  tools                key tools / consumables for the card (<= 80 characters)
  check                the key check for the card (<= 92 characters)
  min                  hands-on time, minutes, EST (machine time such as printing is listed apart, see PRINT)
  cure                 dwell / cure after the step ('' = none)
  need                 extra consumables and tools for the guide (parts come from the plan and BOM-A automatically)
  make                 how to make the part(s) before fitting (guide)
  fit                  how to fit (guide)
  checks               checkpoints: measure, weigh, dry-fit, continuity, polarity (guide)
  safety               safety notes (guide)
  fab                  film make-it beat: dict(kind='tube'|'print'|'core'|'cut'|'lead'|'make'|'fit'|'thread'|'solder', pid, text, dims=[(part id, label)], orient='print orientation')
                       (kind 'thread' / 'solder' is not a separate beat: its text is the banner during the marker step's motion)
  chip                 optional banner dict(kind='thread', text) for the motion phase of a marker step that also has a make-it beat (B0)
  ghost                part ids the film draws see-through (x-ray) from the step card to the end of the step, so that a part hidden inside them
                       (a plug inside the spar) is visible; the moving / fitted parts of the step stay opaque. Restored after the step.
  callouts             film labels with leader lines: (target, label) with target = part id, wire edge id or ('pt', (x, y, z) in m, CAD frame)
  hold                 True = the film shows a checkpoint card after the step; cp = the card text (list of short lines)
"""

# ---------------------------------------------------------------------------------------------------------- common text
SAFETY_ALL = [
    'LiPo: charge, store and carry the pack in the LiPo pouch (BOM W03); keep it in the ammo can (W04) when not in use; never charge unattended.',
    'Props OFF whenever the pack is plugged in, until the flight card says otherwise. Every bench power-up with props off first.',
    'CNC router (ShopBot): only after the Jacobs ShopBot training and with the staff rules; dust collection on, eye and ear protection, never reach in while the spindle turns. XPS dust: vacuum, mask.',
    'Hot wire (backup only, D-203): XPS fumes. Cut with extraction or outdoors, never leave the wire powered, lowest current that cuts cleanly (K09-L BUILD-GUIDE Safety).',
    'Epoxy and CA: nitrile gloves, ventilation. No solvent glue and no ordinary CA on XPS (it melts the foam): epoxy or Foam-Tac (R07) only, test a drop on an offcut.',
    'Carbon dust: sand cut ends wet or with a mask and a vacuum; carbon dust is conductive, keep it off the electronics.',
    'Soldering only in the Jacobs Electronics Lab (studio 110) with extraction (SCHEDULE-A); heat-shrink with the lab heat gun.',
]

PRINT_RATE = 'EST 14-24 g/h (K09-L G3 PRINT-LIST rows 8, 13, 18)'

# ------------------------------------------------------------------------------------------------------------------ steps
S = []


def step(**kw):
    kw.setdefault('cure', '')
    kw.setdefault('need', [])
    kw.setdefault('make', [])
    kw.setdefault('fit', [])
    kw.setdefault('checks', [])
    kw.setdefault('safety', [])
    kw.setdefault('fab', None)
    kw.setdefault('callouts', [])
    kw.setdefault('ghost', [])
    kw.setdefault('hold', False)
    kw.setdefault('cp', [])
    S.append(kw)


# ============================================================ STAGE 1: wing core and spar
step(id='A1', title='Wing core on the bench',
     line='ShopBot the S5010 core (245 x 950 mm) in two halves; bond; CF bulkheads in; wet-lay the glass skin.',
     tools='ShopBot CNC + end mills, S5010 gauge, glass cloth, epoxy, nitrile gloves, squeegee',
     check='Core straight within 1 mm, no twist (EST); CAD 84.2 g without glue',
     min=600, cure='',
     need=['XPS foam (BOM R01): two slabs at least 960 x 280 x 15 mm (EST: each half is about 12 mm thick plus a skim cut); packing tape for the tips (C06); epoxy for the split line (T4, foam-safe); gauge material: the 1/8 in hardboard (C07), cut on the Jacobs laser cutter (EST)',
           'ShopBot time at Jacobs: ASSUMED available for foam (user, 2026-11-16, D-203), not yet confirmed with the staff; book the ShopBot training. CAM toolpaths for concept A are not generated yet: `-` (open item).',
           'Backup (D-203): if Jacobs does not allow foam on the ShopBot, hot-wire the core at workspace W from two laser-cut S5010 templates instead; the gear is not in BOM-A (K09-L lines G11 supply + Ni80 wire $46.01 and H05 bow + template stock $16.54, priced 2026-11-14 in `review/CLOSURE-ROUND-2026-11-14/COST-TRADE.md`): buy it only if the ShopBot is refused.',
           'Calipers (BOM G06), steel rule, digital scale, 0.1 g steps (BOM G07)'],
     make=['Section: the Selig S5010 coordinates are in `redesign/subsystems/wing/s5010.dat` (published, unscaled, 9.82 % t/c, D-193); scale to chord 0.245 m. Lower the airfoil datum 5.0 mm (D-194) so the 12 mm spar bore sits at mid-thickness: foam above / below the bore 6.3 / 5.6 mm. The split plane is z 0 (the bore axis), so each half is machined from a flat slab. CAM toolpaths are not generated for concept A: `-`.',
           'Each half, side 1 (the flat split face): a 12.7 mm (1/2 in) ball-nose groove 6.35 mm deep along y at x 60 mm, which gives the 12 mm spar 0.35 mm of epoxy clearance (EST). Side 2, after flipping the slab about the two registration pins: the airfoil surface (ball-nose finishing, stepover EST 1 mm so the scallops sand out) and the pockets and slots that open to that skin; hold the part on 2-3 mm tabs at the tips (EST). Cut a scrap half first (EST 1 h) to set feed and speed for XPS.',
           'Bond the halves: lay the 12 mm spar tube (R08), wrapped in packing tape as release, as an alignment rod in the lower groove, foam-safe epoxy thin on the split faces, close the upper half on the rod and weight it flat on the bench; pull the rod once cured. The bore is then the one the spar slides into in A2. Glue on the split line is lumped in WNG-001 (EST).',
           'The core ends at the elevon hinge line: the cove foot is at x 179.25 mm, the hinge at x 183.75 mm (CAD `cove_x`, `XH`), so the elevon (stage 5) is the 61.25 mm aft strip, machined in the same job and cut free along the cove line with a knife (EST).',
           'D-278 (T-143b, span 0.95 m): the core is 950 x 245 mm and the spar 950 mm; the tip panels |y| 403..475 mm get a fixed trailing-edge strip each (CAD `WNG-015-R/L`): cut two XPS pieces from the core offcut to the aft section (hinge line x 183.75 mm to the trailing edge, the nose on the slanted cove face down to x 179.25 mm), 72 mm long, bond them on the cove face with foam-safe epoxy outboard of the fin-node bulkhead (3 mm clear of it and of the glass skin end at |y| 400 mm), skin them with tape, no glass. EST mass about 1 g each; they must not touch the fin rib (to |y| 395.5), the damper housing or the elevon (to |y| 350 mm).',
           'D-279 (T-143e): one more strip of the same section, the centre strip (CAD `WNG-016`), 79 mm long (|y| <= 39.5 mm), cut from the same offcut and bonded on the cove face between the two elevons, 0.5 mm short of each elevon end line (|y| 40 mm), tape skin on all faces including both end faces, no glass; EST mass about 1 g. Fit it after the glass skin has cured and before the elevons (C2); the elevon inboard faces (|y| 40.5 mm) must stay clear of it.',
           'Shop cuts: cut from the WNG-001 drawing set only (qp/A/drawings/out).',
           'Pull cords (F15): before the skin goes on, lay a pull cord (an inner strand of the C11 paracord, EST 0.5 m) in each servo-lead groove, from the servo pocket to the slit at x 64 mm (right slit y +24 mm, left slit y -80 mm), with about 50 mm spare taped down at each end. The groove is 6.0 x 3.2 mm (CAD, D-198) and the lead ribbon 3.6 x 1.2 mm, so the lead pulls through after the skin is on (D0).',
           'Skin order: the glass goes on bare sanded foam for |y| <= 400 mm. Tape only the two tips (|y| over 400 mm), after the glass has cured. CAD part WNG-001 (84.2 g, T-335) is the foam (about 80.2 g) and the tape on the tips (4.0 g, EST); it has no tape under the glass and no glue in it. Weigh the glue on the first core. Tape films (tips: packing tape C06; hinge: DuBro 916, R17; thickness "—") and fillets are not drawn (T-022 Q2).'],
     fit=['T-077 p8 (D-226, torsion-cell landing path), BEFORE the skin: waterjet the six 0.5 mm CF bulkheads (BOM T2: centre WNG-013-R/L at y +-60.0..60.5 mm, the cell inside the skin from the LE to the cove; fin node FIN-005-R/L, two per side at |y| 369.5..370.0 and 396.0..396.5 mm, LE to x 176 mm) and the four 110 x 40 mm in-plane plates FIN-009 (cut all of these from qp/A/drawings/cut/T2-nest.dxf: the holes and slots are in the DXF and it needs no further trimming; of the two centre bulkheads only the right one has the servo slot, the left has a 4 mm hole). Cut the core into segments at the bulkhead stations (a 0.6 mm slot), bond the bulkheads in with flox (BOM T12 cotton flock + T4 epoxy). Lay the plates on the core over each fin node (upper and lower surface, x 58-168 mm, |y - 383| <= 20 mm). Then the skin: ply 1 over |y| <= 400 mm and plies 2 and 3 over |y| 52-400 mm (48 g/m2 glass, +-45 deg, BOM T3), with 2-ply 1080 tape laps 8 mm round every bulkhead edge. The lower openings (centre-node channel, flange slits) stay open for the cage dock (B1) and are taped over after it.',
          'Lay the finished core lower surface up on a flat bench, leading edge toward you. Nothing is fitted yet. Never lift a slotted core by its ends: lift with two hands under the root (K09-L SW-07 practice).'],
     checks=['T-077 p8: weigh the skinned core with its bulkheads and plates and log it against the CAD sum (core about 84.2 before glue, EST, + skin + plies 2 x 23.2 + centre bulkheads 2 x 4.0 + fin bulkheads 2 x 10.0 + plates and straps 2 x 9.2 g, EST lumps).',
             'Laser-cut S5010 gauge at three stations: thickness within 0.3 mm of the S5010 (EST tolerance); log the real trailing-edge thickness and the split-line step (sand flush).',
             'Dry-fit the 12 mm spar tube through the bore before the skin: it must slide without force. The CAD bore equals the tube OD (12.0 mm); a real foam bore needs a small oversize for the epoxy (EST 0.2 mm): cut a test bore in a scrap first.',
             'Weigh the bare bonded core and the glue used: expect about 80.2 g plus glue (CAD 84.2 g less 4.0 g of tip tape, EST). Write both numbers down.'],
     safety=['ShopBot: Jacobs training first, dust collection on, eye and ear protection; never reach in while the spindle turns.', 'Glass wet lay-up: nitrile gloves, ventilation, mask when cutting cloth or sanding.'],
     fab=dict(kind='core', pid='WNG-001', text='CNC  ShopBot, S5010 in two halves split at the spar bore, XPS 25 kg/m3, 950 x 245 mm; pockets machined; halves bonded'),
     callouts=[('WNG-001', 'Core: XPS, S5010, chord 245 mm, span 950 mm'),
               (('pt', (0.060, 0.475, 0.0), 'right'), 'Spar bore 12 mm at x 60 mm'),
               (('pt', (0.0, 0.0, -0.002), 'top'), 'Tray slot + bridge slot (shop cuts)')],
     hold=True, cp=['Core straight within 1 mm, no twist.', 'Spar tube slides in the bore without force.', 'Core: about 80 g plus glue (EST); weigh and record.'])

SPAR_HELP = 'Positions on the spar (CAD, D-270, D-278): the spar is 950 mm long and the wing centre line is half way along it, 475 mm from either end. The plugs sit at the centre line and 300 and 380 mm each side of it, so measured from the nearer spar end: centre plug 475 mm, strut-clamp plugs 175 mm, rib-saddle plugs 95 mm (to the plug centre).'
step(id='A2b', title='Cut and mark the spar (bench)',
     line='Cut the 12x10 spar to 950 mm; on the bench, mark the centre line (475 mm from each end) and the plug marks on the outside.',
     tools='tube cutter or saw, sandpaper, steel rule, fine marker, masking tape',
     check='Spar 950 mm +-1 mm; centre mark 475 mm from both ends; marks at 175 and 95 mm from each end',
     min=30,
     need=['1 x 12x10 CF tube, 1 m (BOM R08, 2 tubes in all); masking tape; steel rule', 'Before cutting: mark every piece on the tube and check the sum fits the tube.'],
     make=['Cut the spar to 950 mm (CAD `B`, tube 12x10, part WNG-002, 52.5 g). Cut square (wrap tape round the cut line, cut through the tape, sand the end flat).',
           SPAR_HELP,
           'Mark on the OUTSIDE of the tube with a fine marker and a steel rule from the right end: 95, 175, 475 mm; then from the left end: 95 and 175 mm. Check that the 475 mm mark is also 475 mm from the left end (the centre line).'],
     fit=['The plugs go in on the bench, into the bare spar (A3-A5), BEFORE the spar goes into the wing (A2): the plugs can then be pushed to measured depths and checked from both open ends.'],
     checks=['Spar 950 mm, both ends square.', 'Centre mark at 475 mm from both ends (+-1 mm).'],
     fab=dict(kind='tube', pid='WNG-002', text='CUT  12x10 carbon tube to 950 mm  (BOM R08); MARK the centre line 475 mm from each end', dims=[('WNG-002', 'cut 950 mm')]),
     callouts=[('WNG-002', 'Spar: CF 12x10, 950 mm, 52.5 g'),
               (('pt', (0.060, 0.0, 0.009), 'top'), 'Wing centre line: 475 mm from each spar end'),
               (('pt', (0.060, 0.475, 0.0), 'right'), 'Right end: measure every mark from here')])

step(id='A3', title='Centre plug into the spar (bench)',
     line='Push the centre plug into the bare spar from the right end with the pusher until its tape stop meets the spar end (465 mm).',
     tools='printer (PETG), pusher (wood dowel) with a masking-tape stop, epoxy, caliper',
     check='Tape stop at the spar end = plug centre on the 475 mm mark; plug OD 9.8 mm, 20 mm long; CAD 1.59 g',
     min=20, cure='epoxy: see A5 (cure all five plugs together)',
     need=['PETG (BOM R03). Print files: WNG-003-C.stl, WNG-004-R/L.stl, WNG-005-R/L.stl (qp/A/drawings/out/stl/, drawing WNG-003.pdf)',
           'Pusher: a straight wood dowel, 3/8 in or 8 mm, at least 600 mm long (BOM C07); not the strut offcut. Two wraps of masking tape on it are the depth stop.'],
     make=['Print WNG-003-C: PETG, 0.2 mm layer (G3 class A, K09-L PRINT-LIST): a tube 20 mm long, outside 9.8 mm (CAD radius 4.9 mm), bore 4 mm (CAD radius 2 mm). Mass 1.59 g is the CAD value (solid drawn volume x 1.27 g/cm3, T-335; a print with infill is lighter: weigh it). Orientation: axis up (EST). Print time EST about 5 min each (1.59 g at the K09-L print rates).',
           'All five spar plugs (WNG-003-C, WNG-004-R/L, WNG-005-R/L) are the same 9.8 x 20 mm shape, 1.59 g each.',
           'Depth stops (pusher tip to tape stop = spar end to the plug\'s near face = plug centre depth - 10 mm): 465 mm (centre plug), 165 mm (strut-clamp plugs), 85 mm (rib-saddle plugs).'],
     fit=['Thin epoxy round the plug outside, plug on the pusher tip, push it in from the RIGHT end until the tape stop touches the spar end: the plug centre is then on the 475 mm mark (the wing centre line). Pull the pusher straight out.'],
     checks=['The tape stop touches the spar end square (the pusher is straight in the tube).', 'Plug centre on the 475 mm mark: compare the tape-stop length with the outside mark before pulling the pusher out.'],
     fab=dict(kind='print', pid='WNG-003-C', orient='tube standing on its end, axis up (EST)', text='PRINT  PETG 0.2 mm  5 plugs 9.8 x 20 mm (WNG-003/004/005); pusher with a tape stop at 465 / 165 / 85 mm'),
     ghost=['WNG-002'],
     callouts=[('WNG-003-C', 'Centre plug: 475 mm from either end (wing centre line)'),
               (('pt', (0.060, 0.475, 0.0), 'right'), 'Pusher tape stop at the spar end: 465 mm')])

step(id='A4', title='Right plugs into the spar (bench)',
     line='From the right end: the strut-clamp plug to its stop (165 mm), then the rib-saddle plug (85 mm).',
     tools='pusher with tape stops at 165 and 85 mm, epoxy',
     check='Plug centres 175 mm and 95 mm from the right end (+-1 mm); CAD 1.59 g each',
     min=20,
     need=['2 printed plugs: WNG-004-R, WNG-005-R'],
     make=['Print WNG-004-R and WNG-005-R as A3 (PETG, 0.2 mm, 1.59 g each).'],
     fit=['Move the tape stop to 165 mm, push WNG-004-R in from the right end to the stop: its centre is 175 mm in (the strut clamp, 300 mm right of the centre line). Then the stop to 85 mm and WNG-005-R: centre 95 mm in (the rib saddle, 380 mm right of the centre line). Epoxy as in A3.'],
     checks=['Measure each depth with the rule against the outside marks before the epoxy sets.'],
     ghost=['WNG-002'],
     callouts=[('WNG-004-R', 'Strut-clamp plug: 175 mm from the right end'), ('WNG-005-R', 'Rib-saddle plug: 95 mm from the right end')])

step(id='A5', title='Left plugs into the spar (bench), cure',
     line='Same from the left end (stops 165 and 85 mm); check from both ends with a rod; cure 24 h.',
     tools='pusher, epoxy, steel rule',
     check='From each end a rod stops at 85 mm (the rib-saddle plug face); spar + 5 plugs CAD 59.6 g',
     min=25, cure='24 h epoxy cure (K09-L practice): do not load the spar until cured',
     need=['2 printed plugs: WNG-004-L, WNG-005-L'],
     make=['Print WNG-004-L and WNG-005-L as A3.'],
     fit=['Same as A4 from the LEFT end: WNG-004-L to the 165 mm stop (175 mm in), WNG-005-L to the 85 mm stop (95 mm in).'],
     checks=['Depth check from both ends: a rod pushed into each end stops on the outer plug face at 85 mm (+-1 mm). The 4 mm plug bores stay open.',
             'Spar + 5 plugs CAD sum: 52.5 + 5 x 1.42 = 59.6 g. Weigh it before the cure.',
             'Lay the spar on a straight edge: no bow over 950 mm (EST 1 mm).'],
     ghost=['WNG-002'],
     callouts=[('WNG-004-L', 'Strut-clamp plug: 175 mm from the left end'), ('WNG-005-L', 'Rib-saddle plug: 95 mm from the left end')],
     hold=True, cp=['Plugs at 475 / 175 / 95 mm from the ends (rod check from both ends).', 'Spar + plugs: CAD 59.6 g.', 'Cure the epoxy 24 h before A2.'])

step(id='A2', title='Spar with plugs into the core',
     line='T-077 p8: AFTER the cage dock (B1). Push the cured spar with its plugs from the right tip through the core bore, the bulkheads, the strut clamps and the centre-node sleeve; bond it.',
     tools='epoxy, mixing cups, gloves, steel rule',
     check='Spar ends flush with both core tips (+-1 mm): the plugs are then at their stations',
     min=45, cure='24 h epoxy cure (K09-L practice)',
     need=['The spar with its five bonded plugs (A2b-A5); epoxy (BOM R18 5 min for tacking, T4 for the bond); mixing cups, gloves, IPA, masking tape'],
     fit=['T-077 p8 (D-226): the spar goes in after the cage dock (B1): it passes the right fin bulkheads, the right centre bulkhead, the right strut clamp, the centre-node sleeve (12.3 mm bore: slip fit, NO epoxy in the sleeve), the left clamp and the left bulkheads. Flox the spar into the six bulkhead holes.',
          'Slide the spar through the bore from the right tip until its ends are flush with both core tips (950 mm spar in a 950 mm span): the plugs, fixed in the spar on the bench, are then under the centre node, the strut clamps and the rib saddles, and the 475 mm mark is on the wing centre line.',
          'Bond rule from the CAD: epoxy over |y| <= 0.20 m only. Mix epoxy, wet the bore over the centre 400 mm only, push the spar through, wipe squeeze-out.'],
     checks=['Spar axis parallel to the core leading edge within 1 mm over 950 mm (EST).', 'Spar ends flush with the core tips, within 1 mm (EST).'],
     safety=['Epoxy: gloves. Hold the core by the root while the spar goes in.'],
     callouts=[('WNG-002', 'Spar with 5 plugs inside (fitted on the bench)'),
               (('pt', (0.060, -0.475, 0.0), 'left'), 'Bonded over |y| <= 200 mm only')])

# ============================================================ STAGE 2: cage unit
step(id='B0a', title='Cut the cage tubes (bench)',
     line='Cut two 552.4 mm arm tubes, one 114.5 mm bridge and two 290.0 mm struts; sand every end square.',
     tools='tube cutter or hacksaw, sanding block, caliper, steel rule',
     check='Arm tubes 552.4 mm +-0.5 (25.0 g each); bridge 114.5 mm (8.6 g); struts 290.0 mm; ends square',
     min=30,
     need=['2 x 10x8 tubes of BOM R16 for the arm tubes (T-115 / D-272; one per 1 m tube; the bridge comes from the 16x14 fin-tube offcut, D-206); 2 x 8x6 struts (CF tube 8x6, T-077 p7 / D-225 resize; BOM R10, $8.50 each, RMRC; the 6x4.5 tube no longer fits); 12x10 tube (R08, second tube: offcut after the spar) for the 4 doublers and 3 mm carbon rod (R14) for the 5 pins'],
     make=['Before any carbon tube is cut: mark all its pieces on the tube and check the sum. R02 (1,000 mm) holds the two 387.4 mm fin tubes and the 114.5 mm bridge: 889 mm.', 'Arm tubes A and B: cut 2 x 552.4 mm (CAD `2 x R_M`; each runs motor cup to motor cup through the hub; 25.0 g each, CALC, 10x8). Bridge: cut 114.5 mm (CAD `BR_X1 - BR_X0` = 51.5 - (-63.0) mm, 8.6 g); sand a 0.8 mm x 45 deg chamfer on the outside of the end that goes into the hub, so it seats on the cone in the bore floor (D-207, hub FEA run d209).',
           'Doublers: cut 4 x 36 mm from the 12x10 tube (R08 second tube; 1.7 g each, T-115). Pins: cut 4 x 12.5-13.0 mm and 1 x 37.5 mm from the 3 mm rod (0.14-0.42 g). Struts: cut 2 x 290.0 mm (CAD `STRUT_S` to `STRUT_E`).',
           'Sand all cut ends wet or with a vacuum (carbon dust). Check each end with a square.'],
     checks=['Weigh the two arm tubes: 50.0 g (CALC from 1.6 g/cm3, EST; 12x10 was 61.2 g).', 'Slide a doubler over a scrap piece of arm tube: it must slide by hand (bore 10.2 mm drawn, the 12x10 stock ID is 10.0 nominal so ream or sand to fit; measure on arrival, EST).'],
     safety=['Carbon dust: mask, wet sanding.'],
     fab=dict(kind='tube', pid='CGE-002-A', text='CUT  2 arm tubes 552.4 mm, bridge 114.5 mm, 4 doublers 36 mm, 5 pins, 2 struts 290.0 mm', dims=[('CGE-002-A', 'cut 552.4 mm'), ('CGE-004', 'cut 114.5 mm')]),
     callouts=[('CGE-002-A', 'Arm tube: one 552.4 mm tube per diagonal, 25.0 g'), ('CGE-004', 'Bridge: 114.5 mm, 8.6 g, chamfered end')])

step(id='B0b', title='Machine the hub',
     line='Machine the hub from 6061-T6 bar (D-220 / D-221, mass from the CAD in PARTS: drawn solid, no pockets); stand it on the bench, aft face down. A PLA print of CGE-001.stl is the fit check first (T-080).',
     tools='knee mill (bores, pins), Tormach 440 (contour), caliper',
     check='Bores = measured tube OD + 0.2 mm, flats = ream + 2.0 mm (drawn 10 / 12 / 14). Bridge bore drawn 16 mm, reamed to the measured tube OD + 0.2 mm (about 16.2), 30 mm long to the collar mouth; the two strut bores the same way (drawn 8, about 8.2), with a 45 deg cone at its floor (D-206, D-207, D-220); weigh against the CAD mass 43.3 g (drawn solid)',
     min=240,
     need=['6061-T6511 bar, 2.00 x 2.50 in (50.8 x 63.5 mm) section, blank at least 63.5 x 50.8 x 110 mm for the drawn 58.5 x 107.8 x 47.7 mm hub (DRAWINGS-A.md CGE-001). BOM line T1: Zoro Select 61F2X2.5-12, 6061-T6511, $43.29 (page read 2026-11-22, T-087 / D-235); thickness 50.8 -0.61 = 50.19 mm min, 2.49 mm over the hub. PLA for the fit-check print (Jacobs Prusa). Print file: CGE-001.stl (qp/A/drawings/out/stl/)'],
     make=['Machine CGE-001 (CAD: two octagonal sleeves 14 mm across flats over s +-32 mm, 37.5 x 20 x 20 mm centre block on the bridge axis to the tray face with 3 mm edge radii, 24 x 24 mm collar to x -33 (bridge bore 30 mm), junction radii 1.0 / 0.9 mm, 0.5 mm chamfers at the sleeve mouths and lead exits, 16 mm bridge bore with a 0.8 mm x 45 deg cone at its floor, two strut sockets, tray flange). Lightening pockets, cross-pin holes, scrim barrier: not drawn, sizes "-". Cutter list "-" (a 2 mm end mill for the 1 mm radii).',
           'Drawn bores: tube bores 10.0 mm, doubler counterbore 12.0 mm (s 11..32). TEAM DECISION D-289: final ream = measured tube OD + 0.2 mm (about 10.2 mm, and 12.2 mm over s 11..32), size taken from coupon TP-4 / C-5. Mill the sleeve flats LAST, to final ream + 2.0 mm (14.2 mm at a 12.2 mm ream), so the wall at the flats stays at the 1.0 mm minimum of D-220. Ream: bridge bore to the measured bridge tube OD + 0.2 mm (drawn 16.0, about 16.2; the same rule as the other tube bores, D-292) with a 45 deg corner (D-206), the two strut sockets to the measured strut tube OD + 0.2 mm (drawn 8.0, about 8.2, D-292), lead exit holes 4.8 mm, pin holes 3.0 mm, the two pin access holes from the block front (tube B pins).'],
     checks=['Dry-fit a scrap of tube in each bore, struts included; weigh the hub against the CAD mass (43.3 g).', 'Fit-check the PLA print on the tubes, bridge and struts before cutting metal.'],
     fab=dict(kind='print', pid='CGE-001', orient='fit-check print only (flight part machined)', text='MACHINE  6061-T6  CGE-001 (fit-check print CGE-001.stl, qp/A/drawings/out/stl/)'),
     callouts=[('CGE-001', 'Hub: machined 6061, 43.3 g CAD (CGE-001.stl is the fit-check print)')])

step(id='B0c', title='Arm tube B through the hub',
     line='Slide arm tube B through its sleeve and the block; bond it over the 48 mm of sleeve.',
     tools='epoxy, mixing stick, wipes, caliper',
     check='Tube centred: 276.2 mm each side of the hub axis (+-0.5)',
     min=20, cure='24 h epoxy cure (K09-L practice) before the pins and the other tube',
     fit=['Dry-fit first. Coat the tube lightly over the middle 60 mm, slide it through its sleeve (it enters from the LL end), centre it 276.2 mm each side. Wipe the squeeze-out from the exit holes.'],
     checks=['Tube B holds LR and UL: its axis is at x +6.5 mm from the hub axis, 34.4 deg from the y axis (CAD).'],
     fab=dict(kind='fit', pid='CGE-002-B', text='FIT  arm tube B through the hub sleeve, epoxy'),
     callouts=[('CGE-002-B', 'Arm tube B: one tube, LR to UL')])

step(id='B0d', title='Pins in tube B',
     line='Push the two 3 mm pins (LR, UL) in along x from the nose side through the block, the sleeve and the tube.',
     tools='epoxy, an M3 screw (turn it through the holes to clean them), wipes',
     check='Pins sit 1.5 mm into the far sleeve wall; CAD 0.14 g each',
     min=20,
     fit=['These two pins lie behind the block, so they go in through 3 mm access holes in the block front face (the CAD note: left open, epoxy-seal them after). Coat each pin, push it in until it stops, wipe.'],
     checks=['Pin ends flush inside the sleeve: not through the tube bore (the bore carries the leads).'],
     fab=dict(kind='fit', pid='CGE-010-LR', text='FIT  2 pins 3 mm x 12.5 mm, epoxy'),
     callouts=[('CGE-010-LR', 'Pin LR, s +8 mm'), ('CGE-010-UL', 'Pin UL, s -8 mm')])

step(id='B0e', title='Arm tube A through the hub',
     line='Slide arm tube A through its sleeve and the block; bond it.',
     tools='epoxy, wipes, caliper',
     check='Tube centred: 276.2 mm each side of the hub axis; 1.0 mm clear of tube B in x',
     min=20, cure='24 h epoxy cure (K09-L practice)',
     fit=['Same as B0c for tube A (UR and LL); it lies 13 mm ahead of tube B, 1 mm clear of it where the tubes cross.'],
     checks=['Sight along x: the two tubes cross at the hub axis, 34.4 deg to the y axis (mirror images).'],
     fab=dict(kind='fit', pid='CGE-002-A', text='FIT  arm tube A through the hub sleeve, epoxy'),
     callouts=[('CGE-002-A', 'Arm tube A: one tube, UR to LL')])

step(id='B0f', title='Crossing pin and tube A pins',
     line='Push the 37.5 mm crossing pin and the two tube A pins (UR, LL) in along x from the nose side.',
     tools='epoxy, wipes',
     check='Crossing pin through both tubes and the block; CAD 0.42 g, tube A pins 0.15 g each',
     min=25,
     fit=['The crossing pin (y = z = 0) goes through tube A, the block and tube B; it is flush with the front of the sleeve and ends in the aft sleeve wall. The UR and LL pins are 13 mm, flush with the front of the sleeve. Coat, push in, wipe.'],
     fab=dict(kind='fit', pid='CGE-010-C', text='FIT  crossing pin 3 mm x 37.5 mm + 2 pins 3 mm x 13 mm, epoxy'),
     callouts=[('CGE-010-C', 'Crossing pin through both tubes'), ('CGE-010-UR', 'Pin UR')])

for _k, (_st, _tb, _s) in enumerate((('UR', 'A', 'UR'), ('LL', 'A', 'LL'), ('LR', 'B', 'LR'), ('UL', 'B', 'UL')), 1):
    step(id='B0g%d' % _k, title='Doubler %s' % _st,
         line='Slide doubler %s over the tube %s end into the sleeve counterbore (s 11 to 32 mm); bond.' % (_st, _tb),
         tools='epoxy, wipes', check='Doubler s 11-32 mm; its 4.8 mm hole lines up with the exit hole; CAD 1.7 g',
         min=15, cure='24 h epoxy cure after the last doubler' if _k == 4 else '',
         make=['Before bonding: measure the doubler stock ID and the arm OD (vendor tolerances "-"). The doubler must slide on with about 0.1 mm epoxy gap (CAD bore 10.2 mm): sand / hone the doubler ID with 240-grit on a 9.5 mm rod until it slides on, keeping the wall >= 0.85 mm (stock 1.0 mm; D-272 review M4). If the wall would drop below 0.85 mm, stop and tell the engineering team.'] if _k == 1 else [],
         fit=['Coat the tube from s 11 to 32 mm, slide the 12x10 doubler on from the %s end until it stops in the sleeve counterbore. Line its 4.8 mm hole up with the hole in the tube (fish wire or a 4.5 mm rod through both); wipe.' % _st],
         checks=['The 4.8 mm hole is open through tube, doubler and sleeve (put the fish wire through).'],
         fab=dict(kind='fit', pid='CGE-009-' + _st, text='FIT  doubler %s over the tube end, epoxy' % _st),
         callouts=[('CGE-009-' + _st, 'Doubler %s: 12x10 carbon, 1.7 g' % _st)])

step(id='B0h', title='Bridge into the boss',
     line='Push the bridge forward into the hub bore from aft until its chamfered end meets the conical floor; bond.',
     tools='epoxy, wipes', check='Bridge end seated on the bore floor cone; 114.5 mm tube, 8.6 g', min=15, cure='24 h epoxy cure',
     fit=['Coat the first 30 mm of the bridge (the bore depth), push it in from aft until it stops. The tube end is chamfered 0.8 mm x 45 deg to match the cone in the bore floor.'],
     fab=dict(kind='fit', pid='CGE-004', text='FIT  bridge into the hub bore, epoxy'),
     callouts=[('CGE-004', 'Bridge: bonded 30 mm in the hub, seated on the floor')])

for _k, (_st, _tb) in enumerate((('UR', 'A'), ('LL', 'A'), ('LR', 'B'), ('UL', 'B')), 1):
    _spin, _lean, _side = ('clockwise', 'counter-clockwise', 'right') if _st in ('UR', 'LL') else ('counter-clockwise', 'clockwise', 'left')
    step(id='B0i%d' % _k, title='Motor cup %s' % _st,
         line='Print the cup; slide it onto the tube %s end (25 mm); bond it, motor axis canted 17 deg.' % _tb,
         tools='printer (PETG), epoxy, protractor', check='Cup 14.96 g; cant 17 deg (D-189), motor top leans %s from above in hover' % _lean, min=15,
         need=['PETG (R03). Print file: CGE-003-UR.stl (qp/A/drawings/out/stl/): print it four times, all four cups are the same part'] if _k == 1 else [],
         make=['Print CGE-003 SOLID: 100 % infill (rectilinear), 4 perimeters, 0.2 mm layers, PETG (T-135 N-M2: the D-272 cup FEA, T115_cup_fea.md l.124, models the cup as solid isotropic PETG against the 20 MPa EST allowable, so only a solid print is analysed; a lighter infill is not allowed until it is analysed). Sleeve (arm axis) vertical, motor plate standing as a wall (D-272, T115_cup_fea.md: interlayer 0.63 in the S2 strike; plate-flat gave 1.06). Weigh it: 14.96 g CAD, reject a cup under 14.2 g (under 95 %: not solid).'] if _k == 1 else [],
         fit=['Slide the cup on until the tube end meets the plate. Cant 17 deg (CAD `CANT`, D-189). The cup is the same part at all four stations: the lean comes from how you turn it on the tube. Seen from outboard along the arm, every propeller leans the way its own reaction torque pushes the airframe; UR is the mirror of UL, LL the mirror of LR.', '%s: %s prop, so the top of the motor axis leans %s as seen from above in hover (nose up). Looking from the motor end toward the hub, nose up, it leans to your %s (CALC from that rule). Check 17 deg with a protractor; epoxy. The motors go on in B1a.' % (_st, _spin, _lean, _side)],
         fab=dict(kind='print' if _k == 1 else 'fit', pid='CGE-003-' + _st, orient='sleeve (arm axis) vertical, motor plate standing as a wall (D-272)', text='PRINT  PETG SOLID (100 % infill)  CGE-003-UR.stl x 4 (qp/A/drawings/out/stl/)' if _k == 1 else 'FIT  cup %s on the tube end, epoxy' % _st),
         callouts=[('CGE-003-' + _st, 'Motor cup %s: 15.0 g, solid' % _st)])

for _k, (_s, _n) in enumerate((('R', 'right'), ('L', 'left')), 1):
    step(id='B0j%d' % _k, title='Strut %s' % _n,
         line='Push the %s strut into its hub socket along its own axis; bond.' % _n,
         tools='epoxy, wipes', check='Strut 32 mm deep in the socket; CAD 10.2 g (8x6 x 290.0 mm x 1.6 g/cm3)', min=10, cure='24 h epoxy cure after the last strut' if _k == 2 else '',
         fit=['Coat the first 30 mm of the strut, push it into the hub strut socket (the socket axis is the strut axis, 64.2 deg to x; drawn 8 mm, reamed to the measured tube OD + 0.2 mm, D-292), wipe. The clamp on the far end goes on in B1.'],
         fab=dict(kind='fit', pid='CGE-005-' + _s, text='FIT  %s strut into the hub socket, epoxy' % _n),
         callouts=[('CGE-005-' + _s, 'Strut %s' % _s)])

step(id='B0m', title='Motors on their X-mounts, leads extended (bench)',
     line='Screw each X2216 to its X-mount; splice an 18 AWG extension onto each of its 3 leads; heat-shrink.',
     tools='hex key, threadlocker, soldering station (Jacobs EL), heat-shrink, strippers, rule',
     check='Each motor: 3 spliced leads, splices 30 mm overlap, heat-shrunk, outside the tube bore; screws threadlocked',
     min=90, cure='',
     need=['4 x SunnySky X2216 V3 880KV (BOM P01; each box: motor, X-mount + countersunk M3 screws); 18 AWG ETFE wire M22759/32-18 (W07, 5.4 m in all); heat-shrink (W05); threadlocker (W06)'],
     make=['Motors (T-083): screw each X2216 to its X-mount with the 4 supplied countersunk M3 (the 19 mm pair and the 16 mm pair; heads flush in the mount countersinks, about 2 mm of thread in the 2.8 mm deep base holes; threadlocker).',
           'Phase-lead extensions (T-083): each X2216 has only 100 mm of lead (SunnySky drawing; gauge not stated, "-") and the route to the ESC pads is about 0.5 m (wire_inventory.json), so splice an extension of about 0.42-0.46 m onto each of the 12 strands (3 x 18 AWG ETFE per motor; 30 mm splice overlap, heat-shrink; the CAD lumps the splices in HRN-001). The splices sit within the first 100 mm, outside the tube bore (EST).'],
     fit=['Nothing is fitted to the frame yet: the motor with its mount and its long leads is the unit that is threaded in B0k.'],
     checks=['Tug each splice (about 20 N by hand, EST): no movement; heat-shrink fully over the joint.'],
     safety=['Soldering only in the Jacobs Electronics Lab with extraction.'],
     fab=dict(kind='make', pid='PRP-001-UR', text='FIT  X2216 on its X-mount (4 x M3 countersunk, threadlocker)  |  SOLDER  3 extensions of 18 AWG, 0.42-0.46 m, heat-shrink'),
     callouts=[('PRP-001-UR', 'X2216 880KV: 100 mm stock leads + 18 AWG extensions'), ('PRP-006-UR', 'X-mount: 4 x M3 countersunk, threadlocker')])

step(id='B0k', title='Thread the motor leads (bench)',
     line='Motor on its mount (B0m) held at the arm tip: feed its 3 leads through the cup, tube bore and the 4.8 mm exit hole.',
     tools='fish wire / thread, 18 AWG ETFE wire, tape',
     check='Each bundle comes out of its exit hole at s 18 mm with free ends long enough for the ESC pads',
     min=90, cure='',
     need=['18 AWG ETFE wire M22759/32-18 (19/30 tinned copper, finished OD 1.52 mm; the new phase-wire line W07, AM-071 M-4) for the extensions; heat-shrink (W05); fish wire or a long thread'],
     make=['The motors are on their X-mounts with their extensions spliced on (B0m).'],
     fit=['THREAD, on the bench, before the motors are bolted to the cups (B0m: motor already on its X-mount, extensions spliced on): hold the motor and mount at the arm tip, the leads leave the can sideways at the base end; turn them toward the cup over a 4 mm bend (about 8 mm of each lead stays outside, wire_inventory) and push them through the 4.8 mm lead hole 18 mm outboard of the motor axis, the collar and the tube bore (about 270 mm), out of the 4.8 mm exit hole at s +-18 mm. The exit is on the +t face for the upper arms and the -t face for the lower arms (D-202 CAD note). Keep the bend radius at the collar and at the exit at 4 mm or more. Lay the free ends flat along the tube; they are fished through the hub conduits in B2c.',
          'Use a fish wire pulled through the tube: tape the three lead ends to its tip. The bundle fills 9.7 % of the tube bore (HARNESS-ENCLOSED s2).'],
     checks=['Pull test: the bundle slides freely both ways with two fingers; a tight bundle in a 4 mm bend is a stop.',
             'Weigh the parts against the CAD: hub 43.3 g, cup 14.96 g, clamp 7.57 g, centre node 36.8 g, tray 14.5 g (+-15 %, EST; clamp and tray are solid drawn volume, T-335: a print with infill is lighter).'],
     safety=['Pull wires by the bundle, not by a single strand.'],
     fab=dict(kind='thread', pid='CGE-002-A', text='THREAD  3 leads per motor through the cup collar, the tube bore and the exit hole'),
     chip=dict(kind='thread', text='THREAD  3 leads per motor through the cup collar, the tube bore (258 mm) and the 4.8 mm exit hole'),
     callouts=[('E-HRN-02', 'Motor leads: through the tube bore, out of the exit hole')])

step(id='B1a', title='Motor mounts on the cups (bench)',
     line='Bolt each motor X-mount to its cup plate: 4 x M3x14 from the front, nyloc behind, leads toward the lead hole.',
     tools='hex key, 5.5 mm nut driver, paint marker',
     check='4 screws per mount, nylocs fully on, paint mark across each head',
     min=40,
     need=['16 x M3x14 socket-head + 16 x M3 nyloc (fastener lump R05); no threadlocker on the printed cups'],
     fit=['Bolt the mount to the cup plate, arms on the plate diagonals and the motor leads pointing outboard (+y, toward the lead hole): 4 x M3x14 from the front through the mount and the plate, nyloc nuts behind the plate at |y|, |z| 12 mm; pull the lead slack back through the tube as the motor comes down onto the cup.'],
     checks=['Paint mark across each screw head and the mount (ARMS s4: loosening under 1P is the realistic fatigue risk).'],
     fab=dict(kind='fit', pid='PRP-006-UR', text='FIT  X-mount on the cup plate: 4 x M3x14 + nyloc, paint mark'),
     callouts=[('PRP-006-UR', 'X-mount: 4 x M3x14 + nyloc to the cup'), ('CGE-003-UR', 'Motor cup plate'), ('PRP-001-UR', 'X2216 880KV, 67.5 g')])

step(id='B1b', title='Props dry-fit (bench)',
     line='Dry-fit adapter, prop, washer, M5 nyloc; mark the direction; take off and bag.',
     tools='hex keys, 8 mm wrench, tape to mark the direction, bags',
     check='Props: UR + LL = MRP clockwise; UL + LR = MR counter-clockwise (seen from thrust side)',
     min=30,
     need=['APC 9x4.5MR/MRP 4-pack (P02: 2 x MR + 2 x MRP); 4 x M5 nyloc (R05; the supplied bullet nut is not used)'],
     fit=['Dry-fit only, no threadlocker: put the SunnySky adapter on the bell top (3 x M2 on Phi 12, over the Phi 9 boss), then the prop with its adapter ring, the Phi 14.8 washer and an M5 nyloc on top (2.9 mm of stud past the nut). Direction: BOM P02: APC 9x4.5MR (standard) turns counter-clockwise and 9x4.5MRP (reverse) clockwise, seen from the thrust side. CAD: UR and LL are MRP (CW), UL and LR are MR (CCW).', 'Then mark each prop and arm, take the props and adapters off and bag them. Final fit, with threadlocker on the adapter screws, is in E7 after the first power-up and the motor-direction check.'],
     checks=['Spin each prop by hand: no rub on the arm (check the wing after docking, E7).'],
     safety=['Never fit a prop with the pack plugged in.', 'Mark the prop direction on each arm with tape.'],
     fab=dict(kind='fit', pid='PRP-002-UR', text='DRY-FIT  adapter, prop, washer, M5 nyloc; mark; take off and bag  |  UR + LL = MRP, UL + LR = MR'),
     callouts=[('PRP-002-UR', 'MRP: clockwise (UR, LL)'), ('PRP-004-UR', 'Adapter: 3 x M2 on the bell'), ('PRP-005-UR', 'M5 nyloc on the stud')])

step(id='B1', title='Cage unit: motors, dock',
     line='Dock the finished cage unit (motors on, props off) on the wing from below; bond the centre node.',
     tools='hex key, caliper, epoxy (clamps)',
     check='Arm marks: UR + LL = MRP clockwise; UL + LR = MR counter-clockwise (from thrust side)',
     min=90, cure='24 h epoxy cure (K09-L practice) of the clamp bonds on the spar',
     need=['4 x SunnySky X2216 V3 880KV short shaft (BOM P01; each box: motor, X-mount + countersunk M3 screws, prop adapter + washer, bullet nut, per the RMRC / SunnySky pages); 16 x M3x14 socket-head + 16 x M3 nyloc (X-mount to cup, B1a) from the fastener line R05; lay-up epoxy (T4) for the two clamps'],
     make=['The mounts are bolted to the cups (B1a). The props were dry-fitted and marked (B1b) and are off now; they go on for good in E7.'],
     fit=['T-077 p8 (D-226): on the bench, bond the machined 6061 centre node CGE-006 on the bridge end (24 mm socket, epoxy; Tormach part, drawing CGE-006). Dock the cured cage unit from below BEFORE the spar (30 mm path, CAD): the centre-node sleeve, its socket boss and its two end flanges rise into their open-below core channels, each flange 0.2 mm inboard of its centre bulkhead; the strut clamps rise into their slots. Inject epoxy into the flange-to-bulkhead gaps (two 2 mm holes per flange, EST practice) and tape the lower-skin openings over. The clamps are bonded to the spar in A2.',
          'The frame was built, bonded and cured on the bench in B0a-B0k; only the two clamps are bonded to the spar here.'],
     checks=['Prop direction check: motor direction is set in the ESC; with props OFF spin each motor once the ESC is soldered (E6) and swap two phase leads if it is wrong (EST).',
             'Weigh the cage unit (CAD sums, D-202): hub 43.3 + 2 arm tubes 50.0 + 4 doublers 6.8 + 5 pins 1.0 + 4 cups 59.8 + bridge 8.6 + 2 struts 20.4 + 2 clamps 15.1 + centre node 36.8 = 241.9 g without motors and props. At this point the props are off: motors 270.0 + X-mounts with bolts 36.8 = 306.8 g more. Props, adapters and M5 nyloc (64.2 g) go on for good in E7. Masses from the CAD part table; accept +-10 % (EST).',
             ],
     safety=['Never fit a prop with the pack plugged in.', 'Mark the prop direction on each arm with tape before the unit is docked.'],
     callouts=[('CGE-007-R', 'Strut clamp (spar goes through in A2)'), ('CGE-006', 'Centre node: machined 6061, on the bridge')],
     hold=True, cp=['Prop marks on the arms: UR + LL = MRP clockwise; UL + LR = MR counter-clockwise (seen from the thrust side).',
                    'X-mount to motor screws threadlocked; X-mount to cup screws: nyloc and paint mark.', 'Cage bonds cured 24 h before it takes load.'])

# ============================================================ STAGE 3: saddles, raceways, tray, dampers
# T-077 p8 (D-226): step B2 (printed rib saddles) is withdrawn: the fin-node bulkheads and plates are built into the core in A1.

step(id='B2a', title='Phase-lead raceways',
     line='Print both raceways; lower each into its foam groove from above (before the tray).',
     tools='printer (PETG), bench dry-fit, no glue yet',
     check='Raceway seats in the groove without force; weigh: CAD 1.91 g each',
     min=20,
     need=['PETG (R03; BOM W07 note: the raceway and conduits come from the R03 spool, about 6 g). Print file: HRN-003-R/L.stl (qp/A/drawings/out/stl/)'],
     make=['Print HRN-003-R/L: closed channel, 0.6 mm walls, outer 9.6 x 6.6 mm, interior 8.4 x 5.4 mm, x -58.2 to 22.5 mm (HARNESS-ENCLOSED D-199.1; 1.91 g each, drawn volume, T-335). Wall basis is EST (as the bay cover); orientation `-` (EST: flat on its wide side).'],
     fit=['Lower each raceway from above through the slot in the hub pad flange into its foam groove (x 0-22.5 mm, |y| 14-24 mm). Two lanes: y 17 mm (upper-arm bundle) and y 21 mm (lower-arm bundle).'],
     checks=['Dry-fit: the raceway slides into the groove with a 0.2 mm clearance. Do not bond until the leads are threaded (B2c).'],
     fab=dict(kind='print', pid='HRN-003-R', orient='flat on its wide side (EST)', text='PRINT  PETG  HRN-003-R/L.stl x 2 (qp/A/drawings/out/stl/)'),
     callouts=[('HRN-003-R', 'Raceway: 0.6 mm wall, 1.91 g'), ('HRN-003-L', 'Raceway L')])

for _k, (_st, _d) in enumerate((('UR', 'lower from above'), ('UL', 'lower from above'), ('LR', 'raise from below'), ('LL', 'raise from below')), 1):
    step(id='B2b%d' % _k, title='Hub conduit %s' % _st,
         line='Print conduit %s; %s onto its sleeve and its raceway window.' % (_st, _d),
         tools='printer (PETG), caliper', check='Conduit docks over the 4.8 mm exit hole and on the raceway window; CAD 0.8-1.3 g', min=15,
         need=['PETG (R03). Print file: HRN-004-UR/UL/LR/LL.stl x 4 (qp/A/drawings/out/stl/; the four differ)'] if _k == 1 else [],
         make=['Print HRN-004 x 4: 0.6 mm wall tunnel (D-202: chimney over the exit hole, aft run, sideways step, drop / rise column), 0.8-1.3 g each (EST basis).'] if _k == 1 else [],
         fit=['Move the conduit toward the tube along the exit-hole axis (40 mm): its floor hugs the sleeve and its column lands on the raceway wall round the window (x -53 mm). Keep the lead ends out of the way. Bond.'],
         checks=['The conduit mouth lines up with the 4.8 mm exit hole: put the fish wire through it.'],
         fab=dict(kind='print' if _k == 1 else 'fit', pid='HRN-004-' + _st, orient='on its side (EST)', text='PRINT  PETG  HRN-004-UR/UL/LR/LL.stl x 4 (qp/A/drawings/out/stl/)' if _k == 1 else 'FIT  conduit %s on the sleeve, epoxy' % _st),
         callouts=[('HRN-004-' + _st, 'Conduit %s: 0.6 mm wall' % _st)])

step(id='B2c', title='Thread the phase leads to the ditch',
     line='Fish the 12 strand ends through the conduit, raceway and foam ditch; leave them out at x 29 mm.',
     tools='fish wire, tape, 18 AWG ETFE wire only if a lead is short',
     check='3 leads per motor, no kink; free ends out at x 29 mm (CAD)',
     min=60, cure='',
     fit=['Feed the free ends of the 12 phase strands (from B0k) through their hub conduit, the raceway and the foam ditch. Fish-thread from the ditch end. The free ends stay out at x 29 mm for the ESC pads (E6).',
          'Bundle path in the CAD: arm bore 264 mm, conduits + raceway 111 mm, ditch 10 mm, then 71-85 mm under the bay cover (HARNESS-ENCLOSED D-199).'],
     checks=['Each motor: three strands, same colour order at both ends (mark each lead with tape).', 'Minimum bend radius 4 mm (HARNESS-ENCLOSED D-199.1).'],
     fab=dict(kind='thread', pid='CGE-001', text='THREAD  3 leads x 4 motors through conduit, raceway, ditch'),
     callouts=[('HRN-003-R', 'Raceway'), ('E-HRN-02', 'Leads threaded through the hub conduit and the raceway')])

step(id='B3', title='Pack tray',
     line='Lower the printed tray into the core slot; bond it to the hub aft face.',
     tools='epoxy, clamps or tape, caliper',
     check='Tray sits flat on the hub pad, raceways not pinched; CAD 14.5 g',
     min=30, cure='1 h to hold, 24 h epoxy cure (K09-L practice)',
     need=['PETG (R03). Print file: CGE-008.stl (qp/A/drawings/out/stl/)'],
     make=['Print CGE-008: one part, 73 x 112 mm plate (x -54.0 to +19.2 mm, D-267, T-335), 1.2 mm floor with ribs, integral rear lip at the aft trim end. The pack can sit from the forward stop to 37 mm aft of it (mechanical end, the rear lip; CAD `TRIM`, T-335; was 29 mm). It flies against the foam block of step E3i, 35 mm aft of the forward stop (`TRIM_FLY`, nominal, EST, set at the weigh-in); floor basis EST (D-194).'],
     fit=['Lower the tray from above into the core tray slot (x -10 to 22.5 mm). Bond it to the pad flange on the hub aft face (59 mm of bond width after the raceway slots, D-199: open item, coupon not run).'],
     checks=['The raceway must not be pinched: the tray plate underside sits on the raceway top (z 6.0 mm).'],
     fab=dict(kind='print', pid='CGE-008', orient='plate flat on the bed (EST)', text='PRINT  PETG  CGE-008.stl (qp/A/drawings/out/stl/)'),
     callouts=[('CGE-008', 'Pack tray: one printed part, 14.5 g')])

step(id='B4', title='Hinge damper units',
     line='Assemble each damper, fill it with 40,000 cSt silicone (Flash Point FPR040000), set it in its core notch at the elevon tip.',
     tools='printer, syringe, 40,000 cSt silicone (Flash Point FPR040000), wipes',
     check='Rotor turns with a slow, even drag; no fluid leaks after 10 min; CAD 2.0 g + 0.5 g',
     min=60, cure='',
     need=['Silicone damping fluid 40,000 cSt, Flash Point FPR040000 (BOM R12, EST, about 0.6 g per unit), seal strip about 1 mm thick cut from the silicone sheet (S1), PETG (R03), syringe (EST), paper towels'],
     make=['Print WNG-009-R/L stator (housing OD 12.7 mm, bore 11.1 mm, pin OD 8.9 mm; 2.0 g with fluid) and WNG-010-R/L rotor (sleeve OD 10.0 mm, wall 0.5 mm, 17 mm long, flange 11.2 mm; 0.5 g): PETG (CAD `DMP_*`, FIXES2). The gap each side is 0.30 mm; print fit is the risk: sand the sleeve until it slides.',
           'Fill: put about 0.6 g of silicone fluid (BOM R12) in the housing, push the rotor sleeve in (it displaces the fluid up the gap), seal the end with the silicone strip cut from the S1 sheet.'],
     fit=['Set each damper unit into its core notch at the elevon tip from aft (the notch is open aft; 30 mm travel), before the ribs (C1). The CNC-cut notch sets the axis on the hinge line: the housing (OD 12.7 mm, 18.3 mm long, CAD `DMP_*`) bottoms on the notch floor and its end disc on the outboard notch wall.',
          'Bond: thickened epoxy (epoxy + cotton flock, BOM T12) on the housing OUTSIDE only (about 7.3 cm2, the full housing surface, CAD), pressed into the notch; tape it down while it cures. No epoxy near the open end or the rotor: the rotor must turn. The rotor flange (Phi 11.2 mm, about 1.0 cm2) is bonded on the elevon tip face in C2.',
          'Line-up check before the cure: lay a straight edge along the hinge line (the cove foot / tape hinge line, x 183.75 mm): the rotor flange centre sits on it (EST +-0.5 mm).'],
     checks=['Turn the rotor by hand: smooth, with drag, no stick. EST damping c = 3.29e-3 N m s/rad per elevon (D-283: 40,000 cSt fluid = 2.88e-3 of the 35,000 cSt D-271 value x 40,000 / 35,000, c proportional to viscosity; 3.2 x the 1.03e-3 of D-188 is 3.29e-3 / 1.03e-3 = 3.2); the value is measured by test TP-22 (hinge damper). The fluid is thick: fill with the syringe slowly and let the air out before the O-ring seal.', 'Leave the damper upright 10 min on a tissue: no fluid mark.'],
     safety=['Silicone fluid makes floors slippery and ruins epoxy bonds: keep it off bond surfaces (wipe with IPA).'],
     fab=dict(kind='print', pid='WNG-009-R', orient='axis up (EST)', text='PRINT  PETG  WNG-009-R/L, WNG-010-R/L; FILL 40,000 cSt silicone (FPR040000)'),
     callouts=[('WNG-009-R', 'Damper stator, fluid filled, 2.0 g'), ('WNG-010-R', 'Rotor: sleeve + flange, 0.5 g'),
               ('WNG-009-L', 'Left damper')],
     hold=True, cp=['Rotor turns with an even drag.', 'No fluid on the bond faces.', 'Tray bond and raceway must be cured before stage 4.'])

# ============================================================ STAGE 4: fin ribs, rib fairings
step(id='C1', title='Fin ribs',
     line='Cut two 25x23 carbon ribs to 215.5 mm (T-077 p8, D-226); push each in from aft between its two fin bulkheads; flox; strap.',
     tools='tube cutter, sandpaper, epoxy, calipers',
     check='Rib length 215.5 mm (CAD); CAD mass 26.0 g each (25x23 x 215.5 mm x 1.6 g/cm3)',
     min=45, cure='24 h epoxy cure (K09-L practice)',
     need=['1 x 25x23 CF tube, 1 m (BOM line R15); cotton flock (T12) + epoxy (T4); 1080 glass tape (T3) for the straps'],
     make=['Before cutting: mark both ribs on the tube and check the sum (431 mm of 1 m).', 'Cut 2 ribs, each 215.5 mm (CAD `RIB_X1 - RIB_X0`: x 70.5 to 286.0 mm), 26.0 g each. The rib axis is at |y| 383 mm, 3 mm outboard of the fin tube axis (CAD `RIB_Y`: the 25 mm rib clears the hinge damper by 1.5 mm).'],
     fit=['Slide each rib in from aft between its two fin bulkheads (0.5 mm each side) and through the notches of the two in-plane plates (300 mm path); its far end stops at x 286 mm, where the root block (C5) will take it.',
          'Flox fillets: fill the cusp between each rib flank and its bulkhead to +-6 mm about the rib axis over x 70.5-176 mm (12 mm wide fillet, T077p8 row N3), and the plate notches. Straps: 4 plies 0/90 1080 tape over the rib top and over the rib bottom, x 70.5-176 mm, each lapping 8 mm onto the skin both sides (T077p8 rows N4a / N4b; not drawn).'],
     checks=['Rib axis along x, within 1 degree (EST); the rib ends at the front face of the fin tube: x 286 mm = tube centre 294 mm minus the 8 mm tube radius (CAD `RIB_X1`).'],
     safety=['Carbon dust: wet-sand or vacuum.'],
     fab=dict(kind='tube', pid='FIN-002-R', text='CUT  25x23 carbon tube to 215.5 mm  (proposed BOM R15)', dims=[('FIN-002-R', 'cut 215.5 mm')]),
     callouts=[('FIN-002-R', 'Rib: CF 25x23, cut 215.5 mm'), ('FIN-005-R', 'Rib between the two fin bulkheads (flox fillets, straps)')])

step(id='C1a', title='Rib fairings',
     line='Cut two XPS half-round blisters (x 70.5 to 176.25 mm, R 13.9 mm); bond each over the rib and its strap on the upper skin.',
     tools='knife and sanding block (or the ShopBot with the core job), sandpaper, Foam-Tac or epoxy, tape',
     check='Half-round R 13.9 mm about the rib axis (rib 12.5 + strap 0.2 + 1.2 mm wall), blends to the skin; CAD 0.6 g (EST)',
     min=40, cure='Foam-Tac: follow the tube; epoxy: 24 h (K09-L practice)',
     need=['XPS offcut (R01); packing tape (C06); foam-safe glue Foam-Tac (R07) or epoxy'],
     make=['Cut the blister from the foam offcut: half-round R 13.9 mm with a 12.7 mm groove for the rib and strap, x 70.5 mm to 176.25 mm (it stops 7.5 mm ahead of the hinge, clear of the damper notch; CAD `RIBF_R`, `RIBF_X1`); tape it. The CAD trims it by the core when built: trim by hand to blend.'],
     fit=['Lower each blister onto the upper skin from above, over the rib; bond with Foam-Tac (CAD edge: CA). T-077 p8: the 25 mm rib also stands 0.9-4 mm proud of the LOWER skin: step C1b.'],
     checks=['Test a drop of the glue on an offcut first: no melting of the foam.'],
     fab=dict(kind='cut', pid='FIN-006-R', text='CUT  XPS half-round blister R 13.9 mm, x 70.5 to 176.25 mm; tape it'),
     callouts=[('FIN-006-R', 'Rib fairing (upper): XPS + tape')])

step(id='C1b', title='Lower rib fairings',
     line='Cut two XPS half-round blisters for the underside of the 25 mm rib; bond each on the lower skin from below (T-077 p8).',
     tools='knife and sanding block, Foam-Tac, tape',
     check='Same section as C1a, mirrored; CAD 0.4 g (EST)',
     min=30, cure='Foam-Tac: follow the tube',
     need=['XPS offcut (R01); packing tape (C06); foam-safe glue Foam-Tac (R07)'],
     make=['As C1a, mirrored: half-round R 13.9 mm with the 12.7 mm groove, x 70.5 to 176.25 mm (CAD part FIN-010).'],
     fit=['Raise each blister onto the lower skin from below, under the rib and strap; bond with Foam-Tac.'],
     checks=['No gap at the skin line; the blister ends 7.5 mm ahead of the hinge.'],
     fab=dict(kind='cut', pid='FIN-010-R', text='CUT  XPS half-round blister R 13.9 mm, x 70.5 to 176.25 mm; tape it'),
     callouts=[('FIN-010-R', 'Rib fairing (lower): XPS + tape')])

# ============================================================ STAGE 5: elevons, balance, lens caps
step(id='C2', title='Right elevon with balance strip',
     line='Cut the elevons; bond two carbon stop tabs 15 mm into each elevon, a 10.0 g lead strip on the tabs; tape-hinge; push them in.',
     tools='1/64 in lead sheet, snips, knife, waterjet or fine saw for the carbon tabs, epoxy (T4) + cotton flock (T12), hinge tape (R17), scale (G07)',
     check='One lead strip 7.0 x 1.19 x 106 mm per elevon, 10.0 +- 0.3 g before the slots; 10.9 g with tabs and flock ties',
     min=90, cure='24 h epoxy cure (K09-L practice)',
     need=['1/64 in lead sheet (BOM R11; buy this thickness); 4 stop tabs from 0.5 mm carbon sheet (BOM T2 offcut, two layers per tab), cotton flock (BOM T12); 1080 glass cloth (T3), 635 epoxy (T4), peel ply / release film (stock); hinge tape (R17, DuBro 916); 5 min epoxy (R18) for tacking only'],
     make=['Elevon: the 61.25 mm aft strip of the S5010 blank, y 40-350 mm (CAD `ELEV_Y0`, `ELEV_Y1`); 12.4 g each with the glass skin (EST, D-271; was 6.7 g with the tape skin). A 0.5 mm gap each end (GAP_Y).',
           'Elevon skin (D-271, T-114, BEFORE the hinge step and the horn step D3): wet-lay 2 plies of 1080 glass (BOM T3) with 635 epoxy (T4), about 1:1 by weight (EST), on the upper face, the lower face and the nose face of each elevon, so the elevon is one closed torsion cell (same method as the wing skin, WNG-011); about +5.7 g per elevon over the tape skin (EST, 8.0 g glass and resin minus 2.3 g tape). The slot for the horn rib (step D3) is cut after the skin cures. The tape hinge on the upper surface stays (fitted after the skin).',
           'Balance: one strip only per elevon, 7.0 x 1.19 x 106 mm, made of three layers of 1/64 in lead sheet bonded together, 10.0 +- 0.3 g (flutter case: 10.0 g, 20 mm ahead of the hinge, D-226), 9.9 g after the two tab slots. Never over 10 mm wide. Never 1/16 in sheet (cap clearance 0.41 mm). Centre y 285 mm (y 232-338 mm). Cut two slots 1.2 mm wide and 3.5 mm deep in its aft edge, at y 285 +- 35 mm.',
           'Stop tabs (T-335, replaces the PETG / CF strips): two per elevon at y 285 +- 35 mm. Each is a carbon plate standing ON EDGE: 1.0 mm thick in y (two layers of 0.5 mm carbon sheet, BOM T2, bonded together), 4.0 mm deep in z, about 35 mm long: 20 mm ahead of the hinge line and 15 mm behind it, the front 3.5 mm tapered to 2.4 mm deep (CAD `bal_arm_loop`, `bal_bury_loop`). These tabs are the elevon stops: they take the servo stall load (`structures/stop_tab_a.py`).',
           'Fit the tabs after the glass skin has cured: from the nose face cut a pocket 3 mm wide and 15 mm deep in the foam at each tab, up to the inner face of BOTH glass skins (do not cut the upper and lower skins). Fill it with epoxy + cotton flock, push the tab in with its centre 3.5 mm below the hinge axis at the nose and 5.0 mm below it at the buried end, and leave no void between the tab and the skins: the flock must touch both skins, because the foam alone cannot carry the stop load (1.21 against 0.086 MPa EST). Then slide the lead strip on the tab ends and bond it in its slots: strip centre 20 mm ahead of the hinge axis, 3.3 mm below it (CAD `BAL_REACH`, `BAL_DZ`). Cap clearance 0.5 mm or more. Weigh the strip before bonding.'],
     fit=['Push each elevon with its stop tabs and lead strip in from aft (25 mm travel): the tabs and strip enter the pocket in the core. Tape-hinge the upper surface after the fit.',
          'Damper (F7): before the hinge tape, put a thin coat of epoxy on the rotor flange face only (WNG-010, from B4), hold the elevon at neutral (flush with the wing, tape it to the core while it cures) and press the elevon tip face onto the flange. Keep epoxy out of the 0.30 mm gap between the sleeve and the housing.',
          'After the cure: swing the elevon by hand to both stops (+-21 deg): an even drag over the whole travel, no bind, no stick; then fit the hinge tape.'],
     checks=['Free swing: deflect the elevon +-21 deg by hand (CAD mechanical stop, ELEV_STOP): nothing touches except the stop bosses (C2a).',
             'Weigh: elevon 12.4 g EST (glass skin, D-271), balance 10.9 g with tabs and flock ties. Both elevons within 0.3 g of each other (EST).'],
     safety=['Lead: wash hands after cutting; do not file or sand it dry; no eating at the bench.'],
     fab=dict(kind='lead', pid='WNG-007-R', text='CUT  3 layers of 1/64 in lead, 7.0 x 1.19 x 106 mm = 10.0 g, 2 slots 1.2 x 3.5 mm; CUT 2 carbon tabs 1.0 x 4.0 x 35 mm (T2, two layers)', dims=[('WNG-007-R', 'strip 106 mm')]),
     callouts=[('WNG-006-R', 'Elevon R: 61.25 mm strip, 2-ply glass skin, 12.4 g EST'), ('WNG-007-R', 'Lead strip 10.0 g, 20 mm ahead of the hinge, on two carbon stop tabs on edge'),
               ('WNG-010-R', 'Damper rotor flange on the tip')],
     hold=True, cp=['Lead strips 10.0 g each, within 0.3 g (T-077 p8).', 'Elevon swings +-21 deg freely.', 'Each tab is solid in its flock pocket: no movement by hand.', 'Epoxy cured 24 h.'])


step(id='C2c', title='Left elevon with balance strip',
     line='Same as C2 for the left elevon: strip weighed, rotor flange bonded at neutral, pushed in from aft, swing check.',
     tools='as C2', check='Both lead strips within 0.3 g of each other; left elevon swings +-21 deg freely', min=45,
     fit=['As C2, on the left side (y -40 to -350 mm).'],
     callouts=[('WNG-006-L', 'Elevon L'), ('WNG-007-L', 'Lead strip 10.0 g'), ('WNG-010-L', 'Damper rotor flange on the tip')])
step(id='C2a', title='Upper lens caps',
     line='Print the two upper caps; lower each over the strip window on the upper skin; bond the flange.',
     tools='printer (0.6 mm walls, solid pads; not vase mode), epoxy, tape',
     check='Cap wall 0.6 mm, 2.2 mm at the two boss pads; clearance to the lead and tabs at the stop 0.5 mm or more; CAD 6.51 g',
     min=30, cure='24 h epoxy cure (K09-L practice)',
     need=['PETG (R03). Print files: WNG-008-RU.stl, WNG-008-LU.stl (qp/A/drawings/out/stl/)'],
     make=['Not before the cap-pull coupon TP-18b has passed (TEST-PLAN-O4B.md). Print WNG-008-RU / LU: PETG, 0.6 mm wall, 6.51 g each; with the two stop bosses, a solid pad 24 mm wide over each boss (wall 2.2 mm in all, T-335) and a solid wedge under the fore ramp, and a 3 mm wide, 0.4 mm thick bonding flange. Print the pads and wedges solid: vase mode cannot make them.'],
     fit=['Lower the cap onto the upper skin over the strip window (15 mm travel); bond the flange and the flat undersides of the two wedges with epoxy; the stop bosses pass through the window to the tab.'],
     checks=['Deflect the elevon to +21 deg: the tab touches the boss (stop), the lead stays 0.5 mm clear of the cap.'],
     fab=dict(kind='print', pid='WNG-008-RU', orient='flange face down on the bed (EST)', text='PRINT  PETG 0.6 mm wall, solid pads  WNG-008-RU/LU.stl (qp/A/drawings/out/stl/)'),
     callouts=[('WNG-008-RU', 'Upper lens cap, 0.6 mm wall, 2.2 mm at the boss pads, 6.51 g')])

step(id='C2b', title='Lower lens caps',
     line='Print the two lower caps; raise each onto the lower skin; bond; check the stops both ways.',
     tools='printer (0.6 mm walls, solid pads; not vase mode), epoxy, tape',
     check='Elevon stops at +-21 deg; CAD 6.29 g each',
     min=30, cure='24 h epoxy cure (K09-L practice)',
     need=['PETG (R03). Print files: WNG-008-RL.stl, WNG-008-LL.stl (qp/A/drawings/out/stl/)'],
     make=['As C2a (lower caps); not before TP-18b has passed.'],
     fit=['Raise each cap onto the lower skin (15 mm travel); bond the flange and the two wedges.'],
     checks=['Deflect each elevon to both stops: +-21 deg; the servo software limit is +-20 deg (ELEV_LIM), so the mechanical stop is 1 deg beyond it.'],
     fab=dict(kind='print', pid='WNG-008-RL', orient='flange face down on the bed (EST)', text='PRINT  PETG 0.6 mm wall, solid pads  WNG-008-RL/LL.stl (qp/A/drawings/out/stl/)'),
     callouts=[('WNG-008-RL', 'Lower lens cap, 6.29 g')],
     hold=True, cp=['Both elevons reach +-21 deg and stop on the bosses.', 'Lead never touches a cap.'])

# ============================================================ STAGE 6: fins
step(id='C3', title='Fin fairing, right',
     line='Machine a 3 mm XPS fairing 387 mm long on the ShopBot (hot wire as the backup); tape it; slide it on from outboard; bond with Foam-Tac.',
     tools='ShopBot (face an XPS slab to 3 mm, then profile; backup: hot wire), tape, sandpaper, Foam-Tac',
     check='Fairing 3 mm thick, 387 mm tall (T-084), 4 mm elliptical leading edge; CAD 9.0 g',
     min=35, cure='',
     need=['XPS (R01), packing tape (C06), foam-safe glue Foam-Tac (R07)'],
     make=['Cut a 3 mm XPS fairing 387 mm tall (CAD `2 x FIN_H` = 2 x 193.7 mm, T-084): elliptical leading edge 4 mm long x 3 mm thick, straight sides, ending at the tube axis; tape it (9.0 g each, EST scaled from 8.4 g at 360 mm). A rib groove runs across it (0.5 mm clearance) for the 25 mm rib (28 mm groove).'],
     fit=['Slide the right fairing on from outboard (40 mm); it sits in the tube slot and round the rib. Bond with Foam-Tac.'],
     checks=['Fairing is vertical and flush with the tube front (x 294 mm tube centre, tube radius 8 mm).'],
     fab=dict(kind='cut', pid='FIN-004-R', text='CUT  XPS 3 mm thick, 387 mm tall, elliptical nose; tape both faces', dims=[('FIN-004-R', 'cut 387 mm')]),
     callouts=[('FIN-004-R', 'Fairing R: XPS 3 mm + tape, 9.0 g')])

step(id='C4', title='Fin fairing, left',
     line='Same as C3 for the left fin: slide the fairing on from outboard.',
     tools='as C3',
     check='Fairings match: both 9.0 g within 0.3 g',
     min=25,
     make=['As C3.'], fit=['Slide the left fairing on from outboard (40 mm); bond with Foam-Tac.'],
     checks=['Compare the two fairings side by side and on the scale (9.0 g CAD).'],
     callouts=[('FIN-004-L', 'Fairing L')])

step(id='C5', title='Fin root fittings',
     line='Machine two 6061 root fittings; bond each plug into its rib end from aft; it takes the fin tube in C6.',
     tools='Tormach 440 (Jacobs metal shop) or knee mill, 1/8 in and 1/4 in end mills, boring head, epoxy, caliper, 180 grit paper + isopropyl alcohol (C06)',
     check='Ring bore 16.2 mm, ring OD 18.2 x 38 mm; plug OD 22.8 / ID 20.8 x 31 mm slides into the 25x23 rib with about 0.1 mm per side; end plate 2.0 mm; CAD 12.0 g each (drawn volume x 2.70 g/cm3; weigh, record)',
     min=240, cure='24 h epoxy cure (K09-L practice)',
     need=['6061-T6511 offcut of T11 (1.00 x 4.00 in bar, the 55 mm left after the two CGE-006 blanks): two blanks 50 x 40 x 25.4 mm (x, z, y). Fit-check print FIN-003-R.stl (qp/A/drawings/out/stl/) in PLA first'],
     make=['Machine FIN-003-R/L (T-083b; CAD `build_fins`, constants `FB_*` in wing.py; drawing FIN-003). Setup 1, ring axis vertical: face the blank to 25.0 mm, contour the ring OD 18.2 mm for 38 mm and bore 16.2 mm right through (the bore also cuts the shallow notch in the end plate). Setup 2, plug axis vertical: contour the end plate to 24.6 mm diameter x 2.0 mm and the plug OD 22.8 mm x 31 mm, then bore the plug to 20.8 mm. Walls are 1.0 mm (the CGE-001 hub practice): light finishing passes. Cutter list and feeds "-". Second blank: T1 spare (EST).',
            'Why metal: the PETG block failed the landing rows by 2.5-4x (P6 0.39, P8 0.53 at x2.23); the 6061 fitting passes every row at pad zeta <= 0.05 (min 1.21, T083b report) at 12.0 g instead of 22.9 g.'],
     fit=['Abrade the plug OD and the ring bore (180 grit), wipe with isopropyl alcohol until the wipe stays clean. Epoxy on the plug; push the fitting into the rib end from aft (60 mm path) until the rib end sits on the end plate; ring bore vertical, ring on the fin plane.'],
     checks=['Ring bore vertical within 1 degree (EST): drop a straight 16 mm rod through it.', 'The ring sits on the fin plane y 380 mm +-1 mm; no gap between the rib end and the end plate.'],
     fab=dict(kind='print', pid='FIN-003-R', orient='fit-check print only (flight part machined)', text='MACHINE  6061-T6  FIN-003-R/L (fit-check print FIN-003-R.stl, qp/A/drawings/out/stl/)'),
     callouts=[('FIN-003-R', 'Root fitting: machined 6061, plug in the rib end, ring on the fin tube'), ('FIN-002-R', 'Rib end')])

step(id='C6', title='Fin tubes',
     line='Cut two 16x14 fin tubes to 387.4 mm; drop each through its block; bond; keep them vertical.',
     tools='tube cutter, epoxy, square / plumb, calipers',
     check='Tube 387.4 mm (T-084), centre at x 294 mm, y +-380 mm; vertical within 1 degree; CAD 29.2 g each',
     min=60, cure='24 h epoxy cure (K09-L practice)',
     need=['1 x 16x14 CF tube, 1 m (BOM R02): 2 x 0.3874 m = 0.775 m, and the 114.5 mm bridge (B0a): 889 mm of 1,000 mm'],
     make=['Before cutting: mark all pieces on the tube and check the sum (889 mm of 1,000 mm).', 'Cut 2 tubes, each 387.4 mm (CAD FIN_H 0.1937 m: z -193.7 to +193.7 mm; 29.2 g each). T-084: 13.7 mm longer each end than the 360 mm tube, so the pad edge sits at z +-196.7 mm for the 30 deg tip-over (A-P9).'],
     fit=['Drop each tube down through its block (500 mm start, 387.4 mm tube): centred on z 0, 193.7 mm each side. Epoxy the block ring.'],
     checks=['Plumb: tube vertical in the wing plane (nose view) and in the side view within 1 degree (EST).',
             'Equal height each side: tube ends at z +-193.7 mm +-1 mm (A-P9 depends on it: 1 mm short costs about 0.13 deg of tip-over, T084_data/tipover_t084.txt).'],
     safety=['The tube ends are sharp: cap them with tape until the feet are on.'],
     fab=dict(kind='tube', pid='FIN-001-R', text='CUT  16x14 carbon tube to 387.4 mm  (BOM R02)', dims=[('FIN-001-R', 'cut 387.4 mm')]),
     callouts=[('FIN-001-R', 'Fin tube R: CF 16x14, 387.4 mm, 29.2 g'), ('FIN-001-L', 'Fin tube L')],
     hold=True, cp=['Fin tubes 387.4 mm, centred, vertical within 1 degree.', 'Weigh the half-built wing: about 790 g (CAD running total).'])

# ============================================================ STAGE 7: landing feet
step(id='C7', title='Upper shoes',
     line='Print four foot shoes; slide the two upper ones on the top tube ends from above and bond.',
     tools='Onyx print (Markforged X7), epoxy',
     check='Shoe plate faces aft; ring on the tube; CAD 4.99 g (Onyx, solid drawn volume, printed_mass.json)',
     min=20, cure='24 h epoxy cure (K09-L practice)',
     need=['Onyx on the Jacobs Markforged X7 (T-077 p8). Print file: GER-001-UR/UL/LR/LL.stl x 4 (qp/A/drawings/out/stl/)'],
     make=['Print GER-001 UR/UL/LR/LL: Onyx, 4.99 g each (CAD: solid drawn volume x 1.20 g/cm3, T-335; with infill it is lighter: weigh it); ring 12 mm tall on the tube, plate 5.5 x 21 x 15 mm facing aft for the pad (CAD).'],
     fit=['Slide the upper shoes on the upper tube ends (30 mm, from above), plate aft; epoxy.'],
     checks=['The four shoe plates are in one plane, 337.5 mm aft of the wing leading edge, 340.5 mm with the 33 mm pads fitted (CAD ground plane, D-277).'],
     fab=dict(kind='print', pid='GER-001-UR', orient='shoe ring axis up (EST)', text='PRINT  Onyx (Markforged X7, Jacobs)  GER-001-UR/UL/LR/LL.stl x 4 (qp/A/drawings/out/stl/; T-077 p8 recovery)'),
     callouts=[('GER-001-UR', 'Shoe: Onyx 4.99 g')])

step(id='C8', title='Lower shoes',
     line='Raise the two lower shoes onto the bottom tube ends from below and bond.',
     tools='epoxy', check='All four plates coplanar within 1 mm (EST)',
     min=20, cure='24 h epoxy cure (K09-L practice)',
     make=['As C7.'], fit=['Raise the lower shoes on the lower tube ends (30 mm, from below); epoxy.'],
     checks=['Stand the aircraft on the four shoe plates on a flat bench: no rocking (EST 1 mm).'],
     callouts=[('GER-001-LR', 'Lower shoe')])

step(id='C9', title='Foot pads',
     line='Cut four foam pads 12 x 15 x 33 mm (D-277: was 30 mm); slide each on from aft onto its shoe plate and press on.',
     tools='knife, double-sided tape (CAD: pad PSA)',
     check='Pad 12 x 15 x 33 mm, flat; weigh: CAD 0.77 g each',
     min=20, cure='24 h cure (EST)',
     need=['XPS blocks 12 x 15 mm from the foam sheet (BOM R01), or the foam that passes TP-3 (D-291)'],
     make=['Cut 4 pads 12 x 15 mm, 33 mm long (CAD `GER-002`, D-277), flat ends.'],
     fit=['Slide each pad on from aft (33 mm travel) onto the shoe plate and press it on: the CAD pad is stuck with its own pressure-sensitive adhesive (edge E-GER: pad PSA on the shoe plate). Use foam mounting tape (BOM C06): the XPS block has no adhesive back.'],
     checks=['Standing check: aircraft stands on 4 pads, upright, wing vertical (this is the take-off pose).'],
     callouts=[('GER-002-UR', 'Foot pad: foam 12 x 15 x 33 mm')],
     hold=True, cp=['Aircraft stands on its four pads without rocking.', 'Feet cured before the aircraft is stood up.'])

# ============================================================ STAGE 8: servos, linkage
step(id='D1', title='Servos in their pockets',
     line='Drop the two EMAX ES3054HV servos into the core pockets from above; fix them.',
     tools='flight controller on the bench as the servo tester (V03, USB + Mission Planner), screwdriver, Foam-Tac or epoxy dab',
     check='Servo 28.4 x 26.7 x 13.0 mm (servodatabase); weigh: 20.5 g each',
     min=30,
     need=['2 x EMAX ES3054HV (BOM M01; three are bought, one is the spare)'],
     make=['Test each servo before it goes in: set the Vx jumper of the flight controller to 8 V and measure it (safety note of the next steps), then plug the servo into the board on the bench (SERVO5 or SERVO6; servo rail fed by the board, props off) and move it from Mission Planner, Servo Output. No separate servo tester is bought (D-291).'],
     fit=['Drop each servo into its pocket (core, x 124.5-165.5 mm, y +-200 mm) 30 mm from above and bond it in the pocket with a little epoxy (CAD edge E-MEC: epoxy, `servo in its pocket`). Keep epoxy off the case seam and the output shaft. Measure-on-arrival (T-022 Q3): measure the ear span of the received servo; if the ear span plus 1 mm clearance is more than the 41 mm pocket length (x 124.5-165.5 mm), the pocket must be lengthened (a geometry change: rerun the CAD gates).'],
     checks=['The pocket is open to the upper skin, so the arm can sweep +-20 deg (CAD).'],
     callouts=[('MEC-001-R', 'Servo ES3054HV, 20.5 g')])

step(id='D0', title='Thread the servo leads',
     line='Pull each servo lead through its covered foam groove with the pull cord laid in A1, out of its slit at x 64 mm.',
     tools='the pull cords laid in A1, tape',
     check='Free end out of the slit at x 64 mm: right lead at y +24 mm, left lead at y -80 mm (CAD, T-092)',
     min=30,
     card_safety='Set the Kakute Vx jumper to 8 V and check it with the meter BEFORE any servo is plugged in or soldered',
     safety=['Before any servo is plugged in or its lead soldered to the FC (bench step in E3e, before E3b): cut / bridge the Kakute Vx jumper pad to the 8 V position (the board offers 6 V default or 8 V by jumper, 6 A continuous; there is no 7.2 V setting: docs.holybro.com kakute-h743-wing overview, read 2026-11-29). The linkage loads are computed for the ES3054HV at 8 V (stall 0.440 N m, EST). Measure the Vx pad with a multimeter before the first servo is plugged in.'],
     fit=['Tie the servo connector end of each lead to the pull cord laid in the groove in A1 (tape the connector flat, nose first) and pull the cord from the slit end: the lead follows the cord along its foam groove (3 mm under the upper skin, aft of the spar; one 90 deg turn) to its slit at x 64 mm (right lead y +24 mm; left lead y -80 mm, between the FC bosses, T-092 / D-239). Free end stays out for the FC pads (E3b); on the 240 mm stock lead the right route (391 mm) is 151 mm short (190 mm extension) and the left route (241 mm) has no slack (40 mm extension): splice both in E3b, and measure your route before cutting.'],
     checks=['Lead routed to the CAD lengths (E-HRN-07 about 391 mm, E-HRN-08 about 241 mm from the pad to the boot, T-092); wire inside the groove, nothing under the skin.'],
     fab=dict(kind='thread', pid='MEC-001-R', text='THREAD  servo lead in the foam groove'),
     callouts=[('E-HRN-07', 'Servo lead R in its groove'), ('E-HRN-08', 'Servo lead L')])

step(id='D2', title='Servo arms',
     line='Drill the arm hole 1.90 mm at 8.5 mm; centre each servo from the flight controller (step D0); press the arm on the spline so it sits level.',
     tools='flight controller on the bench (servo at neutral, step D0), 1.90 mm metric drill, calipers',
     check='Arm hole 1.90 mm, 8.5 mm from the shaft (CAD D-271; window 7.8-8.97 mm); arm 1.0 g',
     min=20,
     make=['Drill the arm hole with a 1.90 mm metric drill (the CAD ARM_HOLE_D, D-271) at 8.5 mm from the spline centre (the ES3054HV arm hole row is not published: if a stock hole lies 7.8-8.97 mm from the centre and is 1.90-2.00 mm, use it and re-solve the linkage with its radius; a 1.90 mm hole on the 1.83 mm rod is 0.07 mm clearance, the least the Z-bend fit needs (K5, D-271), free play 0.438 deg; a larger drill adds free play).',
           'Measure the output boss height: if the arm does not sit on the case top, the arm-top height (CAD 8.70 mm above the datum) changes and the horn hole and keeper heights follow it: update electrical.py ARM_Z0 and re-print the horn and keeper.',
           'Centre the servo with the tester at 1500 us (standard servo pulse, EST).'],
     fit=['Press the arm on the 23-tooth output spline 15 mm from above (CAD: EMAX ES3054HV, 23T spline, RMRC page 85975). The arm points inboard at centre. The screw goes in after the pushrod and keeper (step D2a).'],
     checks=['Arm hole radius 8.5 mm (D-212 rev 2), hole 1.90 mm (D-271).'],
     callouts=[('MEC-002-R', 'Servo arm: hole 1.90 mm at 8.5 mm')])

step(id='D2a', title='Z-bend keepers and arm screws',
     line='Lay the printed keeper on the arm over the Z-bend; fit the M2 x 8 screw through keeper and arm into the output shaft; snug, paint mark.',
     tools='small screwdriver, paint marker',
     check='Rod free to swing under the keeper bridge; it cannot lift more than 0.3 mm; arm cannot be pulled off',
     min=15,
     need=['M2 x 8 pan screws (R05 stock screws, local)'],
     make=['Print 2 Z-bend keepers (CAD MEC-008, PETG, 0.08 g each, drawing MEC-008): flat, bridge face down.'],
     fit=['Keeper spacer on the arm top, its bridge over the Z-bend leg and bend (CAD MEC-008: spacer 1.5 mm, bridge 0.8 mm, bridge underside 0.3 mm above the rod top resting on the arm); M2 x 8 pan screw (CAD HWC-002) through keeper and arm into the shaft; no threadlocker on the printed keeper (it can crack plastic); paint mark across the screw head, checked at every preflight.'],
     checks=['Feeler 0.3 mm between rod top and bridge with the rod resting on the arm; the rod swings +-25 deg about the leg without touching the spacer.', 'Arm cannot be pulled off.', 'Keeper retorque and inspection (review r3 m-4; the keeper is a 2.3 mm printed PETG stack clamped by one M2 screw and held against rotation by clamp friction only, creep and preload loss "-"): after the first full-travel run (step D5b) and after the stall test re-snug the M2 screw and look for a crack or white stress line at the bridge root (spacer end); repeat at every preflight. Hand check: bridge stress 16.2 of 20 MPa EST at the 56.9 N stall case (linkage_loads_check.py keeper_bridge_MEC008), so a cracked or loose keeper is replaced, not repaired.'],
     callouts=[('MEC-008-R', 'Z-bend keeper'), ('HWC-002-R', 'M2 x 8 arm screw')])

step(id='D3', title='Horns on the elevons',
     line='Cut a 2.2 mm slot through each elevon, push the printed horn rib down into it and bond it; tape over the slot.',
     tools='slot guide, 2 mm saw / hot wire, #58 drill (1.067 mm), 0.5 mm CF sheet (T2) cheeks, 1080 glass (T3), epoxy, scale',
     check='Horn hole directly above the hinge line (x 183.75 mm), 9.155 mm up from the hinge axis (CAD D-212 rev 3); printed horn core 0.73 g + 2 CF cheeks 0.29 g (CAD, D-271)',
     min=40, cure='24 h epoxy cure (K09-L practice)',
     need=['Printed horn core MEC-004 x 2 (R03 PETG, 1.0 mm head), 0.5 mm CF sheet (T2) cheeks MEC-009 x 4 (2 per horn), 1080 glass (T3) strap cloth, epoxy (T4), flock (T12)'],
     make=['Print 2 horns (CAD MEC-004, drawing MEC-004): LYING FLAT, 2 mm thick, so the blade and rib bend in the layer plane (D-212 rev 3, review M-3); hole printed 0.9 mm, then drilled #58 (1.067 mm, D-271: 0.067 mm on the 1.0 mm pin, the least K5 needs; free play 0.419 deg). DuBro does not publish the pin diameter; the CAD draws 1.0 mm EST, so drill #58 only if the pin measures 1.0 mm (caliper it first). Cut two 0.5 mm CF (T2) cheeks per horn (MEC-009, outline = horn head plus the blade down to the skin line, 0.29 g per horn pair); bond them to the head faces with epoxy so the head is CF 0.5 / PETG 1.0 / CF 0.5 mm (2.0 mm, same clevis), and drill #58 through the stack. Bearing and shear-out are checked on the CF only (D-271).',
           'Cut the slot through the full elevon depth at the horn station (y = 191.5 mm from the centreline), 2.2 mm wide, from 2.4 to 55.1 mm aft of the hinge line (CAD cut on WNG-006): use a printed or ply slot guide.'],
     fit=['Push the horn rib down into the slot from above (15 mm travel) until the blade base sits on the upper skin and the rib bottom is 0.2 mm inside the lower skin; fill the slot with epoxy (both faces wetted, flox fillet in the slot, CAD edge E-MEC: rib bonded in its slot). Strap the rib to both skins (D-271): 2 plies of 1080 glass over the rib top and bottom edges, 8 mm lap each side, over the rib length (2.4-55.1 mm aft of the hinge), as the wing rib straps (D-226), so the rib moves with the skin cell; the upper strap slit for the blade. Cure 24 h.'],
     checks=['Hole centre directly above the hinge line and 9.155 mm up from the hinge axis (CALC, D-212 rev 3): lay the pushrod across; it must run level and parallel to the chord at neutral.', 'The clevis cheeks slide over the blade and pivot freely (fit check of the printed 2 mm blade in the 2.2 mm cheek gap, review m-5).'],
     callouts=[('MEC-004-R', 'Control horn: blade + rib, hole 9.155 mm above the hinge line'), ('MEC-009-R', 'CF cheeks 0.5 mm, both faces of the head')])

step(id='D4', title='Pushrods',
     line='Bend-test one rod; Z-bend the 1.83 mm DuBro 2-56 rod into the 1.90 mm arm hole; set the Kwik-Link cheeks over the horn blade.',
     tools='two pliers (form the Z-bend), calipers, 10.1 kg hung weight (99 N: water jugs, weighed in parts on the G02 load cell)',
     check='Pushrod + Kwik-Link 1.94 g (CAD); rod and clevis test at 99 N passed; clevis cheeks straddle the horn blade',
     min=40,
     need=['M02: DuBro Kwik-Link on 12 in 2-56 rod, 2 packs (D-269: one 1.83 mm steel rod and one spring-steel Kwik-Link clevis each; the rod is cut to length here)'],
     make=['Receipt test (D-212 rev 3, review M-1; text from linkage_loads_check.json z_bend_leg.receipt_test): form the Z-bend on an offcut of an M02 rod (each 12 in rod leaves about 260 mm after the 45 mm pushrod), clamp the arm-hole end in a 2 mm plate with a 1.90 mm hole, rod resting on the plate, and load the rod and clevis (Kwik-Link on the free end) along the axis with 99 N for 10 s (= 1.5 x the 56.9 N stall force x e_hi / e_lo = 2.21 / 1.91: the leg sees 2.21 mm of eccentricity when the rod is lifted against the keeper and 1.91 mm on the plate, so the plate test is raised 16 % instead of shimming the rod, review r3 m-3): pass = no permanent set over 0.2 mm at the far end. A rod that fails is replaced by ASTM A228 music wire of the SAME diameter (0.072 in, 1.83 mm), never a thinner wire (a 1.2 mm rod fails the column check, D-269), and the test repeated.',
           'Not published (D-269, measure on arrival): the width of the servo arm at the 8.5 mm hole (nylon arm bearing about 85 N / (1.83 x 2.0 mm) = 23 MPa at 1.5 x stall, CALC; edge distance "-") and whether 1.83 mm steel takes a Z-bend with a 2.3-2.5 mm leg (the bend test above answers it).'],
     fit=['Z-bend the 1.83 mm rod into the arm tip hole (CAD: leg down through the 1.90 mm arm hole, the rod lying on the arm top; cut the leg 2.3-2.5 mm from the rod axis to its end (file to a 2.5 mm gauge: never longer, since 2.5 mm leaves 0.10 mm over the servo case with the rod at its lowest; 2.3 mm still engages 1.4 mm of the 2.0 mm arm at its highest), so the end stops 0.25-0.45 mm inside the arm underside at mid height and never touches the servo case, which the arm sits on; no tail below the arm; held down by the keeper, step D2a) and set the clevis over the horn blade, cheeks either side (CAD: clevis on the horn hole, horizontal pin; 10 mm). The pin follows in D5.'],
     checks=['Elevon neutral with servo centred: straight edge on the elevon and the core.'],
     callouts=[('MEC-003-R', 'Pushrod DuBro 2-56 (1.83 mm), Z-bend + Kwik-Link')])

step(id='D5', title='Clevis pin, right',
     line='Snap the Kwik-Link pin through the horn and fit the keeper.',
     tools='tweezers, small pliers, calipers',
     check='Keeper on, free to pivot; at least 6 mm of thread in the clevis',
     min=15,
     fit=['Snap the Kwik-Link pin through the horn hole from outboard, then fit the keeper (the link guard, or a slice of fuel tube over the cheeks). Screw at least 6 mm of rod thread into the clevis. Measure the pin (the CAD draws 1.0 x 4.4 mm, EST).'],
     checks=['Pin cannot fall out; the clevis moves freely; at least 6 mm of thread engaged.'],
     callouts=[('MEC-005-R', 'Kwik-Link pin and keeper')])

step(id='D5b', title='Clevis pin, left',
     line='Snap the left clevis pin through the horn, fit the keeper; run each elevon through full travel.',
     tools='tweezers, flight controller on the bench (step D0)',
     check='Both elevons move +-20 deg smoothly, equal throw',
     min=10,
     fit=['First time a servo is powered (tester or FC): both clevis pins off. Tester: turn slowly and stop at 20 deg (a tester ignores the limits). FC: start the endpoints at 1280 / 1720 us, then set them for +-20 deg of elevon (about 21.6 deg of arm, CALC), then fit the rods.', 'Then snap the pin through as in D5 and fit the keeper.'],
     checks=['Driven from the flight controller, each elevon goes +-20 deg without binding; both match within 1 degree (EST).', 'Free play at the trailing edge, servo powered at neutral: record the BUILT value (dial gauge, +-0.05 mm at the trailing edge). Basis: flutter (review r3 m-7): the limit is the 1 deg guide of SERVO.md s4, and the CAD budget is 0.86 deg (D-271, 0.863) from the hole clearances; servo gear backlash and the clevis cheek holes are not in that budget ("-"), so the measured value is expected to be above it. The hinge damper makes flutter independent of stiffness (FIXES2 s1), but a nonlinear free-play limit cycle is not covered by that linear sweep: a built value above 1 deg is reported as a FAIL of CL-A-LINKAGE-FREEPLAY, not waived (D-212 rev 3 open item).', 'Built stall test: TEST-PLAN-O4B TP-18, against a fixture on the horn, never against the stop. Do it after E3b (8 V).', 'Set the endpoints so neither servo reaches the 21 deg stop (no stall current at full stick); the endpoint is +-20 deg. This stops a SERVO-driven stall only: with the built free play (budget 0.86 deg (D-271, 0.863)) the surface can still touch the 21 deg stop under a reversed aerodynamic load, which is a hold-level load (17 N), not the 56.9 N stall (review r3 m-7). If the measured free play exceeds 1 deg, set the endpoints to +-19 deg.', 'Re-snug both Z-bend keeper screws and inspect each keeper bridge for cracks after the stall test (review r3 m-4); this is also a preflight item (keeper screw snug, bridge intact, rod lifts no more than 0.3 mm).'],
     callouts=[('MEC-005-L', 'Clevis pin L')],
     hold=True, cp=['Elevons move +-20 deg, no binding, no rub on the caps.', 'Servo arm screws snug.', 'Weigh: tubes and linkage mass match the CAD.'])

# ============================================================ STAGE 9: avionics
step(id='E1', title='Pitot probe',
     line='Lines on the barbs first (outside the wing); then slide the pitot into its left leading-edge groove from the front; bond it.',
     tools='caliper',
     check='Pitot EST 160 x 3 mm with its plastic block (RMRC publishes no size); weigh: CAD 5.0 g',
     min=20,
     need=['RMRC MS4525 airspeed + pitot (BOM V05)'],
     make=['Measure the pitot and the airspeed board from V05 on arrival: probe length and OD, the plastic attachment block and where its two barbs are, the board size and its port and plug positions (CAD EST: 160 x 3 mm probe from x -130 mm, block 8 x 9 x 6 mm, barbs 4.4 mm apart on its rear face; board 15 x 15 mm, ports facing forward). If they differ, update electrical.py PIT_* / AS_* before cutting.',
           'Cut in the core (D-208, from above): the probe groove at y -420 with a 9 x 7 mm nose channel for the block; the line pocket behind the probe and over the spar; the board pocket at x 69-84 mm (aft of the spar); the I2C lead groove at x 95 mm from the left plate window to the board (deep under the servo-lead groove, shallow over the fin rib tube).'],
     fit=['Cut the two pitot lines first (AVN-009-T / -S, 2 / 4 mm silicone from V05): the CAD route length 39 mm each (electrical.py pitot_paths) plus 5 mm each for trimming.',
          'Order (F18): first, OUTSIDE the wing, push the two 39 mm silicone lines 4 mm onto the barbs on the rear face of the probe block (total and static, E3d); the line pocket (21.5 x 11 mm, CAD) is too tight to do it in place. Then slide the probe in from the front (250 mm path) with the lines fed ahead of the block into the open line pocket, into its groove in the leading edge at y -420 mm, 40 mm outboard of the left fin plane and 110 mm outboard of the prop discs (EST: outside the rotor wash), block last; bond it with epoxy (CAD edge: epoxy). Fill the nose channel ahead of the block with foam and epoxy.'],
     checks=['Probe points straight ahead (along x), within 2 degrees (EST).'],
     callouts=[('AVN-006', 'Pitot probe, brass, 5.0 g')])

step(id='E2', title='FC / ESC / GPS / RX bosses (R2)',
     line='Print the pads on their 4 breakaway carriers; bond one carrier at a time on the skin; snip the rails (no plate).',
     tools='printer (PETG), tweezers, flush cutters, 180 grit paper on a craft stick',
     check='FC posts on the 80 x 80 mm pad square (x 27 / 107, y -35 / -115), ESC bosses on 20 x 20; CAD mass in printed_mass.json',
     min=25,
     need=['PETG (R03). Print file: AVN-010-carriers.stl (qp/A/drawings/out/stl/; D-268)'],
     make=['Print AVN-010-carriers.stl: PETG, upside down (the file is already oriented: pad tops on the bed). 14 bosses / pads (4 FC 6 x 6, 4 ESC 6 x 6, 4 GPS corner 6 x 6, 2 RX strips 5 x 11) on 4 breakaway carriers, one per pattern (FC 80 x 80, ESC 20 x 20, GPS 16 x 16, RX pair): 0.8 x 2 mm rails at the pad plane, joined 0.5 mm into the pad sides (D-268). Each base follows the skin. The four FC posts have no holes or nut pockets (soft mount: the FC nuts sit under the carrier plate, E3a; T-135 N-M1).'],
     fit=['Bond one carrier at a time: set it on the skin (20 mm from above) at its CAD place (positions on the AVN-010 drawing), the carrier holds that pattern exactly; bond with 5 min epoxy; after cure snip each rail flush at the pad side and file smooth, so no rail is left on the aircraft (CAD edge: CA, boss bases follow the upper skin). The four FC posts stand on an 80 x 80 mm square (x 27 and 107, y -35 and -115 mm); the FC is centred at x 47 mm and y -75 mm (T-092, D-239: the FC sits on silicone pads (D-274) 75 mm off the wing centre along the spar, on the left, for the pitch-rate gain margin; the avionics group is 13-15 mm further forward than in part 4, D-224 3b); the FC (45 mm along y, y -52.5 to -97.5 mm, orientation chosen in the CAD) sits ahead of the spar axis.'],
     checks=['Each boss lies flat on the skin; FC posts 80.0 x 80.0 mm and ESC bosses 20.0 x 20.0 mm centre to centre; no rail stub left proud of a pad side.'],
     fab=dict(kind='print', pid='AVN-010', orient='upside down, pad tops on the bed (carriers, D-268)', text='PRINT  PETG  AVN-010-carriers.stl (qp/A/drawings/out/stl/)'),
     callouts=[('AVN-010', 'Bosses and pads: print PETG')])

step(id='E3', title='ESC on its bosses',
     line='Set the 4-in-1 ESC on its four bosses and foam pads (20 x 20 mm pattern), motor pads outboard.',
     tools='foam tape (VHB-class), tweezers, 0.1 g scale',
     check='ESC 20.0 g; seated on all four bosses',
     min=10,
     need=['SpeedyBee BLS 35A 4-in-1 ESC (P04)'],
     fit=['Set the ESC on its bosses in its CAD place (D-239), foam tape on the boss tops.'],
     callouts=[('PRP-003', 'ESC 4-in-1, 20.0 g')])

step(id='E3e', title='FC on its soft mount',
     line='Bond the wedges; stack the spacers and the FC on the carrier, arrow to the left wing tip, and fit its four M2 screws (the E3a screws) first; trim the four silicone 30A pads on tape until the 7b tap (FC on) reads about 31 Hz; bond them with RTV silicone, cure 24 h, re-tap (acceptance), do the 3 mm displacement proof, fit the two slack safety loops (D-274, T-135).',
     tools='5 min epoxy (R18) for the wedges, Permatex clear RTV silicone 80050 (S2), foam mounting tape (C06) for the trim, clean dry cloth, sharp blade + steel rule, tweezers, 0.1 g scale, 35 deg gauge block, 3 mm feeler or ruler gauge, 10 mm drill shank or hex key (loop spacer), thin epoxy (T4) for the loop splices',
     check='FC on the carrier on 4 inclined RTV-bonded pads (pad axis 35.26 deg above horizontal toward the pad centre, 6.35 mm long, section trimmed to the band; drawn 2.87 mm square, EST); post-cure 7b tap: translations 29.3-32.5 Hz (32.5-35.8 Hz only with measured zeta <= 0.07), zeta 0.035-0.14, taken with the FC and its screws on; displacement proof 3 mm along each of x, y, z, 60 s each, no peel or gap; 2 glass-yarn safety loops slack about 10 mm; FC 28 g (vendor, with USB extender); arrow to the left wing tip',
     min=60,
     need=['Kakute H743-Wing (V03, $130.85)', 'Silicone 30A sheet (S1), RTV silicone (S2), a glass cloth offcut (T3) for the safety-loop yarn', 'Four spacers AVN-012, printed in PETG (R03): 4.0 mm outside, 2.2 mm bore, 2.0 mm tall (CAD)'],
     make=['BEFORE any servo is plugged in or soldered (E3b): with the FC alone on a current-limited bench supply, set the Vx jumper to 8 V, measure Vx with a meter (8 V), then unplug.', 'Flash and set up in the Electronics Lab first: ArduPlane 4.7.4 for KakuteH7-Wing if stable on the flash day, else 4.7.3 (A.param header). Load `qp/A/A.param`, reboot, load it again, reboot, then read every line back. INS_HNTC2 must read MODE 0, FREQ 120, HMNCS 1.'],
     fit=['USB: plug in the USB extender lead (socket under the flight board) before the servo leads are soldered (E3b); leave its end where you can reach it. It is not drawn in the CAD.', 'Wedges: bond the lower wedges on the four posts and the upper wedges under the carrier arm tips with Foam-Tac.',
          'Load the carrier first (T-135 review M1): stack the 2 mm spacers and the FC on the carrier plate, arrow toward the left wing tip (outboard), AHRS_ORIENTATION 6 = yaw 270 (FC y -97.5 to -52.5 mm, D-239), and fit the four M2 screws into the thin nuts under the plate (the E3a screws, snug only; they clamp the FC to the CARRIER only). Every tap below is taken with the FC and its screws on the carrier with its IMU logging (TP-10b 7b): the mount frequency is that of the 31.0 g FC + carrier, not of the bare carrier. These are bench taps: the FC leads are not soldered yet (E3b, E3h), so the bench acceptance tap is repeated as TP-10b 7b on the finished, wired airframe, and that flight acceptance reading governs; the bench tap is not the as-flown reading.',
          'Trim on tape (temporary and removable; T-135 N-C1): cut the four strips 3.6 mm square from the 6.35 mm sheet (EST: the sheet stiffness is not known until it is measured). Fix each strip on its lower wedge face, and the carrier on the strips, with one layer of the stock double-sided foam tape cut to the pad face. Tap (TEST-PLAN TP-10b step 7b) and trim all four strips equally, on fresh tape each time, until the translations read 29.3-32.5 Hz, aiming at 31 Hz. The tape adds a little compliance, so the bonded mount reads slightly higher: aim at 31 Hz, not at the top of the band.',
          'Coupon (same tube, same day): bond one offcut strip between two PETG print scraps with the RTV; after 24 h pull it apart by hand. The silicone must tear before the bond peels off the PETG; if the bond peels clean, stop (the RTV does not hold on PETG: conductor decision on the adhesive).',
          'Bond: peel the tape off, wipe the wedge faces and strip ends clean and dry (no tape residue; Permatex: "Clean and dry all surfaces"), butter both ends of each trimmed strip thinly with the RTV, set the strips on their lower wedges and lower the carrier onto them in the same places; the carrier rests on the pads by its own weight, no clamp. Tack free in 1 h; leave 24 h before any load (Permatex 80050 data).',
          'Bench acceptance tap (with the FC and the E3a screws on): after the 24 h cure repeat the 7b tap once. This is the acceptance reading: translations 29.3-32.5 Hz (32.5-35.8 Hz only if the measured zeta is <= 0.07), zeta 0.035-0.14, rotations scaled the same way (TP-10b 7b). Outside the band: cut the bond with a blade, trim or re-cut, and repeat from the tape trim.',
          'Bond proof, displacement-limited (before the safety loops, before first flight; no new equipment, AM-030; T-135 review M2 / review 2 N1): with the FC on, move the FC carrier by hand 3 mm from rest, measured with a 3 mm feeler or ruler gauge, along each of the three axes in turn (x, y, z), and hold it 60 s at each. 3 mm is about 4 x the quiet-flight travel of about 0.8 mm (30 m/s2 at 31 Hz); pad strain at 3 mm is about 29 % axial and 41 % shear (EST, the reviewer estimate); 7 mm would be about 64 % / 90 % strain, outside the linear range, and came from the withdrawn 231 m/s2 case. Larger travel is covered by the two slack safety loops (10 mm), not by the proof. Pass: no peel and no gap at any of the 8 bond faces (look at each) and a repeat tap afterwards still reads in the band. STOP at the first visible peel and never move beyond 3 mm. Do not use a force target.',
          'Safety loops (fail-safe tether, not a mount; T-135; non-conductive): pull 16 yarns from a style 1080 glass cloth offcut (T3) and make two bundles of 8 yarns, about 100 mm long (about 0.07 g for both with the splice epoxy, EST). At two diagonal corners (inboard-front and outboard-aft post) pass one bundle round the carrier arm just inboard of its wedge and round the post below its pad; overlap the ends 15 mm and wet ONLY the overlap with thin epoxy (T4) so the rest stays dry and limp. Set the slack with the 10 mm spacer held between the arm and the loop while the splice cures, then pull the spacer out: the loop hangs slack and goes taut only when the arm has moved about 10 mm from the post. At rest the loops touch no pad, wedge or wire. Re-tap: within 3 % of the acceptance reading (the loops add no stiffness while slack).',
          'The FC and the screws are already on (second sub-step); E3a below only re-checks them; the post-cure tap above (screws already in) is the bench acceptance tap, taken before the FC leads are soldered (E3b, E3h), so it is repeated as TP-10b 7b on the finished, wired airframe (flight acceptance, which governs).'],
     checks=['Arrow on the FC points to the left wing tip (outboard): AHRS_ORIENTATION 6 = yaw 270. The tilt tests in E3h decide the value.',
             'Bench acceptance tap, coupon, displacement proof and both loops recorded on the TP-10b 7b sheet before first power-up.',
             'Inspection: every flight day look at the 8 bond lines and both loops (no peel, no frayed or broken yarn, loops still slack); repeat the 7b tap every 5 flights and after any hard landing or crash; after any re-bond repeat the cure, the tap and the 3 mm displacement proof.'],
     callouts=[('AVN-002', 'FC Kakute H743-Wing, arrow to the left tip'), ('AVN-007', 'Silicone 30A pads x4, inclined, RTV-bonded'), ('AVN-011', 'Carrier, 0.5 mm CF T-arms'), ('AVN-013', 'Wedges x8, printed PETG'), ('AVN-012', 'Spacers x4, 2 mm'), ('HWC-003', 'M2 thin nuts under the carrier plate')])

step(id='E3f', title='RX and GPS',
     line='Set the RX and the GPS on their bosses and pads (GPS y +27.5 to +52.5 mm, RX y -52.5 to -39.5 mm).',
     tools='foam tape, tweezers', check='RX 4.6 g, GPS 13.5 g; GPS has sky view (nothing metal above it)', min=10,
     need=['RP3 V2 (V02), TBS M10Q GPS (V04)'],
     fit=['Set the RX and GPS on their bosses in their CAD places (D-239).'],
     callouts=[('AVN-003', 'RX RP3'), ('AVN-004', 'GPS + compass')])

step(id='E3g', title='Airspeed board',
     line='Seat the airspeed board dry in its left-tip pocket at x 69-84 mm, ports forward; it comes out again for the lines in E3d.',
     tools='tweezers', check='Board 15 x 15 mm sits flat in the pocket; ports face forward', min=5,
     need=['MS4525 board (V05)'],
     fit=['Seat the board in its pocket at x 69-84 mm, y -427.5 to -412.5 mm, ports facing forward (D-208); no tape yet: the lines go on its ports in E3d with the board lifted out, then it is taped.'],
     callouts=[('AVN-005', 'Airspeed board, ports forward')])

step(id='E3a', title='FC screws',
     line='The four M2 screws (M2 x 16) down through both FC boards and the spacers into the thin nuts under the carrier plate (never into the wing bosses) were fitted in E3e before the taps; check them here (the bench acceptance tap is the post-cure tap in E3e, taken with these screws in and before the FC leads are soldered in E3b / E3h; the flight acceptance is TP-10b 7b on the finished, wired airframe and governs).',
     tools='small screwdriver, tweezers (hold the nuts)', check='Screws snug; FC does not rock on the carrier; the carrier still moves freely on its pads',
     min=15,
     fit=['Fitted in E3e before the taps (T-135 review M1); if any is loose or missing, fit or snug it now and repeat the 7b tap (the bench acceptance tap is the one taken with these screws in; before the FC leads are soldered in E3b / E3h, so it is repeated as the flight acceptance, TP-10b 7b, on the finished airframe). Four M2 x 16 pan screws (CAD FCS_L) through both FC boards and their standoffs, the 2 mm spacers and the carrier central plate into the M2 thin nuts held under the plate (20 mm). The screws clamp the FC to the CARRIER only: they never reach the wing bosses or posts; only the four pads join the carrier to the wing (T-135 N-M1).'],
     checks=['Snug only (thin nuts).', 'Carrier moves freely on the pads after the screws are tight: press each carrier corner lightly; it springs back and touches no post, wedge, boss, cover or wire; both safety loops stay slack.'],
     callouts=[('HWC-001', 'M2 x 16 screws'), ('HWC-003', 'M2 thin nuts under the carrier plate')])

step(id='E3d', title='Pitot lines',
     line='Lay the two lines (on the barbs since E1) up over the spar; lift the board, push them on its ports, re-seat it; tape the pockets.',
     tools='scissors, hinge tape', check='Blow gently into the pitot tip: the airspeed reading rises; no kink in either line', min=25,
     need=['RMRC tubing 2 / 4 mm: about 0.5 m comes in V05'],
     fit=['The lines went onto the barbs before the probe went in (E1). Bend each one up and aft over the spar in the open pocket and lift the airspeed board out of its open pocket (seated dry in E3g, not bonded), push each line 4 mm onto its board port: P1 total, P2 static (ARSPD_TUBE_ORDR 2 makes a swap harmless). Seat the board again; both lines lie in the pocket under the skin line; tape the pocket and the board pocket closed. (The CAD draws the lines in this step; their fitted shape is the same.)',
          'Exposed: none (the lines and the board are in the core under tape).'],
     checks=['Bends are tight (4 mm radius, about 1 x the tube OD, EST: the vendor gives no minimum): look for a flattened bend; the blow test must still read.'],
     callouts=[('AVN-009-T', 'Pitot line, total, 39 mm'), ('AVN-009-S', 'Pitot line, static, 39 mm')])

step(id='E3b', title='Solder the ESC ribbon and servo leads',
     line='Solder ESC signals (M1-M4) and servos (left M5, right M6) to the FC; RX on R5 and T5.',
     tools='soldering station (Jacobs EL), solder, flux, strippers, helping hands, heat-shrink, meter',
     check='Continuity on every joint; no short to neighbour pads',
     min=120, cure='',
     need=['Jacobs Electronics Lab soldering station + multimeter + extraction', '190 mm 3-wire servo extension, 26 AWG, for the right servo (BOM W13, 30 cm lead cut to length)', '40 mm 3-wire servo extension, 26 AWG, for the left servo (BOM W13, 15 cm lead cut to length)', 'airspeed lead extension, about 490 mm, 4 wires (BOM W12 wire, W14 plug)'],
     fit=['Pads (arrow to the left wing tip): ESC signal wires on M1 to M4 and the two servos on M5 and M6 (left servo M5 = SERVO5, right servo M6 = SERVO6, A.param), all on the leading-edge side of the board. GPS lead into the GPS & I2C1 socket and airspeed lead into I2C2, both on the inboard side. Receiver on R5 and T5. Battery pads on the lower board, inboard edge. Read the pad names on the board you received: two revisions exist (RC02, RC04). Measure each route before cutting.', 'LAY (T-092, D-239: the FC is at y -75 mm; every lead stays under the cover or in a groove): ESC signal ribbon from the ESC pad forward over the ESC, up to 41.5 mm height at x 68.5 mm, along y to y -26 mm, then diagonally over the FC sockets, down onto pads M1 to M4 and the G pad of the M1 row (the third pad, at the leading edge; the middle pad is Vx, 8 V: leave it empty in rows M1 to M4); servo lead R (pads M6, Vx, G): aft over the FC and over the left servo lead at 39.6 mm height, down beside the board at x 64 mm to 27 mm, along y across the bay under the phase bundles to its slit at y +24 mm (the 240 mm stock lead is 151 mm short of the 391 mm route: measure your route before cutting; splice a 190 mm 3 x 26 AWG extension under the cover next to the FC, 15 mm heat-shrink, before soldering; never outside the skin); servo lead L (pads M5, Vx, G): aft over the FC at 37 to 38 mm height to x 66 mm, down behind the board into its slit at y -80 mm (the 241 mm route leaves the 240 mm stock lead no slack: measure your route before cutting, then splice a 40 mm extension the same way); GPS lead: from the plug up the cover slot at y +24.75 mm, across the bay at 40.5 mm height, then down to 37.5 mm into the GPS & I2C1 socket (x 47.5 mm); I2C lead from the I2C2 socket (x 36.8 mm) at 37.5 mm height to the lane at y -24.4 mm (JST plugs at both ends). D-208 / T-022 Q4: the airspeed I2C lead is threaded first (the kit lead is 15 cm against a 588 mm route: splice in about 490 mm): from the board pocket along its groove at x 109.5 mm to the drop slot under the left plate window (at y -24.4 mm, inside the cover footprint), up through the window and the slit, then forward at 22 mm height in the cover lane (between the -y phase bundle and the cover wall) and up to the I2C2 socket: no part of it is in the open. RX CRSF lead (ELRS receiver TX to FC pad R5, RX to FC pad T5, SERIAL5; the two pads are not next to each other) (T-115 / D-272 D): from pads R5, T5, 5V and G aft off the board at 36.4 mm height, down in a row at x 70 mm behind the carrier plate to the receiver pads, one wire per pad (RX at x 80-102 mm, y -81.5 to -68.5 mm). Then tape the two RX antennas flat on the plate and the skin in a 90 degree V (T-022 Q1): each leaves the RX aft edge along +x for 1.5 mm, turns 45 degrees (plan radius 4 mm) and runs straight, outboard antenna to the left and inboard antenna to the right, over the 5.7 mm step at the plate end, tips about 14 mm ahead of the hinge line. Antenna length 65 mm is retailer-sourced, UNVERIFIED (the T element is not drawn): measure it on arrival; if the reach (including the T) exceeds 77 mm, or the T half-span 12.4 mm, the RX moves 15 mm forward (fallback in the T-022 decision).'],
     checks=['Continuity each joint; no short between neighbour pads; lead colours as the CAD.'],
     safety=['Soldering only in the Jacobs Electronics Lab.'],
     fab=dict(kind='solder', pid='AVN-002', text='SOLDER  ESC signals M1-M4, servo leads M5 / M6'),
     callouts=[('E-HRN-06', 'ESC signal ribbon'), ('E-HRN-07', 'Servo lead R to pad M6'), ('E-HRN-08', 'Servo lead L to pad M5')])


step(id='E3h', title='Solder the RX, GPS and airspeed leads',
     line='Solder the RX lead to R5 / T5; plug GPS into GPS & I2C1 and airspeed into I2C2.',
     tools='soldering station (Jacobs EL), solder, flux, strippers, heat-shrink, meter',
     check='Continuity on every joint; no short to neighbour pads', min=60,
     fit=['As written in E3b for these three leads (routes in the CAD, under the cover or in the I2C groove).', 'Receiver: ELRS receiver TX to FC pad R5, receiver RX to FC pad T5 (SERIAL5). Not the R6 pad. Read R5 and T5 on the board you received: two revisions exist (RC02, RC04). GPS lead into the GPS & I2C1 socket, airspeed lead into I2C2, both on the inboard side.'],
     checks=['Continuity each joint; no short between neighbour pads; lead colours as the CAD.', 'At the first power-up (in E7): switch to FBWA, props off. (a) Raise the leading edge: horizon nose up, both elevons trailing edge down. (b) Drop the right wing: horizon right roll, right elevon down, left elevon up. Horizon wrong: change AHRS_ORIENTATION. Horizon right but an elevon wrong: change SERVO5_REVERSED (left) or SERVO6_REVERSED (right). Never change the wiring.'],
     safety=['Soldering only in the Jacobs Electronics Lab.'],
     fab=dict(kind='solder', pid='AVN-002', text='SOLDER  RX lead to R5 / T5; PLUG IN the GPS and airspeed leads'),
     callouts=[('E-HRN-09', 'RX lead'), ('E-HRN-10', 'GPS lead'), ('E-HRN-11', 'Airspeed I2C lead')],
     hold=True, cp=['Continuity on every solder joint.', 'No short between neighbour pads.', 'Boards secure; FC arrow to the left wing tip.'])
# ============================================================ STAGE 10: pack, power, cover
step(id='E3c', title='Anti-slip pad',
     line='Stick the 100 x 30 mm anti-slip pad on the tray floor, behind the foam block position.', tools='knife, scissors',
     check='Pad 100 x 30 mm, 1 mm or less when pressed; CAD 3.5 g (EST, for silicone sheet: weigh the liner)', min=5,
     need=['Non-slip shelf liner (BOM W09); mounting tape (C06)'],
     make=['Cut 100 x 30 mm from the liner and measure its thickness (caliper G06).'], fit=['Stick on the tray floor (10 mm from above), front edge 37.5 mm aft of the forward stop, so that it lies under the pack at its flying position.'],
     callouts=[('PWR-003', 'Anti-slip pad, 1 mm')])

step(id='E3i', title='Pack forward block',
     line='Bond the foam block on the tray floor ahead of the pack, so the pack cannot slide forward.', tools='knife, steel rule, foam mounting tape (C06), epoxy (T4), scale (G07)',
     check='Block 34.5 x 90 x 20 mm, 1.6 g (EST); its aft face is 34.5 mm aft of the forward stop', min=15, cure='tape first; epoxy 24 h after the weigh-in',
     need=['XPS offcut of the wing core (BOM R01, $0)'],
     make=['Cut the block 34.5 mm (fore-aft) x 90 mm (across) x 20 mm high from the 25 kg/m3 core offcut (CAD `BLOCK_X`, `BLOCK_HY`, `BLOCK_H`).'],
     fit=['Lower it on the tray plate, centred (y -45 to +45 mm), front face at x -53.5 mm, just behind the hub conduits. Fix it with a thin strip of mounting tape (C06) until the weigh-in (E7) has set the pack position; then cut it to the final length (pack front face less 0.5 mm) and bond it with epoxy.'],
     checks=['The pack touches the block with 0.5 mm or less of play and cannot move forward by hand. At 12 g the pack pushes with 32 N (273 g, CALC).'],
     fab=dict(kind='cut', pid='PWR-004', text='CUT  XPS offcut 34.5 x 90 x 20 mm'),
     callouts=[('PWR-004', 'Pack forward block: XPS, 1.6 g')])

step(id='E4', title='Flight pack in the tray',
     line='Lay the RDQ 2800 mAh 4S pack in the tray against the foam block; the strap goes on next.',
     tools='scale (G07), LiPo pouch (W03)',
     check='Pack 107 x 33 x 46 mm, 270 g; no swelling or dents; resting near 15.2 V (4 x 3.8 V, EST)',
     min=10,
     need=['RDQ 2800 mAh 4S (BOM W01)'],
     fit=['Lay the pack on the anti-slip pad, with its front face against the foam block (E3i; 30 mm from above). The strap (E5) holds it. Nominal flying position: 35 mm aft of the forward stop (`TRIM_FLY`, EST); the mechanical end is 37 mm (`TRIM`, the rear lip), so 2 mm of aft travel is left. The final position is set at the CG check (E7) and the block is cut to match.'],
     checks=['Pack not swollen, no damage; storage voltage 3.8 V per cell (EST).'],
     safety=['Pack stays unplugged.'],
     callouts=[('PWR-001', 'Pack RDQ 2800 mAh 4S, 270 g')])

step(id='E4p', title='Re-terminate the packs to XT90',
     line='Cut the XT60 off each RDQ pack, one lead at a time; solder the XT90 sockets (female) on.',
     tools='soldering station (Jacobs EL), heat-shrink, multimeter, side cutters, tape', check='Red to + on the meter, black to -, both packs; no short; joints insulated', min=40,
     need=['XT90 pigtails (BOM W10, 12 AWG, 3 pairs): sockets (female) on the two packs, pins (male) on the aircraft tail and the charge lead. When the packs arrive, check which half they came with; 6 mm heat-shrink (W05 kit). Dimensions of the XT90 are EST (CAD): caliper the received connector.'],
     fit=['Do this on the bench before the first power-up, with the pack on the opened LiPo pouch (W03), away from the aircraft. Work on ONE lead at a time: cut the first lead (the red one) with the side cutters, cover the cut end of the pack side with heat-shrink or tape at once, and only then touch the second lead; never let the two cut ends touch and never bridge them with a tool. The W10 socket half comes on a 10 cm 12 AWG pigtail: cut its red pigtail lead to 25 mm, strip 8 mm of it and of the red pack lead, slide 6 mm heat-shrink on, lay the two strands side by side and solder (lap splice), shrink; then repeat for the black lead (the cup joints of the pigtail are left as the factory made them). Splice mass about 3.4 g per pack incl. the heavier XT90 (EST, PWR-001). The RDQ pack lead gauge is "-" (page not readable). Do both packs the same way.'],
     checks=['With a multimeter on the pack XT90 sockets: red lead on the + side of the connector, black on the - side (moulded + mark: check the connector, EST), pack voltage 3.8 V per cell storage (EST); polarity matches the aircraft XT90 pins before the first plug-in.'],
     safety=['A shorted LiPo can start a fire: one lead at a time, cut ends insulated before the second cut, pack on the opened LiPo pouch (W03), the sand (C10) within reach.'],
     chip=dict(kind='bench', text='Away from the aircraft, pack on the LiPo pouch: cut ONE lead, insulate it, solder it; then the other'),
     callouts=[('PWR-001', 'Pack RDQ 2800 mAh 4S: XT60 cut off, XT90 sockets (female) soldered on (AM-071 M-1)')])

step(id='E4a', title='XT90 pins on the aircraft tail',
     line='Dry-fit the tail XT90 pins (male) in the pack sockets to set the route; tape it; UNPLUG.',
     tools='multimeter, foam tape, cable ties', check='Polarity: red to +, black to -; pack unplugged when done',
     min=20,
     need=['XT90 male (pins) pigtail with 12 AWG tail (BOM W10); 12 AWG silicone wire for the two battery pairs (BOM W10 pigtails and W11 12 AWG, about 0.65 m of conductor in all: CAD lengths in HRN-001, EST); pack lead extension: 2 x about 50 mm of 12 AWG silicone with 2 solder splices and 3 mm heat-shrink. The drawn run E-HRN-13 is 80 and 86 mm per strand with the pack at its flying position (T-335; it was about 133 mm with the pack drawn at the forward stop) and the RDQ pack lead is 80 mm, so a shorter extension may do: cut it to suit with the pack in place (EST, allow for the splice overlap)'],
     fit=['Dry-fit only (AM-078 C-2): the pack stays UNPLUGGED until the first power-up in E7. Plug the aircraft XT90 pins into the pack lead XT90 sockets from aft (15 mm each half, EST); the XT90 pair stays outboard of the pack end (y 53-74 mm, EST) so you can unplug it in the field; foam-tape it to the skin and tie it (CAD edge E-HRN-21). The aircraft tail (12 AWG pair E-HRN-12) is soldered to the FC BAT-IN and outer GND pads in E6a, then the 12 AWG pair E-HRN-15 from the FC BAT-OUT pad and the GND pad next to it to the ESC battery pads.'],
     checks=['Check polarity with a multimeter: pack + to the FC BAT-IN pad (the wire to the BAT-IN pad is red), and from BAT-OUT to the ESC BAT +.'],
     callouts=[('HRN-002', 'XT90 male (pins) + 12 AWG tail')])

step(id='E4b', title='Pack leads and balance lead',
     line='Tape the pack power leads and the balance lead along the skin; balance plug on the pack top.',
     tools='tape', check='Leads under tape, not pinched', min=20,
     need=['Balance lead (comes on the pack, BOM W01); 12 AWG extension from E4a (BOM W11)'],
     fit=['Vendor leads taped to the skin along their route; splice the 12 AWG extension (E4a) into each power lead on the exposed run, 3 mm heat-shrink over each splice (the extension is not drawn: CAD draws the full run as E-HRN-13).'],
     checks=['No tension on the connectors.'],
     callouts=[('E-HRN-13', 'Pack power leads'), ('E-HRN-14', 'Balance lead')])

step(id='E5', title='Pack straps',
     line='Pass each of the two straps round the tray plate and over the pack and close the buckle.',
     tools='two pack straps (W08), hands only', check='Pack does not move when you shake the aircraft; XT90 still unplugged', min=10,
     fit=['Two 20 x 300 mm straps (BOM W08, qty 2; each cut to 282 mm: the loop is about 230 mm, the rest is overlap, EST) at y +-35 mm, i.e. outboard of the hub collar (y +-12): over the pack top (over the balance lead), over the front edge of the foam block, round the tray plate front edge at the hub aft face, under the tray plate, round the plate aft end and back up behind the pack. Buckle each over the pack. The CAD thickness 1.6 mm is EST. The bridge tube is NOT enclosed any more (D-224 rung 3a).'],
     checks=['Both straps tight: pack does not move.'],
     callouts=[('PWR-002', 'Pack straps 20 x 300 mm (2)')])

step(id='E6a', title='Solder the battery path',
     line='Solder the XT90 tail to FC BAT-IN / GND, then FC BAT-OUT / GND to the ESC BAT pads (12 AWG pairs).',
     tools='soldering station (Jacobs EL), solder, flux, wire strippers, heat-shrink, multimeter',
     check='Red to +, black to -; no short BAT to GND; pack UNPLUGGED', min=60,
     need=['ESC capacitor 35 V 470 uF (comes in the ESC kit, BOM P04)'],
     fit=['(1) the aircraft XT90 pin tail (12 AWG pair E-HRN-12) to the FC BAT-IN (red) and GND (black) pads on the inboard edge of the Kakute lower board (the battery current must pass through the FC current sensor, AM-071 C-1); the GND wire from the XT90 goes to the outer GND pad (front corner) and passes over the BAT-OUT pair; (2) the 12 AWG pair E-HRN-15 from the FC BAT-OUT (red) and GND (black) pads to the ESC battery pads; the ESC GND goes to the GND pad next to BAT-OUT; both pairs run under the cover (routes in the CAD).', '(3) Solder the ESC capacitor (35 V 470 uF from the ESC kit) across the ESC battery pads, + to BAT+, - to GND. Check that it fits under the bay cover, and weigh it (not in the CAD).'],
     checks=['Meter: no short between BAT and GND at the XT90 tail.'],
     safety=['Pack XT90 UNPLUGGED while soldering; soldering only in the Electronics Lab with fume extraction.'],
     fab=dict(kind='solder', pid='AVN-002', text='SOLDER  XT90 tail to FC BAT-IN / GND; FC BAT-OUT / GND to the ESC (12 AWG)'),
     callouts=[('E-HRN-12', 'Battery tail to FC BAT-IN / GND'), ('E-HRN-15', 'FC BAT-OUT / GND to ESC BAT pads')])

step(id='E6', title='Solder the phase leads',
     line='Solder the 12 phase leads (fed out of the ditch in B2c) to the ESC motor pads; heat-shrink.',
     tools='soldering station (Jacobs EL), solder, flux, wire strippers, helping hands, heat-shrink, multimeter',
     check='Continuity pad to motor winding; no short between phases; pack UNPLUGGED', min=150,
     fit=['LAY (the battery path is soldered in E6a): the 12 phase leads (free ends from B0 / B2c) to the ESC motor pads; heat-shrink every joint. The ESC signal lead to the FC has 5 conductors (no VBAT).', 'Which motor goes to which FC output (A.param, quad X, belly = hover front): output 1 = LR motor, MR prop, CCW; 2 = UL, MR, CCW; 3 = LL, MRP, CW; 4 = UR, MRP, CW. Motor test order A, B, C, D turns outputs 1, 4, 2, 3 = LR, UR, UL, LL. The ESC board may number M1-M4 differently: the motor test decides.'],
     checks=['Continuity each phase to the winding; no short.', 'No power-up yet: the first power-up is in E7, props off.'],
     safety=['Pack XT90 UNPLUGGED (left apart since E4a) while soldering and until every joint is checked; soldering only in the Electronics Lab with fume extraction.'],
     fab=dict(kind='solder', pid='PRP-003', text='SOLDER  12 phase leads to the ESC motor pads'),
     callouts=[('E-HRN-02', 'Phase leads UR to motor pads'), ('E-HRN-03', 'Phase leads, next motor')],
     hold=True, cp=['Continuity each phase; no short between phases.', 'Pack stays unplugged; no power-up yet.'])

step(id='E7', title='Bay cover',
     line='Print the bay cover; lower it over the FC (annex on the left) and the ESC; foam tape and two ties.',
     tools='printer, foam tape, ties', check='Cover and FC annex (with its aft roof over the carrier and RX, D-272) fit; leads and antennas drop into the bottom-open slots; CAD AVN-008 mass in printed_mass.json (14.6 g with the T-092 annex)', min=20,
     need=['PETG (R03). Print file: AVN-008.stl (qp/A/drawings/out/stl/)', 'For the final prop fit: APC 9x4.5MR/MRP props (BOM P02), 4 x M5 nyloc (R05), threadlocker (W06)'],
     make=['AVN-008: 0.4 mm hood (D-272, was 0.5 mm; printed), x 22.5-114.5 mm, |y| <= 26.5 mm, roof 45 mm over the FC up to x 72 and 32.5 mm over the ESC, plus the FC annex on the -y side (T-092, D-239: x 22.5-72.2 mm, y -26.5 to -99.0 mm, roof 45 mm like the cover, over the FC at y -75 mm and the leads that cross to the main cover) and, since T-115 / D-272, the FC annex continues aft as a low roof (outer 29.9 mm above the skin datum, x 72.2-114.5 mm, y -26.5 to -123.6 mm) over the carrier arms, the four pads and the RX (the old RX hood is deleted; the RX now sits at x 80-102 mm, y -81.5 to -68.5 mm); two bottom-open antenna slots in its aft wall at x 114.5; the walls stand on the skin (no plate, T-077 p5).'],
     fit=['First power-up with the cover OFF and no props: check the elevon directions and the tilt tests (E3h), the servo endpoints with the clevis pins off first (D5b), then the motor test (order A, B, C, D = LR, UR, UL, LL; directions per E6). If a motor turns the wrong way, swap two of its phase leads. If the wrong station turns, correct the signal wire order, not the phase leads. Unplug the pack before any change.', 'Then, pack unplugged, lower the cover (40 mm) onto the skin, the annex over the FC mount and the receiver; the GPS lead, the battery tail and the two taped antennas drop into the bottom-open slots in the walls (the RX and I2C leads are already inside); tape and tie.', 'Cant check, props off: look along each arm and tick the lean direction of each motor (B0i). UR mirrors UL, LL mirrors LR.', 'Final prop fit, only after the motor test, pack unplugged: adapter screws with threadlocker (W06), prop as marked in B1b, washer, M5 nyloc. UR + LL = MRP clockwise; UL + LR = MR counter-clockwise. Spin each prop by hand: no rub on the arm or the wing.'],
     checks=['Final weigh-in: record the mass; 1.981 kg is predicted (EST, D-292; 0.95 m wing with the fixed strips). Up to 2.02 kg: go. Over 1.99 kg: no level flight before the airspeed sensor is calibrated (TP-24); after that transitions in still air only (hand reading under 1 m/s) until TP-11 has measured a CLmax of 0.77 or more (D-308). Over 2.02 kg: no transition (CL-A-WINDOW-MASS, D-297; go / no-go table in TEST-PLAN-O4B, Flight settings). Without `spin_cap.lua` or `landing.lua` no flight, without `entry.lua` hover only (TEST-PLAN-O4B TP-2 step 7a and 2.0b); flying position: put the pack where the balance reads 24.0 to 30.35 mm aft of the leading edge (hard aft limit 30.75 mm, D-280, D-293), and at most 5 mm to the left or right of the middle.', 'Weigh-and-balance gate: weigh and balance the bare aircraft. Extra mass (tape, epoxy, repairs) may sit 17 to 48 mm aft of the leading edge with the pack fixed, up to 78 mm if the pack is moved.', 'First power-up: NO PROPS fitted, then plug the pack XT90 for the first time; props stay off for every bench power-up.'],
     safety=['Props OFF before the pack is plugged in (first power-up); LiPo on the fire mat, bag within reach.'],
     fab=dict(kind='print', pid='AVN-008', orient='roof up, open side down (EST)', text='PRINT  PETG  AVN-008.stl (qp/A/drawings/out/stl/)'),
     callouts=[('AVN-008', 'Bay cover with FC annex: PETG 0.4 mm, 14.6 g (T-092, D-272)')],
     hold=True, cp=['Weigh-in: record it (1.981 kg predicted, D-292). Up to 2.02 kg go (over 1.99 kg with the limits of D-308: calibrated airspeed sensor and still air until TP-11 gives 0.77); over that no transition (D-297, D-300).', 'Pack where the balance reads 24.0 to 30.35 mm aft of the leading edge (D-280, D-293).', 'Props OFF, then plug the pack: first power-up. Props go on last, after the motor test.'])

BY_ID = {s['id']: s for s in S}
