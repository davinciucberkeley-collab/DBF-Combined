"""make_build_guide_a.py - writes redesign/qp/A/BUILD-GUIDE-A.md, the written build guide of concept A.

    python -I redesign/qp/A/make_build_guide_a.py

Sources (nothing is typed twice): step ids, parts and motions from cad/a_assembly_plan.py; stage grouping from
showcase/concept-a/render_build_a.py (STAGES); part names and CAD masses from cad/a_model.py (PARTS); BOM lines from
cad/parts_links_a.py MAP + BOM-A.csv; the instructions, checks and EST times from cad/a_build_steps.py. The film
(render_build_a.py) reads the same a_build_steps.py, so guide and film follow one script.
"""
import csv
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(HERE, 'cad')
RED = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, CAD)
import a_assembly_plan as plan      # noqa: E402
import a_build_steps as bs          # noqa: E402
import a_model as m                 # noqa: E402
import parts_links_a as pl          # noqa: E402
import secure_a                     # noqa: E402  (F11: how each step's parts are secured, from the CAD interface edges)

STAGES = pl.STAGES
PLAN = {s[0]: s for s in plan.STEPS}
BOM = {r['id']: r for r in csv.DictReader(open(os.path.join(HERE, 'BOM-A.csv'), encoding='utf-8'))}

# ---- T-123b (audit C2): tube sizes, BOM ids, quantities and masses come from the CAD constants and BOM-A.csv
import math                         # noqa: E402
from amodel.common import tube_g    # noqa: E402


def _sz(od, id_):
    return '%dx%d' % (round(od * 1e3), round(id_ * 1e3))


def _stock(sz):
    for i_, r_ in BOM.items():
        if ('tube %s mm' % sz) in r_['item'] and int(r_['qty']) > 0:
            return i_
    raise SystemExit('no BOM tube row with qty > 0 for ' + sz)


ARM_SZ, DBL_SZ = _sz(m.ARM_OD, m.ARM_ID), _sz(2 * m.DBL_RO, m.ARM_OD)     # doubler stock ID = arm OD nominal (wing.py DBL_RI note)
STR_SZ, RIB_SZ, SPAR_SZ = _sz(m.STRUT_OD, m.STRUT_ID), _sz(m.RIB_OD, m.RIB_ID), _sz(m.SPAR_OD, m.SPAR_ID)
FIN_SZ = _sz(m.FIN_OD, m.FIN_ID)
ARM_B, DBL_B, STR_B, RIB_B, SPAR_B, FIN_B = (_stock(x_) for x_ in (ARM_SZ, DBL_SZ, STR_SZ, RIB_SZ, SPAR_SZ, FIN_SZ))
ARM_G = tube_g(2 * m.R_M, m.ARM_OD, m.ARM_ID)                              # same density (1600 kg/m3) as the CAD part mass
STR_L = math.hypot(m.STRUT_E[0] - m.STRUT_S[0], m.STRUT_E[1] - m.STRUT_S[1]) * 1e3
QTY = {k_: int(v_['qty']) for k_, v_ in BOM.items()}
PACK_MOVE = -m.T115_PACK_DX * 1e3                                          # pack moved forward by D-272 (CHANGE-LOG D-272)
CONS = ('CF tubes %s (%s x %d), %s (%s x %d: spar and doublers), %s (%s x %d: arms), %s (%s x %d: fin ribs), %s (%s x %d: struts)'
        % (FIN_B, FIN_SZ, QTY[FIN_B], SPAR_B, SPAR_SZ, QTY[SPAR_B], ARM_B, ARM_SZ, QTY[ARM_B], RIB_B, RIB_SZ, QTY[RIB_B], STR_B, STR_SZ, QTY[STR_B]))
assert DBL_B == SPAR_B                                                     # doublers are cut from the second spar-size tube
GITHUB = 'https://github.com/davinciucberkeley-collab/DBF-Combined/blob/redesign/v1/redesign/'
FILM = 'assets/animation/build/a-stage-%02d.mp4'
PRINT_G_PER_H = (14.0, 24.0)


def hm(minutes):
    h, mm = divmod(int(round(minutes)), 60)
    return ('%d h %02d min' % (h, mm)) if h else '%d min' % mm


def key_of(pid):
    return re.sub(r'-(UR|UL|LR|LL|RU|RL|LU|[RLC])$', '', pid)


def clean_name(n):
    n = re.sub(r'\s*\((UR|UL|LR|LL|R|L)[,;)][^)]*\)?', '', n)
    n = re.sub(r'\s*\((UR|UL|LR|LL|R|L)\)', '', n)
    return n.split(' (')[0].split(';')[0].strip()


def bom_for(pid):
    mp = next((x for x in pl.MAP if pid.startswith(x[0])), None)          # first match, as parts_links_a.py (it rejects shadowed entries)
    if not mp:
        return '-'
    return ', '.join('%s %s' % (b, BOM[b]['ship_group']) for b in mp[2] if b in BOM)


def parts_table(step_id):
    ids = list(PLAN[step_id][2])
    groups = {}
    for pid in ids:
        groups.setdefault(key_of(pid), []).append(pid)
    rows = []
    for k, pp in groups.items():
        p0 = m.PARTS[pp[0]]
        mass = sum(m.PARTS[x]['mass_g'] for x in pp)
        rows.append('| `%s` x%d | %s | %s | %s | %.1f |' % (k if len(pp) > 1 else pp[0], len(pp), clean_name(p0['name']).replace('|', '\\|'),
                                                     'made' if p0['make_or_buy'] == 'make' else 'bought', bom_for(pp[0]), mass))
    return rows, sum(m.PARTS[x]['mass_g'] for x in ids)


def stage_of(step_id):
    for si, (t, ids) in enumerate(STAGES):
        if step_id in ids:
            return si
    return None


def main():
    out = []
    A = out.append
    order = [sid for _, ids in STAGES for sid in ids]
    assert sorted(order) == sorted(s[0] for s in plan.STEPS), 'stage list and plan differ'
    steps = {s['id']: s for s in bs.S}
    global SECURE
    SECURE = secure_a.compute()
    tot_min = sum(steps[i]['min'] for i in order)
    placed_total = sum(m.PARTS[p]['mass_g'] for p in {p for s in plan.STEPS for p in s[2]})          # a part listed in a bench step and again in its dock step (B0 / B1, A2b-A5 / A2) counts once
    all_total = sum(p['mass_g'] for p in m.PARTS.values())

    A('# Concept A build guide (scaled quad tailsitter)')
    A('')
    A(('Status `PROPOSED`, nothing built yet. Written for a team of four students at Jacobs Hall. It follows the @N@ steps of `qp/A/cad/a_assembly_plan.py` in the order of the build film ("How it\'s built" in the Explorer), stage by stage. '
      'Each step says what you need, how to make the part, how to fit it, what to measure before you go on, the safety points and a time (`EST`). '
      'Every number is taken from a repo file (CAD parameters in `qp/A/cad/amodel/*.py`, `BOM-A.csv`, `MASS-GATE.md`, `review/QP-5/ARMS.md`, `review/QP-5/HARNESS-ENCLOSED.md`, `review/QP-4/FIXES2.md`) or is marked `EST`; `-` means the repo does not have it. '
      'This file is generated by `python -I redesign/qp/A/make_build_guide_a.py` from `qp/A/cad/a_build_steps.py` (the same script drives the cards of the film), so edit the script, not this file.'.replace('@N@', str(len(plan.STEPS)))))
    A('')
    A('**Rule of the build: the CAD is the drawing.** Every part is made to the CAD shape and size; weigh it against the CAD mass in this guide (parts weigh within +-10-15 %, `EST`) and write the number in the build log. A part that does not fit its neighbour at the dry-fit is a CAD question: stop and ask, do not file it to fit.')
    A('')
    A('## Contents')
    A('')
    A('1. Before you start: people, tools, consumables, safety')
    A('2. Cut list and print list (make these first)')
    A('3. Cure plan: how the 24 h waits are batched')
    for si, (t, ids) in enumerate(STAGES):
        A('%d. Stage %d: %s (steps %s)' % (4 + si, si + 1, t, ', '.join(ids)))
    A('14. After the last step: weigh-in, CG, power-up (props off)')
    A('15. Time summary, mass running total, open items')
    A('')

    # ------------------------------------------------------------------ 1 before you start
    A('## 1. Before you start')
    A('')
    A('**People and room.** Four builders. Every builder needs the Jacobs Hall Makers Pass (paid outside the $2,000 budget, project rule) and the trainings for the equipment they use: 3-D printer, laser cutter, soldering (Electronics Lab). Fall access ends 18 Dec 2026; spring trainings run only early in the term (`BUILD-GUIDE.md` K09-L, "Access"; `SCHEDULE-A.md`: Jacobs closed 19 Dec - 18 Jan assumed): plan the printing and the soldering inside the open weeks.')
    A('')
    A('**Where each job is done** (from `SCHEDULE-A.md`, `BUILD-GUIDE.md` K09-L "Tools Jacobs has"):')
    A('')
    A('| Job | Where | Note |')
    A('|---|---|---|')
    A('| 3-D printing (PETG) | Jacobs Prusa printers | The K09-L guide says the Jacobs page does not say PETG; SCHEDULE-A PR1 plans PETG at Jacobs. Confirm with the staff before the first print (open item). |')
    A('| Foam cores and fairings (XPS) | Jacobs ShopBot CNC router (D-203) | **Assumed, not confirmed** (user, 2026-11-16): ask the staff that XPS may go on the ShopBot and book the training. CAM toolpaths not made yet (`-`). |')
    A('| Backup: hot-wire foam cutting | Team workspace W (`SCHEDULE-A.md` B1); hot wire is not a Jacobs tool | Only if the ShopBot is refused for foam. The gear is not in BOM-A: about $62.55 (K09-L lines G11 + H05, priced 2026-11-14). |')
    A('| Gauges and backup templates, laser-cut ply | Jacobs laser cutter | S5010 gauge / template files are not made yet (`-`). |')
    A('| Soldering, heat-shrink, multimeter | Jacobs Electronics Lab (studio 110), in-lab only, with fume extraction | Steps E3b and E6. |')
    A('| Epoxy, CA, assembly | Team workspace W | Cures take 24 h each (K09-L practice); see section 3. |')
    A('')
    A('**Tools to have on the bench.** In the BOM: digital scale 0.1 g (G07), 10 kg load cell (G02), caliper (G06), IR thermometer (G08), multimeter (G09), hex keys (G10), stripper, flush cutter, tweezers, knife and adjustable wrench (G11), goggles (C09), mixing cups (C02), brushes (C03), gloves (C04), masks (C05), tapes and small consumables (C06), hardboard, dowel, 1.90 mm and No. 58 drill bits (C07), syringe (C08). From the Jacobs workshops (provided with the Maker Pass, `knowledge/2026-12-24-jacobs-tools.md`): soldering station and solder, heat gun, bench supply, steel rule, screwdrivers, pliers, wrenches. Not stated on their pages, assumed until checked after the break (AM-458 D13): tube cutter or fine saw, end mills, boring head, reamers, printing with our own PETG, cutting carbon, epoxy lay-up.')
    A('')
    A('**Consumables from BOM-A:** foam R01; ' + CONS + '; PETG R03; 5 min epoxy R18, lay-up epoxy T4; fasteners R05; hinge tape R17; foam-safe glue R07; threadlocker W06; heat-shrink W05; 18 AWG ETFE wire W07; XT90 pigtails W10; 12 AWG wire W11; shelf liner W09 (pack pad); silicone sheet S1 (flight controller pads, damper seals); lead sheet R11; silicone fluid R12.')
    A('')
    A('**Safety, for the whole build:**')
    A('')
    for s_ in bs.SAFETY_ALL:
        A('- ' + s_)
    A('')

    # ------------------------------------------------------------------ 2 cut + print list
    A('## 2. Cut list and print list')
    A('')
    A('### Tube cut list (lengths from the CAD)')
    A('')
    A('| Part | Tube | Length (mm) | Qty | Step | CAD mass (g) | Source |')
    A('|---|---|---|---|---|---|---|')
    A('| Spar `WNG-002` | %s CF (%s, tube 1) | %.0f | 1 | A2 | %.1f | `common.py` `B` |' % (SPAR_SZ, SPAR_B, m.B * 1e3, m.PARTS['WNG-002']['mass_g']))
    A('| Arm tubes `CGE-002-A/B` | %s CF (%s, tubes 1 and 2) | %.1f | 2 | B0a | %.1f each | `wing.py` `2 x R_M` (D-202) |' % (ARM_SZ, ARM_B, 2 * m.R_M * 1e3, m.PARTS['CGE-002-A']['mass_g']))
    A('| Bridge `CGE-004` | %s CF (R02, offcut after the two fin tubes; D-206) | %.0f | 1 | B0a | %.1f | `wing.py` `BR_X1 - BR_X0` |' % (_sz(m.BR_OD, m.BR_ID), (m.BR_X1 - m.BR_X0) * 1e3, m.PARTS['CGE-004']['mass_g']))
    A('| Doublers `CGE-009-*` | %s CF (%s, second tube) | %.0f | 4 | B0a | %.1f each | `wing.py` `DBL_S0`, `DBL_S1` (D-202) |' % (DBL_SZ, DBL_B, (m.DBL_S1 - m.DBL_S0) * 1e3, m.PARTS['CGE-009-UR']['mass_g']))
    A('| Pins `CGE-010-*` | %.0f mm CF rod (R14) | %.1f-%.1f / %.1f | %d + 1 | B0a | %.2f-%.2f | `wing.py` `PIN_L`, `PINC_X0` (D-202) |' % (m.PIN_D * 1e3, min(m.PIN_L.values()) * 1e3, max(m.PIN_L.values()) * 1e3,
        (m.HUB[0] + m.BLK_X[1] - m.PINC_X0) * 1e3, len(m.PIN_L), m.PARTS['CGE-010-LR']['mass_g'], m.PARTS['CGE-010-C']['mass_g']))
    A('| V struts `CGE-005-*` | %s CF (%s) | %.1f | 2 | B0 | %.1f each (CAD part value, EST) | `wing.py` `STRUT_S`, `STRUT_E` |' % (STR_SZ, STR_B, STR_L, m.PARTS['CGE-005-R']['mass_g']))
    A('| Fin ribs `FIN-002-*` | %s CF (%s) | %.1f | 2 | C1 | %.1f each (from the drawn %.1f mm, D-200) | `wing.py` `RIB_X1 - RIB_X0` |' % (RIB_SZ, RIB_B, (m.RIB_X1 - m.RIB_X0) * 1e3, m.PARTS['FIN-002-R']['mass_g'], (m.RIB_X1 - m.RIB_X0) * 1e3))
    A('| Fin tubes `FIN-001-*` | %s CF (%s) | %.1f | 2 | C6 | %.1f each | `common.py` `2 x FIN_H` (T-084) |' % (FIN_SZ, FIN_B, 2 * m.FIN_H * 1e3, m.PARTS['FIN-001-R']['mass_g']))
    A('')
    A('Cut square: tape round the cut line, cut through the tape, sand the end flat. Wear a mask or cut wet.')
    A('')
    # X7: the print list is built first, so the intro counts and every row come from the same generated list
    pr = {}
    for sid in order:
        for pid in PLAN[sid][2]:
            if m.PARTS[pid]['material'].startswith('PETG') or m.PARTS[pid]['material'] == 'PETG + silicone':
                kk = key_of(pid)
                kk = 'WNG-003/4/5' if kk in ('WNG-003', 'WNG-004', 'WNG-005') else kk
                pr.setdefault(kk, []).append((pid, sid))
    notes = {
        'CGE-001': 'walls: 2.0 mm over the outer 12 mm of each arm socket (D-196), 1.2 mm bridge sleeve, 0.8 mm webs; orientation `-`',
        'CGE-003': '100 % infill (SOLID, 4 perimeters, 0.2 mm layers; T-135: only the solid cup is analysed), sleeve (arm axis) vertical, motor plate standing as a wall (D-272, T115_cup_fea.md: interlayer 0.63 vs 1.06 plate-flat in the S2 strike); 4.8 mm lead hole, screw-head pockets (D-197)',
        'WNG-008': 'single %.1f mm wall, vase mode (CAD note, EST)' % (m.CAP_WALL * 1e3), 'AVN-008': '%.1f mm shell (EST)' % (m.COV_T * 1e3), 'HRN-003': '%.1f mm walls (EST)' % (m.RW_T * 1e3), 'HRN-004': '%.1f mm walls (EST)' % (m.CD_T * 1e3),
        'WNG-003/4/5': 'tube %.1f mm outside, 4 mm bore, 20 mm long' % (2 * m.PLUG_R * 1e3),
        'WNG-009': 'plus about 0.6 g silicone fluid each (R12)', 'WNG-010': 'rotor: slide fit in the 0.30 mm gap: test print',
        'AVN-010': 'FC posts plain (no holes, no nut pockets: the FC nuts sit under the carrier plate, E3a, T-135); bosses 6 x 6 mm to the pad plane', 'CGE-008': '%.1f mm floor plate with ribs' % (m.TRAY_PLATE_T * 1e3), 'GER-001': 'plate faces aft'}
    LINKS = json.load(open(os.path.join(HERE, 'drawings', 'out', 'links.json'), encoding='utf-8'))
    STL_DIR = os.path.join(HERE, 'drawings', 'out', 'stl')

    def stl_cell(pid):
        url = LINKS.get(pid, {}).get('stl_url')
        if not url:
            raise RuntimeError('print list: links.json has no stl_url for printed part %s' % pid)
        name = url.rsplit('/', 1)[1]
        if not os.path.isfile(os.path.join(STL_DIR, name)):
            raise RuntimeError('print list: linked STL is missing: %s' % name)
        return name, url

    rows_pl = []
    tp = 0.0
    tm_lo = tm_hi = 0.0
    used_names = set()
    n_pieces = 0
    for k, lst in sorted(pr.items()):
        g = m.PARTS[lst[0][0]]['mass_g']
        pids = sorted({p for p, _ in lst})
        n = len(pids)
        t_lo, t_hi = g / PRINT_G_PER_H[1] * 60, g / PRINT_G_PER_H[0] * 60
        tm_lo += n * t_lo
        tm_hi += n * t_hi
        tp += n * g
        n_pieces += n
        cells = []
        for p in pids:
            name, url = stl_cell(p)
            used_names.add(name)
            if k != 'CGE-003' or p == 'CGE-003-UR':          # four identical cups: one file
                cells.append('[%s](%s) ([view](%s))' % (name, url.replace('/blob/', '/raw/', 1), url))
        if k == 'CGE-003':
            cells[0] += ' **print this one file %d times** (all four cups are the same part)' % n
        rows_pl.append('| `%s` %s | %d | %s | %.1f | %s | %s | %s |' % (
            k, NAME_OVR.get(k) or clean_name(m.PARTS[lst[0][0]]['name'])[:42], n, ', '.join(sorted({s for _, s in lst})), g,
            '%d-%d min' % (max(3, round(t_lo)), max(5, round(t_hi))), '; '.join(cells), notes.get(k, '')))
    if len(used_names) != n_pieces:
        raise RuntimeError('print list: two printed parts share one STL file')
    unlisted = sorted(f for f in os.listdir(STL_DIR) if f.lower().endswith('.stl') and f not in used_names)

    A('### Print list (PETG, 0.2 mm layer, 0.4 mm nozzle EST)')
    A('')
    A('File names follow `<part id>.stl`. The STL files are exported from the CAD (`a_model.py`) into `redesign/qp/A/drawings/out/stl/`: this list links %d files for %d printed pieces in %d part rows; one cup file serves all four cups (the File column: download link, then the GitHub 3-D viewer). Files in that folder not in this list: %s. Piece counts per sheet are in `redesign/qp/A/drawings/out/DRAWINGS-A.md`. Orientation and settings below are `EST` unless a repo file says so; print times are `EST` at %.0f-%.0f g/h (K09-L `team/G3/PRINT-LIST.md`, rows 8, 13, 18) and are machine time, not hands-on time.' % (
        n_pieces - len({p for p, _ in pr['CGE-003']}) + 1, n_pieces, len(pr), ', '.join('`%s`' % f for f in unlisted) or 'none', PRINT_G_PER_H[0], PRINT_G_PER_H[1]))
    A('')
    A('| Part | Qty | Step | Mass each (g) | Print time (EST) | STL file | Note |')
    A('|---|---|---|---|---|---|---|')
    out.extend(rows_pl)
    A('')
    A('Printed mass %.0f g in %d parts; machine time EST %.1f-%.1f h in total (a bed holds many small parts: print them in batches). The 1 kg PETG spool of BOM R03 holds about seven times this mass: there is room for reprints. (The elevon balance tabs, 0.5 g each pair, are CF-reinforced PETG strips cut by hand, not printed.)' % (tp, n_pieces, tm_lo / 60, tm_hi / 60))
    A('')

    # ------------------------------------------------------------------ 3 cure plan
    A('## 3. Cure plan')
    A('')
    A('Epoxy cures 24 h before a bond takes load (K09-L `BUILD-GUIDE.md` practice; read the pot label: the 5 minute epoxy is BOM R18, the laminating epoxy T4). `SCHEDULE-A.md` plans 6 serial 24 h cures; batch the bonds so that you wait six times, not once per step:')
    A('')
    A('| Wait | After step | What cures together |')
    A('|---|---|---|')
    A('| 1 | A5 | spar bond (A2) and the five plugs (A3-A5) |')
    A('| 2 | B0 (before the leads are threaded) | arms, bridge, struts, cups and centre node bonded into the hub on the bench; the clamp bonds of B1 cure with wait 3 |')
    A('| 3 | C1 | tray (B3), damper housings (B4), rib saddles (B2), ribs (C1) |')
    A('| 4 | C2b | elevon balance (C2), lens caps (C2a, C2b) |')
    A('| 5 | C6 | root blocks (C5), fin tubes (C6), fairings (C3, C4) |')
    A('| 6 | C9 | feet (C7-C9), then servo horns (D3) |')
    A('')
    A('Do the wire, servo and avionics steps (stages 8-10) while a wait runs on another sub-assembly if the people allow it; the electrical steps need only the cured structure.')
    A('')

    # ------------------------------------------------------------------ stages
    run = 0.0
    seen = set()          # parts already counted: a part built on the bench and docked in a later step is listed twice but counted once
    n_done = 0
    stage_rows = []
    for si, (stitle, ids) in enumerate(STAGES):
        smin = sum(steps[i]['min'] for i in ids)
        stage_rows.append((si + 1, stitle, len(ids), smin))
        A('## Stage %d: %s' % (si + 1, stitle))
        A('')
        A('Film clip: `%s` (Explorer, "How it\'s built", stage %d). Steps %s. Hands-on time EST %s.' % (FILM % (si + 1), si + 1, ', '.join(ids), hm(smin)))
        A('')
        for sid in ids:
            st = steps[sid]
            n_done += 1
            pl_ = PLAN[sid]
            A('### %s. %s' % (sid, st['title']))
            A('')
            A('*Step %d of %d. Plan caption: %s*' % (n_done, len(order), pl_[1].split(' (')[0] if sid not in ('B0', 'B2c', 'D0', 'E3b', 'E4b', 'E6') else pl_[1]))
            A('')
            A('**Do this:** %s' % st['line'])
            A('')
            A('**Time (EST):** %s hands-on.%s' % (hm(st['min']), ('  **Cure / wait:** ' + st['cure'] + '.') if st['cure'] else ''))
            A('')
            if pl_[2]:
                rows, msum = parts_table(sid)
                A('**Parts (CAD id, BOM-A line, CAD mass):**')
                A('')
                A('| CAD id | Part | Made / bought | BOM line | CAD mass (g) |')
                A('|---|---|---|---|---|')
                out.extend(rows)
                A('')
                new = [p for p in pl_[2] if p not in seen]
                seen.update(pl_[2])
                mnew = sum(m.PARTS[p]['mass_g'] for p in new)
                run += mnew
                again = '' if len(new) == len(pl_[2]) else ' %.1f g of it is new: the other parts were already counted in an earlier bench step;' % mnew
                A('Mass placed by this step %.1f g;%s running total of placed parts %.1f g (CAD; the harness lump HRN-001 and the hardware lump HRD-001 are not placed parts).' % (msum, again, run))
                A('')
            else:
                A('**Parts:** none placed (marker step: it lays wires or threads leads). Wires used: see the checks below and `review/QP-5/HARNESS-ENCLOSED.md`.')
                A('')
            if st['need']:
                A('**You need:**')
                A('')
                for x in st['need']:
                    A('- ' + x)
                A('')
            A('**Tools:** %s.' % st['tools'])
            A('')
            if st['make']:
                A('**Make it:**')
                A('')
                for x in st['make']:
                    A('- ' + x)
                A('')
            if st['fit']:
                A('**Fit it:**')
                A('')
                for x in st['fit']:
                    A('- ' + x)
                if pl_[4]:
                    A('- Motion (CAD, checked by `a_assembly.py`): along %s for %g mm.' % (tuple(int(v) for v in pl_[3]), pl_[4]))
                A('')
            if SECURE.get(sid):
                A('**Secured by** (CAD interface edges, `cad/secure_a.py`): ' + secure_a.banner(SECURE[sid], st.get('cure', '')) + '.')
                A('')
            if st['checks']:
                A('**Checkpoint (do not go on until it passes):**')
                A('')
                for x in st['checks']:
                    A('- [ ] ' + x)
                A('')
            if st['safety']:
                A('**Safety:**')
                A('')
                for x in st['safety']:
                    A('- ' + x)
                A('')
    # ------------------------------------------------------------------ final
    A('## 14. After the last step')
    A('')
    A('1. **Weigh-in, CG and first power-up:** do the checks of step E7 (weight limit, pack position, props off). Also: the CG must be within 5 mm laterally (`params-A.json`, A-P4), and the CAD basic mass to compare with is %.1f g (placed parts %.1f g plus the harness lump %.1f g and the hardware lump %.1f g).' % (all_total, placed_total, m.PARTS['HRN-001']['mass_g'], m.PARTS['HRD-001']['mass_g']))
    A('2. **Controls.** Each elevon +-20 deg (servo limit), stops at +-21 deg; both surfaces move the right way for the stick (EST: check with the TX, props off).')
    A('3. **Tap test.** Tap each arm: first arm mode 23 to 35 Hz, four arms within 8 %; static check 0.90 kg at the motor, 2.9 mm or less; below 1.6 mm re-check the clamp (`TEST-PLAN-O4B.md`).')
    A('4. **Flight card, preflight and batteries.** `qp/A/flight/FLIGHT-CARD-A.md`, `PREFLIGHT-A.md` and `BATTERY-SHEET-A.md`.')
    A('')

    # ------------------------------------------------------------------ summary
    A('## 15. Time summary, running mass, open items')
    A('')
    A('| Stage | Title | Steps | Hands-on EST |')
    A('|---|---|---|---|')
    for n, t, k, mn in stage_rows:
        A('| %d | %s | %d | %s |' % (n, t, k, hm(mn)))
    A('| | **Total** | **%d** | **%s** |' % (len(order), hm(tot_min)))
    A('')
    A('The steps total **%.1f h** hands-on (`EST`; machine time for printing and the 24 h cures are not counted). `SCHEDULE-A.md` plans 53 h of build (range 41-66 h), including 10 h of checks and a 2 h range check (`EST`, K09-L 82 h x 0.65). This guide steps %.1f h plus those 12 h is %.1f h, inside that range.' % (tot_min / 60.0, tot_min / 60.0, tot_min / 60.0 + 12))
    A('')
    A('**Mass check at the end:** the CAD basic mass is %.2f g (`a_model.py`); the pack is 270 g of that.' % all_total)
    A('')
    A('### Open items (not in the repo, or in conflict)')
    A('')
    for x in OPEN_ITEMS:
        A('- ' + x)
    A('')
    A('Source files: `cad/a_assembly_plan.py` (motions, checked by `cad/a_assembly.py`, `cad/out/ASSEMBLY.md`), `cad/a_build_steps.py` (this text), `BOM-A.csv`, `MASS-GATE.md`, `SCHEDULE-A.md`, `params-A.json`, `review/QP-5/ARMS.md`, `review/QP-5/HARNESS-ENCLOSED.md`, `review/QP-4/FIXES2.md`, `BUILD-GUIDE.md` (K09-L, process practice only). GitHub: %sqp/A/BUILD-GUIDE-A.md' % GITHUB)
    A('')
    pins = [m.PARTS[k_]['mass_g'] for k_ in m.PARTS if k_.startswith('CGE-010-')]
    PINC_L = (m.HUB[0] + m.BLK_X[1] - m.PINC_X0) * 1e3
    cage = ['CGE-001'] + [k_ for k_ in m.PARTS if k_[:7] in ('CGE-002', 'CGE-003', 'CGE-004', 'CGE-005', 'CGE-006', 'CGE-007', 'CGE-009', 'CGE-010')]
    cm = lambda pre: sum(m.PARTS[k_]['mass_g'] for k_ in cage if k_.startswith(pre))
    cage_txt = ('hub %.1f + 2 arm tubes %.1f + 4 doublers %.1f + 5 pins %.1f + 4 cups %.1f + bridge %.1f + 2 struts %.1f + 2 clamps %.1f + centre node %.1f = %.1f g without motors and props'
                % (cm('CGE-001'), cm('CGE-002'), cm('CGE-009'), cm('CGE-010'), cm('CGE-003'), cm('CGE-004'), cm('CGE-005'), cm('CGE-007'), cm('CGE-006'), sum(m.PARTS[k_]['mass_g'] for k_ in cage)))
    FIX = []   # (old, new) write-time patches; emptied at T-123d, the stale strings were fixed at source (cad/a_build_steps.py, cad/amodel/wing.py); kept so any future stale text warns
    txt = chr(10).join(out)
    for old, new in FIX:
        if old not in txt:
            print('WARNING: FIX string not found (source text changed?): ' + old[:60])
        txt = txt.replace(old, new)
    out = txt.split(chr(10))
    path = os.path.join(HERE, 'BUILD-GUIDE-A.md')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out))
    print('BUILD-GUIDE-A.md: %d lines, %d steps, %.1f h hands-on EST, printed mass %.0f g' % (len(out), len(order), tot_min / 60.0, tp))


NAME_OVR = {'WNG-008': 'Lens cap with stop bosses', 'WNG-003/4/5': 'Spar plug', 'CGE-006': 'Bridge saddle', 'CGE-007': 'Strut clamp', 'FIN-005': 'Rib saddle', 'WNG-009': 'Hinge damper stator', 'WNG-010': 'Hinge damper rotor'}

OPEN_ITEMS = [
    '**Foam on the Jacobs ShopBot (D-203):** assumed, not confirmed. Ask the staff and book the ShopBot training before the first cut (from 26 Jan, `SCHEDULE-A.md` B1; Jacobs reopens 19 Jan, assumed, and hands-on trainings run only early in the term). Write the CAM toolpaths (two core halves, fin fairings) from `s5010.dat` and `wing.py`. If foam is refused, the backup is the hot wire at workspace W: buy the K09-L G11 + H05 gear (about $62.55, re-price first), which is not in BOM-A.',
    '**S5010 gauge and backup hot-wire templates:** not generated for concept A (`redesign/manufacturing/hotwire.py` is K09-L). The airfoil file is `redesign/subsystems/wing/s5010.dat`.',
    '**Fin rib length (resolved, D-200):** the CAD draws 215.5 mm (x 70.5-286.0 mm); the part mass (now %.1f g) and BOM %s (2 x 0.2155 m) follow the drawing.' % (m.PARTS['FIN-002-R']['mass_g'], RIB_B),
    '**Motor screws (resolved, T-023 F-8):** the X2216 V3 uses the supplied SunnySky X-mount with 4 countersunk M3 screws; the cup screws are 4 x M3x14 SHCS + 4 x M3 nyloc per motor from BOM R05 (propulsion.py PRP-006). Prop adapters ship with the motor (SunnySky page, BOM P01); the X-mount and adapter contents are to be confirmed on receipt.',
    '**Motor direction change:** the ESC configuration steps (BLHeli_S, DShot) are not written for concept A; swapping two phase leads reverses a brushless motor (EST).',
    '**Pad flange bond:** the tray bond width fell from 80 to 59 mm (D-199); no coupon has been run (HARNESS-ENCLOSED D-199.5).',
    '**Hub socket coupon pull test:** still open (ARMS s5, s7): do not fly before it is run.',
    '**Epoxy brand and pot life:** 5 minute epoxy R18 (bought locally), laminating epoxy T4 (US Composites 635 with 556 hardener). Cure times are K09-L practice, read the label.',
    '**Servo centre pulse, screw torques, shrink-tube sizes, solder temperature:** not in the repo; `EST` or "per vendor sheet".',
]

if __name__ == '__main__':
    main()
