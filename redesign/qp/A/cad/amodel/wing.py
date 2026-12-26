"""amodel/wing.py - LANE A (aero and structure): wing core/section, spar + plugs, elevons, elevon balance, lens caps, mechanical
stops, hinge damper, fins, hub, arms, motor cups, bridge, struts, clamps, pack tray (CGE-008), and their edges + builders
build_wing / build_fins / build_cage. Split from a_model.py; no geometry change.

Lane A edits only this file for those parts. It reads shared constants from common.py (C, B, XH, ELEV_*, COORDS, SPAR_*, HUB, YM,
ZM, R_M, CANT, PHI, YFIN, XFIN_T, FIN_H, FIN_OD/ID, PACK_X, TRIM, TRAY_X1, SERVO_Y, SV_Z1): changing those needs coordination
with lanes B and C. Constants defined HERE are lane A's alone: ELEV_LIM, GAP_Y, PLUG_R, R_IN, HUB_R/X0/X1, ARM_OD/ID, BR_*,
STRUT_*, RIB_*, BAL_*, HINGE_Z, CAP_*, BOSS_*, RHO_PETG, DMP_*, cove XL, core_loop.
"""
from .common import *   # noqa: F401,F403  (shared constants, frames, airfoil helpers, P/E registries)

# ------------------------------------------------------------------ lane A constants (m)
ELEV_LIM = 20.0                             # deg EST (A documents give none): control authority, software limit SERVO5/6
GAP_Y = 0.0005
PLUG_R = 0.0049
# LEGACY D-193 hub constants (R_IN .. HUB_SPOKE_D): superseded by the D-202 hub below; kept only so structures/fea_arm.py (the D-201 FEA of the old hub) still imports. Not used by the CAD.
R_IN = R_M - 0.245                          # DOC: arm tube 0.245 long (D-193 four separate arms)
HUB_X0, HUB_X1 = -0.102 + CAGE_DX, -0.045 + CAGE_DX             # D-193 hub x range; HUB_X1 (aft face = tray face, x -0.045) is still the aft face of the D-202 hub
HUB_W = 0.0008                              # EST printed wall = 2 perimeters at 0.4 mm (the QP-4 FIXES basis of the 13 g hub); at 1.2 mm (3 perimeters) the drawn hub is 19.1 g
HUB_SOCK_W = 0.002                          # D-196: arm-socket boss wall 2.0 mm (5 perimeters); 0.8 mm failed the hoop check (structures/qp5_checks.md s2, MS -0.58)
HUB_RB = 0.006 + HUB_SOCK_W                 # arm-socket boss outer radius over the mouth zone (8.0 mm)
HUB_MOUTH = 0.012                           # D-196: 2.0 mm wall over the outer 12 mm of the socket (the bearing patch of qp5_checks s2); deeper the boss steps to the 0.8 mm wall
HUB_RBI = 0.006 + HUB_W                     # arm-socket boss outer radius inboard of the mouth zone (6.8 mm)
HUB_SLV_W = 0.0012                          # D-196: bridge-sleeve wall 1.2 mm (3 perimeters), structures/qp5_checks.md s2b
HUB_RS = 0.006 + HUB_SLV_W                  # bridge-sleeve outer radius (7.2 mm)
HUB_SOCK = 0.025                            # arm socket depth 25 mm (STRUCTURES iter 2 iter2_margins.py assumes 25 mm; the old disc gave 18.8 mm)
HUB_ARM_R0 = R_IN - 0.002                   # arm socket floor (2 mm)
HUB_ARM_R1 = R_IN + HUB_SOCK                # open mouth of the arm socket (r 56.2 mm)
HUB_SPOKE_D = 0.022                         # radial web depth along x (sleeve to socket), one wall (HUB_W) thick
HUB_STRUT_S = (-0.017, 0.032)               # strut socket: from 17 mm behind the strut end (web to the bridge sleeve) to 32 mm ahead (30 mm socket)
PACK_XL_, PACK_ZL_ = PACK_X_FLY[1] - 0.0050, 0.009 + 0.0230   # lead exit x and z (= electrical.PACK_XL, PACK_ZL; keep equal)
CUP_PAT = (0.019, 0.016)                    # T-083: no longer drilled (the X2216 sits on its X-mount PRP-006, bolted at r 17 on the diagonals; see propulsion.py). Was: MN2212 mounting pattern 19 mm (along the arm, y) x 16 mm (z): retailers list 16x19 and 19x25 (getfpv MN2212 V2.0 page, search 2026-11-15; T-Motor drawing: 4-M2.5 on 19 x 16 (read 2026-11-15); cup holes M2.5 clearance 2.9 mm, D-194)
CUP_R = 0.006                               # cantilever plate +y corner radius (D-272: O7 9 mm trial reverted with O3; T115_cup_fea.md "mass subtraction")
CUP_R_WEB = 0.006                           # web -y corner radius (unchanged 6 mm: those corners sit on the 4.2 mm web)
CUP_COL_RO = 0.0070                         # lead-collar outer radius 7.0 mm (D-272: O3 6.2 mm trial raised the S2 strike peak at the sleeve-to-collar step to util 1.29, reverted; T115_cup_fea.md)
CUP_Y1 = 0.0225                             # T-083: plate +y edge (was 16.5): lead hole PH_Y 18.0 + 2.4 + 2.1 mm ligament
CUP_COL_Y1 = PH_Y + 0.0025                  # T-083: lead collar end (was 8.0 = 5.5 + 2.5)
CUP_RO = 0.0079                             # T-077 p6 value KEPT in T-115 / D-272 (arm sleeve OD 15.8 mm; with the 10.2 mm bore the wall is 2.8 mm, was 1.8 round the 12 mm arm). A trial at 7.2 mm (wall 2.1) left the sleeve only 0.2 mm into the plate web and the arm FEA cup stress rose 3.9 -> 25 MPa (PETG limit 20 / 9.5): rejected. Earlier: strength check strike S3 sleeve-hoop row RF 2.37 at 2.6 mm wall, p5: OD 17.2, wall 2.6; T-073 R3fix 2.5
CUP_WEB_X = -0.0078 # T-077 p6: web 4.2 mm (x -12..-7.8) so that it still meets the sleeve crest at -7.9 (0.1 mm overlap); p5: 3.5 mm to -8.5 with the crest at -8.6 (T-115 keeps it)
_CUP_WEB_X_P5 = -0.0085                         # T-077 p5 (R3fix): the plate is a 3.5 mm web (x -12..-8.5; T-073 says 3.0 and notes 3.4 mm is needed to reach the sleeve crest at -8.6: 3.5 gives 0.1 mm overlap) over the sleeve side y < +3.5 mm, and keeps the full 5.0 mm (x -12..-7) over the +y 13 mm cantilever (the S2 strike row, T-073 s R3)
CUP_BOSS_R, CUP_BOSS_X1 = 0.0039, -0.0034   # T-077 p5: local boss round each screw-head pocket (pocket r 2.65 mm + 1.25 mm wall; EST, T-073 'local pocket bosses'), from the web to the pocket floor
CUP_FIL = 0.002                             # D-272 (T-115 cup FEA, T115_cup_fea.md): 1 -> 2 mm; with the real cup geometry the 1 mm fillet fails (F1 1.5 / S2 2.9 utilisation, mesh-converged); 2 mm gives 0.35 / 0.65. D-210: fillet on the sleeve-to-plate junction
CUP_WEB_Y0 = -0.025                           # D-272 (T115_cup_fea.md): web -y end flush with the sleeve mouth (y -25); it was -16.5, whose sharp web-end inside corner at the sleeve was a singular FEA peak (S3 12.9 -> 33.6 MPa under refinement)
CUP_STEP_L = 0.0015                          # D-272 review M1: 1.5 mm ruled transition (loft) at y 3.5 from the sleeve-side section (sleeve r CUP_RO + 2 mm fillets to the web face CUP_WEB_X) to the collar-side web section (collar r CUP_COL_RO + 2 mm fillets to the plate face x -7.0). The abrupt change there left a 90 deg re-entrant edge (end face of the sleeve fillet prisms against the collar web fillet) whose FEA peak grew as h^-0.5 (S2 11.0 -> 13.2 MPa at 0.12 -> 0.08 mm, T115_review.md M1, T115_cup_fea.md); the loft (web / fillet region) and a cone ring (r 7.9 -> 7.0, rest of the annulus) turn it into a 31 deg slope


def cup_step_loft_sections():
    """[(y, loop)] for the Y loft of the sleeve-to-collar transition (cup frame, (x, z) loops with equal point counts)."""
    a, _ = cup_web_loop(xf=CUP_WEB_X, rc=CUP_RO, e_circ=0.0001)   # T-134: circle inset 0.1 mm (7.8): clear of the closing line x -7.85, so the outline is simple
    b, _ = cup_web_loop(xf=-0.007, rc=CUP_COL_RO)
    # T-134: the first section is at y = 3.5 exactly (was 3.45). From 3.45 the loft's fillet-arc side faces lay on the same arcs as the two
    # fillet prisms (cup_fillet_loops, y to 3.5) over 0.05 mm: coincident faces, which the union welded into 2-2 pinch edges (4 faces on one
    # edge) at y 3.45 and made the cup not a manifold solid. At y 3.5 the loft abuts the fillet prisms end to end and the 0.05 mm sliver it
    # dropped was inside the fillet prisms, the sleeve and the web already (no change of shape).
    return [(0.0035, a), (0.0035 + CUP_STEP_L, b)]


def cup_step_cone_profile():
    """(a, r) profile from y 3.5 of the solid cone ring under the loft: sleeve r CUP_RO down to collar r CUP_COL_RO over CUP_STEP_L (revolved about y),
    so the loft's inner face sits on material (no void between the cone and the collar)."""
    r_in = CUP_COL_RO - 0.0002
    return [(-0.00005, r_in), (-0.00005, CUP_RO - 0.00005), (CUP_STEP_L, CUP_COL_RO), (CUP_STEP_L + 0.00005, r_in)]


def cup_fillet_loops(xf=-0.007, ro=0.0096, rho=CUP_FIL, ys=0.0035, e=0.00005, n=12):
    """D-210 fillet prisms for the motor cup (cup frame: plate rear face x = xf, sleeve r ro about y, sleeve end y = ys).
    Returns (along, chord, zc): two (x, z) loops for the fillets along the arm (z > 0, z < 0) and one (x, y) loop for the fillet
    where the sleeve end meets the plate (extruded along z over |z| <= zc). Each loop reaches e = 0.05 mm into the plate and the
    sleeve (D-198: no coincident faces). Same geometry as structures/fea_arm.py _cup (OpenCASCADE fillet)."""
    cx = xf + rho
    cz = math.sqrt((ro + rho) ** 2 - cx ** 2)
    t2 = (cx * ro / (ro + rho), cz * ro / (ro + rho))
    a0 = math.atan2(t2[1] - cz, t2[0] - cx); a1 = math.pi
    if a1 - a0 > math.pi:
        a1 -= 2 * math.pi
    arc = [(cx + rho * math.cos(a0 + (a1 - a0) * k / n), cz + rho * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    zi = math.sqrt((ro - e) ** 2 - (xf - e) ** 2)
    ti = math.atan2(t2[1], t2[0]); t0 = math.atan2(zi, xf - e)
    inner = [((ro - e) * math.cos(t0 + (ti - t0) * k / n), (ro - e) * math.sin(t0 + (ti - t0) * k / n)) for k in range(n + 1)]
    up = [(xf - e, cz)] + [(xf - e, zi)] + inner[1:] + arc
    down = [(x, -z) for x, z in reversed(up)]
    return up, down, cup_chord_loop(xf, ys, rho, e, n), math.sqrt(ro ** 2 - xf ** 2)


def cup_chord_loop(xf=-0.007, ys=0.0035, rho=CUP_FIL, e=0.00005, n=12):
    """(x, y) loop of a CUP_FIL (2 mm) fillet between an end face y = ys (material below, x > xf) and the plate rear face x = xf (extrude along z)."""
    cx = xf + rho
    return [(xf - e, ys - e), (cx, ys - e)] + [(cx + rho * math.cos(-math.pi / 2 - (math.pi / 2) * k / n),
                                               ys + rho + rho * math.sin(-math.pi / 2 - (math.pi / 2) * k / n)) for k in range(n + 1)] + [(xf - e, ys + rho)]


def cup_web_loop(xf=-0.007, rc=CUP_COL_RO, rho=CUP_FIL, e=0.00005, n=12, e_circ=None):
    """D-210: (x, z) loop of the web that joins the lead collar (r rc, tangent to the plate face x = xf) to the plate: the cusp between
    them filled, with a fillet of radius rho on each side (the bare tangent line was a knife-edge joint; FEA d210 peak). Extrude along y
    over the collar and its end cap. Returns (loop, z of the web edge at x = xf + rho / 2).
    e_circ (T-134): radial inset of the circle part (default e). With rc - e == |xf - e| (the sleeve section, 7.85 and 7.85) the circle touched the
    closing line x = xf - e at one point: a self-touching outline, whose loft end cap manifold3d rejects (open edges, 'input is not manifold')."""
    ec = e if e_circ is None else e_circ
    cx = xf + rho
    cz = math.sqrt((rc + rho) ** 2 - cx ** 2)
    a_t2 = math.atan2(-cz, -cx)                                   # from the fillet centre towards the collar axis
    arc = [(cx + rho * math.cos(math.pi + (a_t2 + 2 * math.pi - math.pi) * k / n), cz + rho * math.sin(math.pi + (a_t2 + 2 * math.pi - math.pi) * k / n)) for k in range(n + 1)]
    th = math.atan2(arc[-1][1], arc[-1][0])
    circ = [((rc - ec) * math.cos(th + (2 * math.pi - 2 * th) * k / (2 * n)), (rc - ec) * math.sin(th + (2 * math.pi - 2 * th) * k / (2 * n))) for k in range(2 * n + 1)]
    low = [(x, -z) for x, z in reversed(arc)]
    loop = [(xf - e, cz)] + arc + circ[1:-1] + low + [(xf - e, -cz)]
    return loop, cz - math.sqrt(rho ** 2 - (rho / 2) ** 2)
ARM_OD, ARM_ID = 0.010, 0.008               # T-115 / D-272 (AM-107): arms 10x8 CF (RMRC stock; was 12x10, DOC iteration 2; the spar stays 12x10, common.SPAR_OD / SPAR_ID)
BR_OD, BR_ID, BR_X1 = 0.016, 0.014, 0.0515      # D-206: bridge 16x14 (was 12x10): torsion (structures/bridge_torsion_d206.md); cut from the R02 16x14 fin-tube offcut. T-077 p8 (D-226): aft end 54.0 -> 51.5 mm, 0.6 mm ahead of the centre node sleeve bore wall (sleeve flat at x 52.1)
BR_RO, BR_RI = BR_OD / 2, BR_ID / 2
BR_Z = -0.002                               # D-206: bridge axis 2 mm below the hub axis, so the 16 mm tube top stays tangent to the tray plate underside (z 6.0)
BORE_X0 = HUB[0] + 0.015                    # bridge bore floor 15 mm aft of the hub axis; floor corner a 45 deg cone matching the tube's BR_CHAMFER (D-207, FEA run d209)
BR_X0 = BORE_X0                             # D-207: the bridge seats on the bore floor, its chamfer on the conical corner (a 1 mm gap, FEA d208, doubled the peak at the tube end edge). D-202 note: D-202: the bridge starts 15 mm aft of the hub axis (x -0.060), bonded in the 12 mm boss bore; it no longer passes through the hub centre (was -0.100)
STRUT_OD, STRUT_ID = 0.008, 0.0060          # T-077 p7 (D-225 condition): strut 8x6 (p6 judgement of 6x4.0: Euler pinned RF 0.88 at the rigid-body demand, 0.39 at x2.23; 8x6: 2.36 RB, 1.06 at x2.23, T077p7_data/strength_R4S.txt); was T-071 / D-219 6x4.0 (DOC 6x4.5); availability and price "-"
STRUT_S = (-0.065 + CAGE_DX, 0.0229, 0.0)             # EST start inside the hub
STRUT_E = (0.0500, 0.2850, 0.0)               # EST end in the clamp boss on the spar (DOC: to the spar at y 0.30)
import os as _os
_V5 = _os.environ.get('P5_VARIANT', '')            # analysis switch only (t077p5_variants.py): 'noclam', 'nonode' or 'none'; unset in every gate run
P5_CLAMSHELL, P5_NODE = False, False   # T-077 p8 (D-226): the D-221 variants cannot be re-drawn on the torsion-cell tree (FIN-005 / CGE-006 are new parts); P5_VARIANT is ignored. Was: _V5 in ('clam', 'both'), _V5 in ('node', 'both')           # T-077 p5 feature flags (D-221: waterjet CF clamshell FIN-005 / X7 node CGE-006 with CF plate N2); False = the part-4 drawing. D-225 (T-077 p7): both False by default (node and clamshell withdrawn, part-4 printed saddles back); P5_VARIANT 'clam' / 'node' / 'both' re-draws the withdrawn items for analysis only
RIB_OD, RIB_ID, RIB_X0 = 0.025, 0.023, 0.0705   # T-077 p8 (D-226 s3, AM-016): rib 14x12 -> 25x23 (rib torsion at the node exit RF 0.34 -> 1.20 at x2.23, D-226 audit row); the TP rib torsion coupon may restore 14x12 if it shows >= 79 MPa. Was 0.014, 0.012
# ---- T-077 p8 (D-226): torsion-cell landing path. Every value below is a design choice of this part (EST) unless a record is named; strength rows: mechanism/out/T077p8_data/t077p8_path.py
RIB_Y = YFIN + 0.003          # rib axis |y| 383 mm: 3 mm outboard of the fin tube axis so the 25 mm rib (inner flank |y| 370.5) clears the hinge-damper end disc (|y| <= 369.0) by 1.5 mm
SKIN_N = 3                    # D-226 s3: 3 plies of 48 g/m2 glass over the torsion bay (2 plies need the fin-inertia relief credit, which SL-6 forbids until DR-6 closes)
SKN2_Y = (0.052, 0.400)       # plies 2-3 span |y|: the centre bulkhead (|y| 60) less its 8 mm lap, to the end of ply 1 (|y| 400) past the outer fin bulkhead (|y| 396.5)
FNB_T, FNB_GAP = 0.0005, 0.0005   # CF bulkhead / plate thickness (0.5 mm sheet, BOM T2); rib flank to fin bulkhead face 0.5 mm (flox)
FNB_X1 = 0.176                # fin bulkheads cut to the cell profile from the LE to x 176 (1 mm ahead of the hinge-damper notch at x 177.0; the audit's x 184 would cut the damper)
FNB_FIL_W = 0.012             # flox fillet width per rib flank: the rib-to-bulkhead cusp filled to |dz| <= 6 mm (EST; T077p8 row N3)
FNP_X, FNP_HY = (0.058, 0.168), 0.020   # fin-node in-plane plates (z-normal, under the skin plies): x 58..168 (110 mm), |y - RIB_Y| <= 20 mm, notched by the rib (D-226 s3: 110 x 40 mm)
CN_Y = 0.0600                 # centre bulkhead inboard face |y| (D-226 s3: y +-60, outboard of the pack-tray slot |y| <= 58.5)
CN_SLV_A = 0.0073             # centre node sleeve: octagon apothem 7.3 mm (flats at +-x, +-z; wall 1.15 mm at the flats round the 12.3 bore): smallest 0.05 mm step that passes T077p8 row C1 (RF 1.04 at x2.23; 7.25 gives 1.00 rounded down, 7.15 0.90)
CN_BORE = 0.0123              # sleeve bore 12.3 mm on the 12 mm spar: 0.15 mm radial slip fit, NOT bonded (the sleeve takes no spar bending; the spar takes no centre torque)
CN_FL_T = 0.0010              # end flanges 1.0 mm (D-226 s3 said 1.5; T077p8 row C2 sleeve-to-flange junction 2.48 at 1.5 -> 1.65 at 1.0, the bond row C3 does not depend on it: lightened, -4.3 g), bonded on the inboard faces of the centre bulkheads, 0.2 mm bond line
CN_FL_X, CN_FL_Z = (0.020, 0.120), 0.008   # flange outline: x 20..120, |z| <= 8 mm (under the servo-lead groove bottom z 7.8 at x 64) and inside the skin plies + 0.3 mm
CN_SK_X0, CN_SK_RO = 0.0275, 0.01005       # bridge socket mouth x 27.5 (24 mm engagement to the bridge end x 51.5), boss OD 20.1 (2.0 mm wall round the 16.1 bore)
CN_I2C, CN_I2C_D = (0.1095, zu(0.1095) - 0.0065), 0.004   # airspeed I2C groove crossing |y| 60 (= electrical.py I2C_X, I2C_ZD): 4 mm hole in the left flange and bulkhead
BLK_X0, BLK_SH = 0.2550, RIB_OD / 2 + 0.002                 # root block rib socket x 255..286, half width 14.5 mm (2.0 mm PETG wall round the 25 mm rib; was 19 x 19 round the 14 mm rib)   # T-077 p5: the slim 2 mm cradle ring (r 8.0, was 10.5) lets the rib start 2.5 mm further forward, so the 40 mm socket gives the D-221 engagement of 40 mm
# ---- T-083b (D-215 / T-076d "enlarged root block" never drawn; T-083 s0 3c P6 0.25-0.44 / P8 0.31-0.60): FIN-003 becomes ONE machined 6061-T6 root fitting
# (Tormach, two setups; T11 bar offcut): ring on the fin tube, plug bonded INSIDE the 25x23 rib end (31 mm, unchanged engagement), end plate the rib bears on, notched by the fin tube.
# Strength rows mechanism/out/T083b_data/t083b_rootblock.py (min RF 1.18 at x2.23, pad zeta <= 0.05); BLK_SH is no longer drawn (kept for the record / landing_path_a history).
FB_TR, FB_HR, FB_TP, FB_TE, FB_RD, FB_GAP = 0.0010, 0.038, 0.0010, 0.0020, 0.0123, 0.0001   # ring wall, ring height (z +-19), plug wall, plate thickness, plate radius (0.2 mm under the rib OD), bond gap per side (EST)
# ---- T-077 p5 FIN-005 clamshell (D-215 / D-221 / T-080 s3: two 0.5 mm waterjet-cut CF plates about 50 x 75 mm at z +-7.5..9 inside the core, slim 2 mm printed cradle, rib engagement >= 40 mm, 3 CF pins in a 4 mm boss; T-071b B.2: pin bearing 0.37 -> 1.12 with 3 x 3 mm pins in a 4 mm wall)
CLAM_WALL, CLAM_H = 0.002, 0.009             # cradle wall 2.0 mm round the 14 mm rib: socket 18 x 18 mm (half 9.0)
CLAM_X0 = 0.0665                             # cradle socket front (unchanged)
CLAM_X1 = RIB_X0 + 0.040                     # 40 mm engagement of the rib in the socket (x 68 .. 108)
CLAM_RING_R = SPAR_OD / 2 + CLAM_WALL        # cradle ring outer radius 8.0 mm (the pocket in front of the plates covers it)
CLAM_PX = (0.0720, 0.0830, 0.0940)           # three vertical 3 mm CF pins, 11 mm pitch (spacing EST: T-071b gives the count and the diameter only); the bosses stay forward of x 98 where the skin is 11.4 mm or more over the 11 mm boss top
CLAM_PD, CLAM_BR, CLAM_BZ = 0.003, 0.004, 0.011      # pin diameter, boss radius 4 mm (a 4 mm wall at the pin: boss from the rib wall z 7 up to z 11 top and bottom)
CLAM_PL_X, CLAM_PL_HY, CLAM_PL_Z, CLAM_PL_T = (0.0665, 0.108), 0.012, 0.0090, 0.0005
CLAM_POCKET_HY = 0.032                       # T-077 p6: the core pocket stays 64 mm in y (the cradle ring is 60 mm long); only the plates are trimmed (x 66.5..108 = the socket face, y +-12 mm; p5: x 58..108, y +-32)
_CLAM_PL_P5 = (0.058, 0.108), 0.032   # plates x 50 mm, y +-32 mm about YFIN (64 mm; the record says about 75 mm, which would hit the airspeed board pocket at y -412.5, x 69..84: EST), on the cradle faces z +-9.0..9.5 (the record gives z +-7.5..9, not reconcilable with a 2 mm wall on a 14 mm rib: unsourced), 0.5 mm
CLAM_PIN_L = 2 * CLAM_BZ - 0.0002            # pin length 21.8 mm, z -11.0 .. +10.8: flush with the lower boss face (the hole is open there, the pin is pushed in from below), 0.2 mm inside the upper boss top
# ---- T-077 p5 node CGE-006 (T-071b N2, T-080 s3.2): one-piece saddle with ears to y +-16.5, CF plate 0.5 mm, ears on both faces of the plate, 4 pins in double shear
NODE_X = (0.0315, 0.0710)                    # ear bond area 39.5 x 19 mm: T-071b gives 41.5 mm (slot x 0.0295..0.071), but the phase bundles rise at x 29 (envelope to x 30.94) so the ears start at x 31.5 (-4.8 % bond length)
NODE_Z = 0.0095                              # ear / plate half height: 19 mm (T-071b, airfoil height at the slot)
NODE_EAR_IN = (0.0135, 0.0165)               # inner ear on the saddle: y 13.5 .. 16.5, thickness 3 mm (EST, T-071b gives the footprint only)
NODE_PL_T = 0.0005                           # CF plate N2 0.5 mm, y 16.5 .. 17.0 (T-071b: station y >= 0.0165)
NODE_EAR_OUT = (0.0170, 0.0185)              # outer (clevis) ear, y 17.0 .. 18.5, 1.5 mm (EST)
NODE_PINS = tuple((x_, z_) for x_ in (0.0360, 0.0470) for z_ in (-0.0050, 0.0050))   # 4 pins of 3 mm per side, positions EST (both columns ahead of the spar: the spar tube x 54..66, |z| < 6 passes through the ears)
NODE_PIN_D = 0.003

RIB_X1 = XFIN_T - FIN_OD / 2                # rib ends on the tube front


def cove_x():
    """Lower end of the slanted core back face (cove for the elevon nose, deflection ELEV_STOP + 6 deg)."""
    t = math.tan(math.radians(ELEV_STOP + 6.0))        # D-194: +4 -> +6 deg (the S5010 core grazed the elevon nose by 0.08 mm at +21 deg)
    x = XH
    for _ in range(60):
        x = XH - (zu(XH) - zl(x)) * t
    return x


XL = cove_x()


def core_loop():
    up = [(x, zu(x)) for x in XS]                      # LE -> hinge
    lo = [(x, zl(x)) for x in XS if x < XL - 1e-6] + [(XL, zl(XL))]
    return list(reversed(up)) + lo[1:]                 # hinge-top -> LE (aft to fore) then lower LE -> cove foot

# ------------------------------------------------------------------ T-070 wing torsion skin (T-077 p3): 1 ply 48 g/m2 glass at +-45 deg wet-laid on the core, over the leading edge and the cove face, y -0.40..+0.40,
# plus one CF strip on the cove face. The skin is drawn INSIDE the original core outline (the core is machined 0.054 mm smaller by a seat cut), so every part that sits on the surface still sits on it.
SKIN_Y = 0.40                               # m, skin spans y -0.40..+0.40 (T-070 decision s3 "y -0.40..+0.40"; docs/audits/2026-11-19-T070-decision.md)
SKIN_AREAL = 0.088                          # kg/m2: 48 g/m2 cloth + 40 g/m2 resin (T-071_wing_skin.md l.24, l.67)
SKIN_T = 0.000054                           # m, wet ply thickness 0.054 mm (EST, T-071 l.24; no wet lay-up coupon)
SKIN_RHO = SKIN_AREAL / SKIN_T / 1000.0     # g/cm3 = 1.63 (areal density / thickness)
STRIP_W, STRIP_TH = 0.003, 0.001            # cove CF strip: 3 x 1 mm as bought (BOM T5), the 3 mm2 section of T-071 l.32, l.69
STRIP_RHO = 1.55                            # g/cm3 (T-071 l.69)


def _offset_loop(loop, d):
    """Inward offset by d of a counter-clockwise closed polygon (mitred; d far below the segment lengths)."""
    n = len(loop)
    out = []
    for i in range(n):
        p0, p1, p2 = loop[i - 1], loop[i], loop[(i + 1) % n]
        a = (p1[0] - p0[0], p1[1] - p0[1])
        b = (p2[0] - p1[0], p2[1] - p1[1])
        la, lb = math.hypot(*a), math.hypot(*b)
        if la < 1e-12 or lb < 1e-12:
            out.append(p1)
            continue
        n1 = (-a[1] / la, a[0] / la)
        n2 = (-b[1] / lb, b[0] / lb)
        k = 1.0 + n1[0] * n2[0] + n1[1] * n2[1]
        out.append((p1[0] + d * (n1[0] + n2[0]) / k, p1[1] + d * (n1[1] + n2[1]) / k))
    return out


def skin_loops():
    o = core_loop()
    return o, _offset_loop(o, SKIN_T)


def skin_mass_g():
    o, i_ = skin_loops()
    return (abs(_poly_area(o)) - abs(_poly_area(i_))) * 2 * SKIN_Y * 1e6 * SKIN_RHO


def strip_loop():
    """Cove-face strip section in the x-z plane: STRIP_W along the slanted cove face (centred), STRIP_TH inward from the skin's inner face."""
    p0, p1 = (XL, zl(XL)), (XH, zu(XH))
    d = (p1[0] - p0[0], p1[1] - p0[1])
    L_ = math.hypot(*d)
    u = (d[0] / L_, d[1] / L_)
    nn = (-u[1], u[0])                         # inward (the core_loop runs counter-clockwise: the inside is on the left)
    m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
    a, b = SKIN_T, SKIN_T + STRIP_TH
    pts = [(m[0] - u[0] * STRIP_W / 2 + nn[0] * a, m[1] - u[1] * STRIP_W / 2 + nn[1] * a), (m[0] + u[0] * STRIP_W / 2 + nn[0] * a, m[1] + u[1] * STRIP_W / 2 + nn[1] * a),
           (m[0] + u[0] * STRIP_W / 2 + nn[0] * b, m[1] + u[1] * STRIP_W / 2 + nn[1] * b), (m[0] - u[0] * STRIP_W / 2 + nn[0] * b, m[1] - u[1] * STRIP_W / 2 + nn[1] * b)]
    return pts if _poly_area(pts) > 0 else pts[::-1]


# ---- D-278 (T-143b): fixed trailing-edge strips WNG-015-R/L. The core and skin end at the hinge / cove; aft of it only the elevons (|y| ELEV_Y0..ELEV_Y1) were drawn. With the span 0.95 m the tip
# panel outboard of the fin node (|y| STRIP_Y0 = 0.403 .. B / 2 = 0.475) gets a fixed XPS strip with the elevon's neutral aft section (upper and lower surface from the hinge x XH to the trailing edge),
# its nose following the slanted cove face (XL..XH) so it bonds flat to the core; tape skin, no glass (the glass plies end at |y| 0.400).
STRIP15_Y1 = B / 2                           # tip |y|
STRIP15_L = STRIP15_Y1 - STRIP_Y0            # m, length of one strip (0.072 m at B 0.95)
HAS_STRIP15 = B > SPAN_OLD + 1e-9           # the strips belong to the D-278 span; A_SPAN=0.90 rebuilds the old wing without them
assert abs(STRIP_Y0 - (SKIN_Y + 0.003)) < 1e-9     # STRIP_Y0 (common.py) = glass skin end + 3 mm


def strip15_loop():
    """(x, z) section of the fixed strip, counter-clockwise: upper surface TE -> hinge top, the cove face down to the cove foot (XL), lower surface XL -> TE."""
    n = 12
    xu = [C - (C - XH) * i / n for i in range(n + 1)]                       # TE -> XH
    xl_ = [XL + (C - XL) * i / (2 * n) for i in range(2 * n + 1)]          # XL -> TE
    return [(x, zu(x)) for x in xu] + [(x, zl(x)) for x in xl_]


STRIP15_FOAM_KGM3 = 25.0                     # XPS (as the core, WNG-001)
STRIP15_TAPE_GM2 = 24.2 / (SPAN_OLD * 0.50)  # EST: the core's tape rate (24.2 g per 0.9 m of span) over an assumed 0.50 m wrapped section perimeter (EST, not measured) = about 54 g/m2
STRIP15_BOND_T, STRIP15_BOND_RHO = 0.0002, 1.15   # EST: 0.2 mm epoxy line on the cove face, 1.15 g/cm3


def strip15_mass_parts(L_=None, n_end=1):
    """(foam g, tape g, bond g) of ONE strip: section area x length x 25 kg/m3; tape on the wetted perimeter x length (tip end face included, cove face excluded: it is bonded); bond line on the cove face. EST."""
    lp = strip15_loop()
    a = abs(_poly_area(lp))
    per = sum(math.hypot(lp[i][0] - lp[i - 1][0], lp[i][1] - lp[i - 1][1]) for i in range(1, len(lp)))   # open chain: TE -> cove foot -> TE, excludes the closing TE gap
    cove = math.hypot(XH - XL, zu(XH) - zl(XL))
    if L_ is None:
        L_ = STRIP15_L if HAS_STRIP15 else 0.0
    foam = a * L_ * STRIP15_FOAM_KGM3 * 1000.0
    tape = ((per - cove) * L_ + n_end * a) * STRIP15_TAPE_GM2 if L_ > 0 else 0.0   # outer surfaces over L plus the end face(s) (area a each; n_end 1 at the tip strips, 2 for the centre strip WNG-016)
    bond = cove * L_ * STRIP15_BOND_T * STRIP15_BOND_RHO * 1e6 if L_ > 0 else 0.0
    return foam, tape, bond


# ---- D-279 (T-143e): centre fixed trailing-edge strip WNG-016 between the two elevons, |y| <= ELEV_Y0 - GAP_Y (0.0395 m: the elevon's own 0.5 mm end clearance, GAP_Y), same section, material and
# mass formulas as WNG-015 (strip15_mass_parts with the centre length and both end faces taped). One piece, bonded on the (skinned) core cove face. EST mass.
STRIP16_Y1 = ELEV_Y0 - GAP_Y                 # |y| end of the centre strip (m)
STRIP16_L = 2 * STRIP16_Y1                   # m, length of the one centre piece (0.079 m)
assert abs(STRIP16_Y1 - STRIPC_Y1) < 1e-12   # common.STRIPC_Y1 (used by wing_area_drawn) is the same number
HAS_STRIP16 = HAS_STRIP15                    # the strips belong to the D-278 / D-279 wing; A_SPAN=0.90 rebuilds the old wing without them


def strip_mass_g():
    return abs(_poly_area(strip_loop())) * 2 * SKIN_Y * 1e6 * STRIP_RHO


# ------------------------------------------------------------------ T-077 p8 (D-226, AM-016) torsion-cell landing path: geometry and masses
# Densities: CF sheet 1.6 g/cm3 (ACP PDS Dec 2014, as the T-077 p5 clamshell plates); 6061-T6 2.70 (RHO_AL); laminating epoxy / flox 1.15 g/cm3 (landing_path_a RHO_EPOXY, EST; cotton-flock fill taken
# at the neat resin density, an upper bound); glass tape 88 g/m2 per ply wet (48 g/m2 cloth + 40 g/m2 resin, SKIN_AREAL).
RHO_CF_SHEET, RHO_FLOX = 1.6, 1.15
FNB_LAP_W, FNB_LAP_PLY = 0.016, 2           # bulkhead tape lap: 2 plies of 1080, 8 mm on the skin + 8 mm on the bulkhead face (D-226 s3), round the whole bulkhead edge, one face
STRAP_PLY, STRAP_W = 4, 0.055               # rib straps: 4 plies 0/90 1080 over the rib top and bottom, developed width 55 mm (half the 25.4 mm rib circumference 39.9 mm + two 8 mm laps, upper bound)


def ply_loops():
    """WNG-014 skin plies 2..SKIN_N, drawn inside ply 1 (the core is machined smaller by the total, as for ply 1): (outer, inner) loops."""
    o = core_loop()
    return _offset_loop(o, SKIN_T), _offset_loop(o, SKIN_N * SKIN_T)


def ply_mass_g():
    """one side (R or L): plies 2..SKIN_N over |y| SKN2_Y."""
    o, i_ = ply_loops()
    return (abs(_poly_area(o)) - abs(_poly_area(i_))) * (SKN2_Y[1] - SKN2_Y[0]) * 1e6 * SKIN_RHO


def _clip_x(loop, x1):
    """Sutherland-Hodgman clip of a closed (x, z) loop to x <= x1."""
    out = []
    for i in range(len(loop)):
        a, b = loop[i - 1], loop[i]
        ia, ib = a[0] <= x1, b[0] <= x1
        if ib:
            if not ia:
                t = (x1 - a[0]) / (b[0] - a[0]); out.append((x1, a[1] + t * (b[1] - a[1])))
            out.append(b)
        elif ia:
            t = (x1 - a[0]) / (b[0] - a[0]); out.append((x1, a[1] + t * (b[1] - a[1])))
    return out


def bulkhead_loop(x1=None):
    """CF bulkhead outline: the cell inside the SKIN_N plies (+ 0.02 mm), clipped to x <= x1 (fin bulkheads) or the whole section to the cove (centre bulkheads)."""
    l_ = _offset_loop(core_loop(), SKIN_N * SKIN_T + 0.00002)
    return _ccw(_clip_x(l_, x1) if x1 else l_)


def _perim(l_):
    return sum(math.hypot(l_[i][0] - l_[i - 1][0], l_[i][1] - l_[i - 1][1]) for i in range(len(l_)))


def plate_loop(side, n=23):
    """FIN-009 in-plane plate section (x, z): 0.5 mm band under the skin plies over x FNP_X, upper (U) or lower (L) surface."""
    xs = [FNP_X[0] + (FNP_X[1] - FNP_X[0]) * k / (n - 1) for k in range(n)]
    t3 = SKIN_N * SKIN_T + 0.00002
    if side == 'U':
        return _ccw([(x, zu(x) - t3) for x in xs] + [(x, zu(x) - t3 - FNB_T) for x in reversed(xs)])
    return _ccw([(x, zl(x) + t3 + FNB_T) for x in xs] + [(x, zl(x) + t3) for x in reversed(xs)])


def octagon_loop(a, cx, cz):
    """regular octagon, apothem a, flats normal to +-x, +-z and the diagonals, centre (cx, cz)."""
    rc = a / math.cos(math.pi / 8)
    return [(cx + rc * math.cos(math.pi / 8 + k * math.pi / 4), cz + rc * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def flange_loop(n=41):
    """CGE-006 end flange (x, z): x CN_FL_X, |z| <= CN_FL_Z, 0.3 mm inside the skin plies."""
    t3 = SKIN_N * SKIN_T + 0.0003
    xs = [CN_FL_X[0] + (CN_FL_X[1] - CN_FL_X[0]) * k / (n - 1) for k in range(n)]
    return _ccw([(x, min(CN_FL_Z, zu(x) - t3)) for x in xs] + [(x, max(-CN_FL_Z, zl(x) + t3)) for x in reversed(xs)])


def _in_poly(X, Z, l_):
    import numpy as np
    ins = np.zeros(X.shape, bool)
    for i in range(len(l_)):
        (x0, z0), (x1, z1) = l_[i - 1], l_[i]
        c = ((z0 > Z) != (z1 > Z)) & (X < (x1 - x0) * (Z - z0) / ((z1 - z0) or 1e-30) + x0)
        ins ^= c
    return ins


def cn_volume_m3(h=0.0002):
    """Drawn volume of the centre node CGE-006: octagonal sleeve |y| <= CN_Y - 0.2 mm, two end flanges, bridge socket boss (x CN_SK_X0..SPAR_X),
    minus the 12.3 mm spar bore and the bridge socket (16 mm to x BR_X1). T-301b: exact in y and x on slices in z of about h, with the slice borders on every edge of the outline (was a 0.2 mm voxel
    sum, which moved by 2 % with its grid); the OpenCASCADE solid of the part is 13,632.6 mm3 (T-302c)."""
    a, c, rb, fl = CN_SLV_A, CN_SLV_A * math.sqrt(2.0), CN_BORE / 2, flange_loop()
    ye = CN_Y - 0.0002
    zb = {s * v for s in (1, -1) for v in (a, c - a, rb)} | {BR_Z + s * v for s in (1, -1) for v in (CN_SK_RO, BR_RO)} | {q[1] for q in fl}
    zb = sorted(zb)
    tot = 0.0
    for z0, z1 in zip(zb, zb[1:]):
        n = max(1, int(math.ceil((z1 - z0) / h)))
        dz = (z1 - z0) / n
        for k in range(n):
            z = z0 + (k + 0.5) * dz
            oc = min(a, c - abs(z)) if abs(z) < a else -1.0                  # half width of the octagon, of the bore, half length along y of the boss and of the socket
            bo = math.sqrt(rb * rb - z * z) if abs(z) < rb else 0.0
            r2 = (z - BR_Z) ** 2
            boss = math.sqrt(max(CN_SK_RO ** 2 - r2, 0.0))
            sock = math.sqrt(max(BR_RO ** 2 - r2, 0.0))
            cr = sorted(p[0] + (z - p[1]) * (q[0] - p[0]) / (q[1] - p[1]) for p, q in zip(fl, fl[1:] + fl[:1]) if (p[1] > z) != (q[1] > z))        # flange outline
            br = sorted(set(cr + [SPAR_X - bo, SPAR_X + bo, CN_SK_X0, SPAR_X, BR_X1] + ([SPAR_X - oc, SPAR_X + oc] if oc > 0 else [])))
            for x0, x1 in zip(br, br[1:]):
                x = (x0 + x1) / 2
                if abs(x - SPAR_X) < bo:
                    continue
                s = sock if x <= BR_X1 else 0.0
                if abs(x - SPAR_X) <= oc:
                    d = ye - s
                else:
                    d = (max(boss - s, 0.0) if CN_SK_X0 <= x <= SPAR_X else 0.0) + (CN_FL_T if sum(v < x for v in cr) % 2 else 0.0)
                tot += 2 * d * (x1 - x0) * dz
    return tot


def fin_block_volume_m3(h=0.0002):
    """T-083b: drawn volume of the root fitting FIN-003-R by a voxel sum (pitch 0.2 mm): ring (z +-FB_HR/2) on the fin tube, plug inside the rib end, end plate,
    minus the fin bore, the rib-wall annulus ahead of RIB_X1 and the plug bore (= the solids and cuts drawn in build_fins)."""
    import numpy as np
    fr = FIN_OD / 2 + FB_GAP; rp = RIB_ID / 2 - FB_GAP
    xs = np.arange(BLK_X0 - 0.001 + h / 2, XFIN_T + fr + FB_TR + 0.001, h); ys = np.arange(RIB_Y - 0.016 + h / 2, RIB_Y + 0.016, h); zs = np.arange(-FB_HR / 2 - 0.001 + h / 2, FB_HR / 2 + 0.001, h)
    Y, Zg = np.meshgrid(ys, zs, indexing='ij'); r2r = (Y - RIB_Y) ** 2 + Zg ** 2; tot = 0.0
    for x in xs:
        d2f = (x - XFIN_T) ** 2 + (Y - YFIN) ** 2
        m = (d2f <= (fr + FB_TR) ** 2) & (np.abs(Zg) <= FB_HR / 2)
        if BLK_X0 <= x <= RIB_X1:
            m |= (r2r <= rp ** 2) & (r2r >= (rp - FB_TP) ** 2)
            m &= ~((r2r > rp ** 2) & (r2r <= (RIB_OD / 2 + 0.00005) ** 2)) & ~(r2r < (rp - FB_TP) ** 2)
        if RIB_X1 <= x <= RIB_X1 + FB_TE:
            m |= r2r <= FB_RD ** 2
        m &= d2f >= fr ** 2
        tot += float(np.count_nonzero(m)) * h ** 3
    return tot


def cusp_area_m2(ro, gap, dz):
    """flox in the cusp between a round tube (radius ro) and a flat face gap away from its flank, over |z| <= dz (one flank)."""
    n = 400
    return sum(((ro + gap) - math.sqrt(ro * ro - (dz * (2 * (k + 0.5) / n - 1)) ** 2)) * (2 * dz / n) for k in range(n))


def fin_node_masses():
    """(bulkheads g, laps g, flox g, plates g, straps g) for ONE fin node."""
    bl = bulkhead_loop(FNB_X1)
    a_b = abs(_poly_area(bl)) - math.pi * (SPAR_OD / 2) ** 2
    bk = 2 * a_b * FNB_T * 1e6 * RHO_CF_SHEET
    lap = 2 * FNB_LAP_PLY * FNB_LAP_W * _perim(bl) * SKIN_AREAL * 1e3
    flox = 2 * cusp_area_m2(RIB_OD / 2, FNB_GAP, FNB_FIL_W / 2) * (FNB_X1 - RIB_X0) * 1e6 * RHO_FLOX
    pl = sum(abs(_poly_area(plate_loop(sd))) for sd in 'UL') * 2 * FNP_HY * 1e6 * RHO_CF_SHEET * (1 - (FNP_X[1] - RIB_X0) * RIB_OD / ((FNP_X[1] - FNP_X[0]) * 2 * FNP_HY) * 0.5)
    st = 2 * STRAP_PLY * STRAP_W * (FNB_X1 - RIB_X0) * SKIN_AREAL * 1e3
    return bk, lap, flox, pl, st


def centre_bulkhead_masses():
    """(bulkhead g, lap g, flange bond g) for ONE centre bulkhead WNG-013."""
    bl = bulkhead_loop()
    a_b = abs(_poly_area(bl)) - math.pi * (SPAR_OD / 2) ** 2
    return a_b * FNB_T * 1e6 * RHO_CF_SHEET, FNB_LAP_PLY * FNB_LAP_W * _perim(bl) * SKIN_AREAL * 1e3, abs(_poly_area(flange_loop())) * 0.0002 * 1e6 * RHO_FLOX


# D-187 (FLUTTER.md): elevon mass balance, 10.7 g lead on a 30 mm horn ahead of the hinge, per elevon (EST)
BAL_YC, BAL_W = 0.285, 0.106                # QP-4 FIXES D-187 v2: lead STRIP centre y, length (spanwise y 0.232-0.338; clear of the servo pocket edge y 0.2225 and the elevon tip 0.35)
BAL_ARM_DY = 0.035                          # two horn tabs at BAL_YC +- this
BAL_REACH, BAL_L, BAL_T = 0.020, 0.0070, 0.00119   # lead centre 20 mm ahead of the hinge axis; strip 7.0 x 1.19 mm (three layers of 1/64 in lead sheet, E3-6) x BAL_W. 10.0 g is the flutter case T-077 p8 (mechanism/out/T077p8_data/flutter_p8.md: damped cases B-E pass, worst E kd onset 29.5 >= 28.8 m/s; undamped A fails)
BAL_LEAD_G = BAL_L * BAL_T * BAL_W * 11.34e6    # g, lead 11.34 g/cm3: 10.01 g
BAL_DZ = -0.0033                            # lead centre z below the hinge axis: D-193 S5010 (8.6 mm deep at the hinge): -3.3 mm balances the +-21 deg sweep so lead pokes about 2.6 mm through BOTH skins (cad/out/STOP_CHECK.md) (was -6.0 mm in the 16.8 mm placeholder section; at -6.0 on S5010 the lower cap would poke 5.7 mm)
BAL_ARM_W, BAL_ARM_T = 0.0010, 0.0040        # T-335 (E2-2 option A): stop tab = carbon plate ON EDGE: 1.0 mm in y (two layers of BOM T2 0.5 mm sheet), 4.0 mm deep in z. Was a 6 x 1.2 mm PETG / CF strip butt-bonded to the elevon nose
BAL_SLOT_L = 0.0035                         # the plate runs 3.5 mm (half the strip) into a slot cut in the lead strip from its aft edge: a side-bonded joint (a 1.0 x 1.2 mm butt joint gives 3.6 MPa in a 3.4 g gust against 2.0 MPa EST, structures/stop_tab_a.py)
BAL_SLOT_W = 0.0012                         # width of that slot: 0.1 mm of epoxy each side
BAL_TIP_T = 0.0024                          # plate depth at its front end (tapered over the 3.5 mm in the lead, so that the plate stays inside the envelope of the lead)
BAL_BURY = 0.0150                           # the plate runs 15 mm into the elevon behind the hinge line (E2-2)
BAL_BURY_DZ = -0.00498                      # plate centre below the hinge axis at the buried end: middle of the 6.0 mm deep section there (upper skin -1.98, lower -7.99 mm, CALC from s5010.dat), so 1.0 mm is left above and below: no taper needed
BAL_FLK_W, BAL_FLK_SKIN = 0.0030, 0.0002    # tie to the glass skin: epoxy + cotton flock block 3 mm wide round the buried plate, up to the inner face of both skins (0.2 mm left for the 2 plies, EST)
RHO_CF_PLATE = 1.6                          # g/cm3 (= RHO_CF_SHEET, BOM T2)
HINGE_Z = zu(XH)


def _poly_area(l):
    return sum(l[i][0] * l[(i + 1) % len(l)][1] - l[(i + 1) % len(l)][0] * l[i][1] for i in range(len(l))) / 2


def _ccw(l):
    return l if _poly_area(l) > 0 else l[::-1]


def bal_arm_loop():
    """Exposed part of the stop tab (x-z plane), from the hinge line to its front end in the lead slot. The stop bosses touch its straight edge between x = XH - 0.4 mm and the aft edge of the lead."""
    xe = XH - BAL_REACH + BAL_L / 2             # aft edge of the lead strip
    zc = HINGE_Z + BAL_DZ
    zr = HINGE_Z - 0.0035                       # plate centre at the elevon nose face (x = XH)
    t, tt = BAL_ARM_T / 2, BAL_TIP_T / 2
    return _ccw([(XH, zr + t), (xe, zc + t), (xe - BAL_SLOT_L, zc + tt), (xe - BAL_SLOT_L, zc - tt), (xe, zc - t), (XH, zr - t)])


def bal_bury_loop():
    """Part of the stop tab inside the elevon (x-z plane), 4.0 mm deep all the way."""
    zr, zb, t = HINGE_Z - 0.0035, HINGE_Z + BAL_BURY_DZ, BAL_ARM_T / 2
    return _ccw([(XH, zr + t), (XH, zr - t), (XH + BAL_BURY, zb - t), (XH + BAL_BURY, zb + t)])


def bal_flock_loops():
    """(whole pocket in the elevon, filler above the plate, filler below the plate): the flock-epoxy tie between the two glass skins."""
    zr, zb, t = HINGE_Z - 0.0035, HINGE_Z + BAL_BURY_DZ, BAL_ARM_T / 2
    xs = [XH + BAL_BURY * k / 6.0 for k in range(7)]
    up = [(x, zu(x) - BAL_FLK_SKIN) for x in xs]
    lo = [(x, zl(x) + BAL_FLK_SKIN) for x in xs]
    return (_ccw(up + lo[::-1]), _ccw(up + [(XH + BAL_BURY, zb + t), (XH, zr + t)]), _ccw(lo + [(XH + BAL_BURY, zb - t), (XH, zr - t)]))


def bal_slot_fit_mm():
    """Least cover (mm, section outline to the plate edge) above and below the buried plate."""
    zr, zb, t = HINGE_Z - 0.0035, HINGE_Z + BAL_BURY_DZ, BAL_ARM_T / 2
    pts = [(XH + BAL_BURY * k / 60.0, zr + (zb - zr) * k / 60.0) for k in range(61)]
    return min(zu(x) - z - t for x, z in pts) * 1e3, min(z - t - zl(x) for x, z in pts) * 1e3


def bal_masses():
    """(lead net of its two slots, two carbon plates, two flock ties) in g, for ONE elevon; from the drawn volumes."""
    lead = BAL_LEAD_G - 2 * BAL_SLOT_W * BAL_SLOT_L * BAL_T * 11.34e6
    plates = 2 * (abs(_poly_area(bal_arm_loop())) + abs(_poly_area(bal_bury_loop()))) * BAL_ARM_W * 1e6 * RHO_CF_PLATE
    w, u, l = bal_flock_loops()
    flk = 2 * (abs(_poly_area(w)) * (BAL_FLK_W - BAL_ARM_W) + (abs(_poly_area(u)) + abs(_poly_area(l))) * BAL_ARM_W) * 1e6 * RHO_FLOX
    return lead, plates, flk


def bal_lead_loop():
    xc, zc = XH - BAL_REACH, HINGE_Z + BAL_DZ
    return _ccw([(xc - BAL_L / 2, zc - BAL_T / 2), (xc + BAL_L / 2, zc - BAL_T / 2), (xc + BAL_L / 2, zc + BAL_T / 2),
                 (xc - BAL_L / 2, zc + BAL_T / 2)])


def _rot_pt(p, a_deg):
    a = math.radians(a_deg)
    vx, vz = p[0] - XH, p[1] - HINGE_Z
    return (XH + vx * math.cos(a) + vz * math.sin(a), HINGE_Z - vx * math.sin(a) + vz * math.cos(a))


def _hull(pts):
    pts = sorted(set(pts))
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], q) <= 0:
            up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


def bal_sweep_loop(margin=0.0005):
    """Convex hull of the horn and lead over -ELEV_LIM..+ELEV_LIM (5 deg steps), grown by margin: the pocket cut in the core."""
    pts = []
    for a in range(-int(ELEV_STOP) - 1, int(ELEV_STOP) + 2, 2):      # FIXES2: pocket covers the mechanical stop +1 deg
        for l in (bal_arm_loop(), bal_lead_loop()):
            pts += [_rot_pt(p, a) for p in l]
    for l in (bal_arm_loop(), bal_lead_loop()):          # install path: the elevon with its balance slides in 25 mm from aft (assembly step C2)
        pts += [(q[0] + 0.025, q[1]) for q in l]
    h = _hull(pts)
    cx = sum(p[0] for p in h) / len(h)
    cz = sum(p[1] for p in h) / len(h)
    out = []
    for p in h:
        d = math.hypot(p[0] - cx, p[1] - cz)
        out.append((p[0] + (p[0] - cx) / d * margin, p[1] + (p[1] - cz) / d * margin))
    return _ccw(out)

# ------------------------------------------------------------------ FIXES2: lens caps, mechanical stops, hinge damper
CAP_WALL, CAP_CLR, CAP_SLOPE = 0.0006, 0.00052, 0.20      # printed wall 0.6 mm (EST); clearance lead / tab to the cap cavity at the stop >= 0.5 mm; ramp 1:5
# T-335 (E2-2): at servo stall one boss pushes 22.7 N x 1.4375 outward on the cap; the 0.6 mm wall fails (structures/stop_tab_a.py). Local fix at each boss, CAP_PAD_W wide in y:
CAP_PAD_T, CAP_PAD_W = 0.0016, 0.024        # pad of 1.6 mm on the OUTSIDE of the cap (wall 2.2 mm in all), from the fore ramp to the boss, then thinning to 0 at the aft end
CAP_WEDGE_X = {'U': XH - 0.0241, 'L': XH - 0.0225}      # solid wedge under the fore ramp up to here (at least 0.5 mm ahead of the lead sweep, stop_check.py): bears on the wing skin and carries the pad
CAP_Y0, CAP_Y1 = BAL_YC - BAL_W / 2 - 0.002, BAL_YC + BAL_W / 2 + 0.002
BOSS_S = (0.70, 0.96)                       # stop boss touches the tab edge between 70 % and 96 % of the tab length from the root (T-335: was 62-90 %; closer to the lead, so a smaller force and a shorter arm in the cap wall; clear of the lead by >= 0.5 mm, stop_check.py)
BOSS_W = 0.006                              # boss width (the 1.0 mm carbon plate meets its middle)
RHO_PETG = 1.27                             # g/cm3


def _edge_pts(l, step=0.0005):
    out = []
    for i in range(len(l)):
        p, q = l[i], l[(i + 1) % len(l)]
        n = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / step))
        out += [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(n)]
    return out


def _skin(side, x):
    return zu(x) if side == 'U' else zl(x)


def _out(side, x, h):                       # z of the point h outside the skin at x
    return _skin(side, x) + h if side == 'U' else _skin(side, x) - h


def _h_of(side, x, z):                      # height of z outside the skin
    return z - zu(x) if side == 'U' else zl(x) - z


def cap_env(side):
    """Height outside the skin needed by the lead strip and tabs over -STOP..+STOP, per 1 mm bin of x."""
    env = {}
    pts0 = _edge_pts(bal_lead_loop()) + _edge_pts(bal_arm_loop())
    for k in range(-42, 43):
        a = ELEV_STOP * k / 42.0
        for p in pts0:
            x, z = _rot_pt(p, a)
            b = int(round(x * 1000))
            env[b] = max(env.get(b, -1.0), _h_of(side, x, z))
    return env


def cap_profile(side):
    """(xs list m, h_out list m): outer lens profile above the skin; inner = h_out - CAP_WALL. Covers the lead sweep + CAP_CLR + wall, and the tab bosses."""
    env = cap_env(side)
    need = {b: h + CAP_CLR for b, h in env.items() if h + CAP_CLR > 0.0002}
    xa, xb = min(need), max(need)
    xb = max(xb, int(round(max(p[0] for p in boss_loop(side, buried=False)) * 1000)) + 1)       # boss reach on the tab
    bins = list(range(xa - 1, xb + 2))
    ho = [max(need.get(b, 0.0) + CAP_WALL, need.get(b - 1, 0.0) + CAP_WALL, need.get(b + 1, 0.0) + CAP_WALL) if b in need or (b - 1) in need or (b + 1) in need else CAP_WALL for b in bins]
    dx = 0.001
    for _ in range(2):
        for i in range(1, len(ho)):
            ho[i] = max(ho[i], ho[i - 1] - CAP_SLOPE * dx)
        for i in range(len(ho) - 2, -1, -1):
            ho[i] = max(ho[i], ho[i + 1] - CAP_SLOPE * dx)
    xs = [b / 1000.0 for b in bins]
    # ends: ramp down to the skin
    n0 = int(math.ceil(ho[0] / (CAP_SLOPE * dx))); n1 = int(math.ceil(ho[-1] / (CAP_SLOPE * dx)))
    xs = [xs[0] - dx * (n0 - i) for i in range(n0)] + xs + [xs[-1] + dx * (i + 1) for i in range(n1)]
    ho = [ho[0] * (i / float(n0)) for i in range(n0)] + ho + [ho[-1] * (1 - (i + 1) / float(n1)) for i in range(n1)]
    # D-194: the aft ramp must not run on over the elevon nose (the cap is fixed on the core; at the stop and in the static check the ramp end hung 0.45 mm
    # into the elevon, lower side x 185 vs hinge 183.75): cut the shell 4.0 mm ahead of the hinge line: the elevon's lower nose corner (9 mm below the hinge axis) swings 3.2 mm
    # forward at +21 deg and grazed the cap end by 0.22 mm at a 0.6 mm cut. Nothing needed is lost (lead / tab envelope ends at x 173, boss reach 175.5).
    xcut = XH - 0.0040
    if xs[-1] > xcut:
        k = max(i for i, x in enumerate(xs) if x <= xcut)
        hcut = ho[k] + (ho[k + 1] - ho[k]) * (xcut - xs[k]) / (xs[k + 1] - xs[k])
        xs, ho = xs[:k + 1] + [xcut], ho[:k + 1] + [hcut]
    return xs, ho


def cap_loop(side):
    xs, ho = cap_profile(side)
    outer = [(x, _out(side, x, h)) for x, h in zip(xs, ho)]
    inner = [(x, _out(side, x, max(h - CAP_WALL, 0.0))) for x, h in zip(xs, ho)]
    return _ccw(outer + inner[::-1]), outer, inner


def cap_end_loop(side):
    xs, ho = cap_profile(side)
    outer = [(x, _out(side, x, h)) for x, h in zip(xs, ho)]
    base = [(x, _skin(side, x)) for x in xs]
    return _ccw(outer + base[::-1])


def boss_loop(side, buried=True):
    """Stop boss: bottom face coincides with the tab face rotated to the stop angle (+STOP upper / -STOP lower); top buried in the cap wall."""
    a = ELEV_STOP if side == 'U' else -ELEV_STOP
    xr, zr_ = XH - 0.0004, HINGE_Z - 0.0035
    t = BAL_ARM_T / 2
    xe = XH - BAL_REACH + BAL_L / 2
    zc = HINGE_Z + BAL_DZ
    sg = 1 if side == 'U' else -1
    A = (xr, zr_ + sg * t)
    Bp = (xe, zc + sg * t)
    p0 = _rot_pt((A[0] + (Bp[0] - A[0]) * BOSS_S[0], A[1] + (Bp[1] - A[1]) * BOSS_S[0]), a)
    p1 = _rot_pt((A[0] + (Bp[0] - A[0]) * BOSS_S[1], A[1] + (Bp[1] - A[1]) * BOSS_S[1]), a)
    xs_, ho_ = cap_profile(side) if buried else ([0.0, 1.0], [CAP_WALL, CAP_WALL])   # buried=False: x reach only (cap_profile asks)

    def h_at(x):                                # cap outer height above the skin at x (linear between profile stations)
        for i in range(len(xs_) - 1):
            if min(xs_[i], xs_[i + 1]) <= x <= max(xs_[i], xs_[i + 1]):
                f = (x - xs_[i]) / ((xs_[i + 1] - xs_[i]) or 1.0)
                return ho_[i] + f * (ho_[i + 1] - ho_[i])
        return ho_[0] if abs(x - xs_[0]) < abs(x - xs_[-1]) else ho_[-1]
    top = lambda p: (p[0], _out(side, p[0], max(h_at(p[0]) - CAP_WALL * 0.5, CAP_WALL * 0.5)))   # D-208: up into the cap wall (was 0.3 mm over the skin: the bosses floated)
    return _ccw([p0, p1, top(p1), top(p0)])


def cap_pad_loops(side, ov=0.0003):
    """T-335: (outer pad loop, inner wedge loop) of the local reinforcement at one boss, x-z plane. ov = overlap into the cap wall, so that the print is one body (0 for the mass)."""
    xs, ho = cap_profile(side)
    xw = CAP_WEDGE_X[side]
    xb = max(p[0] for p in boss_loop(side))                     # aft end of the boss
    kn = [(xw - 0.0085, 0.0), (xw - 0.0005, CAP_PAD_T), (xw + 0.0045, CAP_PAD_T), (xb, 0.0005), (xs[-1], 0.0)]

    def h_at(x):
        for i in range(len(xs) - 1):
            if xs[i] <= x <= xs[i + 1]:
                return ho[i] + (x - xs[i]) / (xs[i + 1] - xs[i]) * (ho[i + 1] - ho[i])
        return ho[-1]

    def p_at(x):
        for (x0, p0), (x1, p1) in zip(kn, kn[1:]):
            if x0 <= x <= x1:
                return p0 + (x - x0) / (x1 - x0) * (p1 - p0)
        return 0.0
    gx = sorted(set([k[0] for k in kn] + [x for x in xs if kn[0][0] < x < kn[-1][0]]))
    pad = [(x, _out(side, x, h_at(x) + p_at(x))) for x in gx] + [(x, _out(side, x, max(h_at(x) - ov, 0.0))) for x in gx[::-1]]
    x0 = min(x for x, h in zip(xs, ho) if h > CAP_WALL + 1e-6)
    wx = [x0] + [x for x in xs if x0 < x < xw] + [xw]
    wedge = [(x, _out(side, x, h_at(x) - CAP_WALL + (ov if x > x0 else 0.0))) for x in wx] + [(x, _skin(side, x)) for x in wx[::-1][:-1]]
    return _ccw(pad), _ccw(wedge)


CAP_FL_W, CAP_FL_T = 0.003, 0.0004          # bonding flange: 3 mm wide, 0.4 mm thick on both y sides and the fore end (none at the aft end: it faces the elevon)


def cap_flange_loops(side):
    """(side strip loop along x, fore strip loop) in the XZ plane: thin band on the skin."""
    xs, ho = cap_profile(side)
    band = [(x, _skin(side, x)) for x in xs] + [(x, _out(side, x, CAP_FL_T)) for x in xs[::-1]]
    fore = [(xs[0] - CAP_FL_W, _skin(side, xs[0] - CAP_FL_W)), (xs[0], _skin(side, xs[0])), (xs[0], _out(side, xs[0], CAP_FL_T)), (xs[0] - CAP_FL_W, _out(side, xs[0] - CAP_FL_W, CAP_FL_T))]
    return _ccw(band), _ccw(fore)


def cap_mass_g(side):
    L = cap_loop(side)[0]
    a_arch = abs(_poly_area(L))
    a_end = abs(_poly_area(cap_end_loop(side)))
    ly = CAP_Y1 - CAP_Y0
    vol = a_arch * (ly - 2 * CAP_WALL) + 2 * a_end * CAP_WALL
    bl = boss_loop(side)
    vol += 2 * abs(_poly_area(bl)) * BOSS_W
    vol += 2 * sum(abs(_poly_area(l_)) for l_ in cap_pad_loops(side, 0.0)) * CAP_PAD_W      # T-335 pads and wedges
    fb, ff = cap_flange_loops(side)
    vol += 2 * abs(_poly_area(fb)) * CAP_FL_W + abs(_poly_area(ff)) * (CAP_Y1 - CAP_Y0 + 2 * CAP_FL_W)
    return vol * 1e6 * RHO_PETG


# hinge viscous damper (coaxial shear drum on the hinge axis, in the 22 mm gap between the elevon tip and the fin, fluid 40,000 cSt, mu 38.96 Pa s, D-283; was 35,000 cSt / 34.09, D-271)
DMP_YE = ELEV_Y1 - GAP_Y                    # elevon tip face y
DMP_R_OUT, DMP_R_BORE, DMP_R_SLV, DMP_T_SLV, DMP_R_PIN, DMP_R_PIN_I = 0.00635, 0.00555, 0.00500, 0.0005, 0.00445, 0.0032
DMP_FLANGE = (DMP_YE, DMP_YE + 0.0010)      # rotor flange disc bonded on the elevon tip face
DMP_SLV = (DMP_YE + 0.0010, DMP_YE + 0.0180)    # rotor sleeve 17 mm
DMP_H0, DMP_H1 = DMP_YE + 0.0012, DMP_YE + 0.0195   # housing tube y range; fin-side end disc is the last 0.8 mm
DMP_MU = 38.96                              # Pa s: D-283 (2026-12-08): 40,000 cSt x 0.974 (same conversion as below), Flash Point FPR040000; 35,000 cSt is not sold and fails the half-fill case (mechanism/out/T151B_report.md). Was 34.09: D-271 (T-114, conductor final): fluid 35,000 cSt (a stock RC diff-oil grade) in place of 12,500 cSt (mu 12.2 Pa s = 12,500 cSt x 0.974, Dow PMX-200 / Clearco PSF data sheets, read 2026-11-15): 35,000 x 0.974e-3 = 34.09 Pa s, DMP_C x2.8 (c proportional to viscosity, EST). x4 (50,000 cSt) passed flutter but failed the servo torque factor; x2.8 passes both (mechanism/out/T114_data/flutter_d28full_t114.md)
DMP_GAP = DMP_R_BORE - (DMP_R_SLV + DMP_T_SLV / 2)
DMP_L_ACT = 0.0160                          # sleeve length inside both gaps (overlap with the pin and bore)
DMP_STATOR_G = round(((math.pi * (DMP_R_OUT ** 2 - DMP_R_BORE ** 2) * (DMP_H1 - DMP_H0) + math.pi * DMP_R_OUT ** 2 * 0.0008 + math.pi * (DMP_R_PIN ** 2 - DMP_R_PIN_I ** 2) * 0.0165) * 1e6 * RHO_PETG)
                     + 2 * math.pi * DMP_R_SLV * DMP_GAP * DMP_L_ACT * 1e6 * 0.974 + 0.4, 1)      # housing + pin + fluid in both gaps + 0.4 g strips (silicone, EST)
DMP_ROTOR_G = round((math.pi * (DMP_R_SLV + DMP_T_SLV / 2) ** 2 - math.pi * (DMP_R_SLV - DMP_T_SLV / 2) ** 2) * 0.0170 * 1e6 * RHO_PETG + math.pi * 0.0056 ** 2 * 0.0010 * 1e6 * RHO_PETG, 1)
DMP_C = 2 * math.pi * DMP_MU * DMP_L_ACT * ((DMP_R_SLV - DMP_T_SLV / 2) ** 3 / (DMP_R_SLV - DMP_T_SLV / 2 - DMP_R_PIN) + (DMP_R_SLV + DMP_T_SLV / 2) ** 3 / DMP_GAP)   # N m s/rad per elevon, 25 C, both gaps



# ------------------------------------------------------------------ D-193 hub (CGE-001) and cup geometry helpers
def _ut(phi_deg):
    a = math.radians(phi_deg)
    return (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))


def _round_boss(r0, r1, R, c, plane_pts):
    """Sections of a round boss of radius R: axis in a plane normal to the loft axis, c = loft-axis coordinate of the boss axis.
    plane_pts(a, w) -> (u, v) of the rectangle corner at axial position a and half width w. 13 sections, 15 deg apart."""
    secs = []
    for k in range(13):
        th = math.radians(-90 + 15 * k)
        hw = max(R * math.cos(th), 0.0003)
        secs.append((c + R * math.sin(th), [plane_pts(r0, -hw), plane_pts(r1, -hw), plane_pts(r1, hw), plane_pts(r0, hw)]))
    return secs


def _strut_dir():
    d = (STRUT_E[0] - STRUT_S[0], STRUT_E[1] - STRUT_S[1])
    L_ = math.hypot(*d)
    return d[0] / L_, d[1] / L_


def hub_strut_pt(sg, a, w):
    """Point (x, y) of the strut socket frame: a along the strut axis from its inner end, w across (sg = +1 right, -1 left)."""
    ux, uy = _strut_dir()
    uy *= sg
    return (STRUT_S[0] + a * ux - w * uy, sg * STRUT_S[1] + a * uy + w * ux)


def hub_strut_boss(sg):
    R = STRUT_OD / 2 + HUB_W
    return _round_boss(-0.002, HUB_STRUT_S[1], R, 0.0, lambda a, w: hub_strut_pt(sg, a, w)), R


def hub_strut_web(sg):
    return [hub_strut_pt(sg, HUB_STRUT_S[0], -0.003), hub_strut_pt(sg, -0.0015, -0.003), hub_strut_pt(sg, -0.0015, 0.003), hub_strut_pt(sg, HUB_STRUT_S[0], 0.003)]


HUB_PAD = ((HUB_X1 - 0.0012, -(PADN_Y[0] - 0.0002), 0.003), (HUB_X1, PADN_Y[0] - 0.0002, 0.011))   # D-208: the flange stops inboard of the raceway notches (|y| 13.6); its outer tabs (|y| 24.4..40) were cut free by the full-height notches and floated (STL islands)

# ------------------------------------------------------------------ D-202 hub (CGE-001), continuous arm tubes (CGE-002-A/B), doublers (CGE-009), pins (CGE-010)
# All from qp/A/structures/fea_hub.py GEO (the FEA that decided D-202) unless marked. Tube frame: origin on the tube axis at the hub plane (x = TUBE_X[T]), local Y = u (tube axis, +s
# toward UR for tube A, toward LR for tube B), local Z = t = x_hat cross u (tangential face), local X = world x.
TUBE_RO, TUBE_RI = ARM_OD / 2, ARM_ID / 2   # 10 x 8 carbon tube (T-115 / D-272)
TUBE_HL = R_M                               # tube half length: from the hub axis to the motor cup end (DOC radius 0.2762): each tube is 2 x R_M = 0.5524 m (CALC)
SLV_L = 0.032                               # D-222 P2 (T-077 p3): sleeve length L 24 -> 32 mm, s = -32..+32 mm (landing-demand root-cause audit, sleeve bond; was FEA L_SLV 24)
SLV_WALL = 0.0015                           # sleeve wall 1.5 mm (FEA SLV_W of the it3 / pins runs)
DBL_T = 0.001                               # doubler wall (T-115: 12 x 10 carbon tube, R08 stock, over the 10 mm tube; was 14 x 12 over 12)
DBL_RO, DBL_RI = TUBE_RO + DBL_T, TUBE_RO + 0.0001   # doubler 12 mm OD (T-115); bore 10.2 mm drawn: 0.1 mm epoxy gap round the 10 mm tube (the 12x10 stock ID is 10.0 nominal, vendor tolerance "-": the doubler ID is sanded / honed to about 10.2 mm to slide on the 10 mm arm, wall 1.0 -> about 0.9 mm (EST), stop at 0.85 mm; stock ID and arm OD measured on arrival, build step B0g1; D-272 review M4. The doubler sits inside the hub sleeve, whose stresses are fea_hub.py's; fea_arm.py does not judge it) (as the cup sleeve, D-198: no coincident cylinder faces)
DBL_S0, DBL_S1 = 0.011, 0.032 + 0.015       # doubler s range per side: from 11 mm to 15 mm (DBL_STAG) past the sleeve end (D-222 P1; was FEA 11..25)
SLV_R = TUBE_RO + DBL_T + 0.001               # T-115 / D-272: apothem 7.0 mm (14 mm across flats = 12 mm doubler OD + 2 x 1.0 mm minimum wall at the flats, the same D-220 rule; was 8.0 / 16 mm with the 14 mm doubler). Earlier note: D-220 / D-221 s7.1.1 (T-077 p3): machined 6061 octagonal sleeve, flats face +-x and +-t; bore = tube OD for |s| < 11, doubler OD for 11..32
HUB_FIL, HUB_FIL_A = 1.0, 0.9               # mm: internal corner radius at the sleeve B / sleeve A to block junction. T-080 s7.1.2 asks R >= the end-mill radius (R 3.0 for a 6 mm cutter, EST): the OpenCASCADE fillet of the octagonal prisms fails above 1.0 mm (B) / 0.9 mm (A) (probe in T077_cad.md Part 3), so the drawn corners need a 2 mm end mill (cutter list "-")
RHO_AL = 2.70                               # g/cm3, 6061-T6 (T-080 s1, en.wikipedia.org/wiki/6061_aluminium_alloy read 2026-11-20; D-220 / D-221)
MOUTH_CH = 0.0005                           # D-222 P1: sleeve-mouth internal chamfer 0.5 mm x 45 deg (size EST: D-222 gives none; = T-080 s7.1.5 exit chamfer)
HOLE_CH = 0.0005                            # T-080 s7.1.5: 0.5 mm chamfer at the phase-lead exits
DBL_STAG = 0.015                            # D-222 P1: doubler runs 15 mm past the sleeve end (audit: 4 x 15 mm of 14x12 CF, +3.8 g EST); was 1 mm
DBL_TAPER = 0.005                           # D-222 P1: outer end tapered over about 5 mm (audit); tip wall 0.2 mm (EST, ply drop-off)
CB, R_CB = 0.010, 0.003                     # centre block half width / height 10 mm; 3 mm radii on its four x-parallel edges
BLK_AFT = HUB_X1 - HUB[0] - (TUBE_DX + SLV_R)   # D-207: the centre block runs aft to the tray face (no separate bridge boss): the bridge bore goes into the block; this removes the boss/block junction that could not be filleted (the boss r 9.5 left 0.5 mm of block face) and puts sleeve B well inside the block (10 mm)
BLK_X = (-(TUBE_DX + SLV_R), TUBE_DX + SLV_R + BLK_AFT)   # block x range relative to HUB_x: -13.5 .. +24.0 mm (to the tray face)
BLK_Z = BR_Z                                # D-207: block centred on the bridge axis (z -2 mm) so the bridge boss sits 0.5 mm inside it all round
R_BR = 0.0095                               # D-207: bridge boss radius 9.5 mm about the bridge axis (1.5 mm wall round the 16 mm bore, as the sleeves; D-206: 10.0, tangent to the block sides)
COL_X1 = 0.045                              # D-220: bonded bridge bore >= 30 mm: the collar runs aft to a mouth 45 mm aft of the hub axis (floor at +15: 30 mm engagement; escalation s3.2 'mouth about x 45, COL_E about 21')
COL_HY, COL_Z = 0.012, (-0.016, 0.008)      # T-071b C6 / D-220 collar section 24 x 24 mm (y +-12, z -16..+8: top flush with the tray plate top z 8, T-071b test box); 3 mm radii on the four x-parallel edges (as the block)
POCKET_SH_R, BORE_MO_R = 0.004, 0.0005        # T-077 p5: concave fillet R 4.0 mm at the pocket shoulder (a revolved profile; tool: 8 mm ball-nose / R 4 corner-radius end mill, catalogue item "-") and R 0.5 mm rounding of the bridge-bore mouth edge (corner-rounding cutter R 0.5, catalogue item "-"); FEA T077p5_data
POCKET_R, POCKET_X0 = 0.00925, 0.0155        # T-077 p4 (D-224 hub pockets): from x +15.5 mm (1.0 mm aft of sleeve B's aft flat) to the collar mouth the hub is turned to a cylinder R 9.25 mm about the bridge axis: 1.25 mm wall round the 16 mm bore; removes the lightly loaded block corners and collar corners (FEA T077p4_data: p925). 0 = off
HOLE_S, HOLE_R = 0.018, 0.0024              # phase-lead exit 4.8 mm at s = +-18 mm (FEA S_HOLE, HOLE_R)
PIN_D, PIN_S = 0.003, 0.008                 # 3 mm carbon pins along x: at the crossing (y = z = 0) and one per tube at s = +-8 mm
# Pin insertion (CAD interpretation, D-202): all pins go in along +x from the nose side. A pin of tube A (UR, LL) and the crossing pin are flush with the sleeve front surface (x_A - 8.5 mm),
# so their holes are open there (pin 16 mm; crossing pin 29 mm = the 28 mm block span + 1 mm, ends buried in the aft sleeve wall). The tube B pins (LR, UL) lie behind the block, so the hub
# carries a 3 mm access hole from the block front face to the pin (open, epoxy-sealed after bonding, not drawn); the pin itself is the specified 15 mm. FEA (fea_hub.py) did not model these holes.
PIN_X0 = {st: TUBE_X[TUBE_OF[st]] - (SLV_R if TUBE_OF[st] == 'A' else TUBE_RO + SLV_WALL) for st in ST}
PIN_L = {st: TUBE_X[TUBE_OF[st]] + SLV_R - 0.0010 - PIN_X0[st] for st in ST}   # blind end 1.0 mm short of the aft flat
PINC_X0 = TUBE_X['A'] - SLV_R               # crossing pin front end (m)
BR_CHAMFER = 0.0008                         # bridge tube end: 0.8 mm x 45 deg outside chamfer (wall 1.0 mm: 0.2 mm flat left); the bridge seats on the bore floor in a matching 45 deg conical corner (D-207, hub FEA run d209)
# station -> (tube, s sign) and the tube-frame placement
STN_S = {'UR': 1, 'LL': -1, 'LR': 1, 'UL': -1}
DBL_RT = DBL_RI + 0.0002                    # tapered tip: outer radius = bore + 0.2 mm wall (EST ply drop-off)


def dbl_profile(sg):
    """(axial offset from the doubler's inboard end along +Y of the tube frame, radius) of the tapered doubler: sg > 0 starts at s = +DBL_S0, sg < 0 starts at s = -DBL_S1 (taper at the start)."""
    L_, T_ = DBL_S1 - DBL_S0, DBL_TAPER
    if sg > 0:
        return [(0.0, DBL_RI), (0.0, DBL_RO), (L_ - T_, DBL_RO), (L_, DBL_RT), (L_, DBL_RI)]
    return [(0.0, DBL_RI), (0.0, DBL_RT), (T_, DBL_RO), (L_, DBL_RO), (L_, DBL_RI)]


def dbl_volume_m3():
    L_, T_ = DBL_S1 - DBL_S0, DBL_TAPER
    return math.pi * ((DBL_RO ** 2 - DBL_RI ** 2) * (L_ - T_) + T_ / 3.0 * (DBL_RO ** 2 + DBL_RO * DBL_RT + DBL_RT ** 2) - DBL_RI ** 2 * T_)


      # tray pad flange on the aft face (tray plate z 6..8 mm lands on it)


def _yz_ut(phi_deg, y, z):
    """World (y, z) -> tube coordinates (u along the tube, t tangential), tube direction phi_deg from +y."""
    a = math.radians(phi_deg)
    return y * math.cos(a) + z * math.sin(a), -y * math.sin(a) + z * math.cos(a)


def _ut_yz(phi_deg, u, t):
    a = math.radians(phi_deg)
    return u * math.cos(a) - t * math.sin(a), u * math.sin(a) + t * math.cos(a)


def hub_core_volume_m3(h=0.00025):
    """Drawn volume (m3) of the D-202 hub core: centre block (rounded edges) + two sleeves + bridge boss, minus the tube bores (diameter ARM_OD; 2 x DBL_RO over the doublers), the bridge bore with its
    45 deg conical corner, the five 3 mm pins and the four 4.8 mm lead exits. Integrated on a regular grid of pitch h (0.25 mm; error well under 0.1 g); the strut sockets, webs and the
    tray pad are added analytically in hub_mass_g."""
    import numpy as np
    x0, x1 = HUB[0] + BLK_X[0] - 0.001, HUB[0] + COL_X1 + 0.001
    ext = 0.034                                # |y|, |z| of the L 32 octagonal sleeves reach about 31.3 / 26.4 mm
    xs = np.arange(x0 + h / 2, x1, h)
    ys = np.arange(-ext + h / 2, ext, h)
    Y, Z = np.meshgrid(ys, ys, indexing='ij')
    tot = 0.0
    for x in xs:
        dx_rel = x - HUB[0]
        inside = np.zeros(Y.shape, dtype=bool)
        # centre block with rounded x-parallel edges
        if BLK_X[0] <= dx_rel <= BLK_X[1]:
            ay, az = np.abs(Y), np.abs(Z - BLK_Z)
            cy, cz = np.maximum(ay - (CB - R_CB), 0.0), np.maximum(az - (CB - R_CB), 0.0)
            inside |= (ay <= CB) & (az <= CB) & (cy * cy + cz * cz <= R_CB * R_CB)
        # (T-077 p4 pocket cut applied after the union below)
        # D-220 collar (24 x 24 mm, x +24..+45 rel.)
        if BLK_X[1] <= dx_rel <= COL_X1:
            ay, az = np.abs(Y), np.maximum(np.abs(Z - 0.5 * (COL_Z[0] + COL_Z[1])) - 0.0, 0.0)
            hz = 0.5 * (COL_Z[1] - COL_Z[0])
            cy2, cz2 = np.maximum(ay - (COL_HY - R_CB), 0.0), np.maximum(np.abs(Z - 0.5 * (COL_Z[0] + COL_Z[1])) - (hz - R_CB), 0.0)
            inside |= (ay <= COL_HY) & (np.abs(Z - 0.5 * (COL_Z[0] + COL_Z[1])) <= hz) & (cy2 * cy2 + cz2 * cz2 <= R_CB * R_CB)
        # bridge boss
        if BLK_X[1] - 0.0005 <= dx_rel <= HUB_X1 - HUB[0]:
            inside |= (Y * Y + (Z - BR_Z) ** 2 <= R_BR * R_BR)
        if POCKET_R > 0 and dx_rel >= POCKET_X0:                  # T-077 p4: lightening cut, cylinder R about the bridge axis; p5: concave shoulder fillet (profile R(x) = R + rho - sqrt(rho^2 - (X0 + rho - x)^2) over x0..x0 + rho)
            t_ = max(POCKET_X0 + POCKET_SH_R - dx_rel, 0.0)
            Rp = POCKET_R if t_ <= 0.0 else POCKET_R + POCKET_SH_R - math.sqrt(max(POCKET_SH_R ** 2 - t_ * t_, 0.0))
            inside &= (Y * Y + (Z - BR_Z) ** 2 <= Rp * Rp)
        sub = np.zeros(Y.shape, dtype=bool)
        for T in 'AB':
            xt, phi = TUBE_X[T], TUBE_PHI[T]
            U, Tt = _yz_ut(phi, Y, Z)
            d2 = Tt * Tt + (x - xt) ** 2
            inside |= (np.abs(U) <= SLV_L) & (np.maximum(np.maximum(np.abs(x - xt), np.abs(Tt)), (np.abs(x - xt) + np.abs(Tt)) / math.sqrt(2.0)) <= SLV_R)   # octagon, apothem SLV_R
            sub |= d2 <= TUBE_RO ** 2
            sub |= (np.abs(U) >= DBL_S0) & (np.abs(U) <= DBL_S1) & (d2 <= DBL_RO ** 2)
            for st in ST:
                if TUBE_OF[st] != T:
                    continue
                sg = STN_S[st]
                for sp in (HOLE_S,):                       # lead exit hole: along t on the SIG side, from the bore out through the sleeve
                    sub |= ((U - sg * sp) ** 2 + (x - xt) ** 2 <= HOLE_R ** 2) & (Tt * SIG[st] > 0.0055)
                x_hi = xt + TUBE_RO + SLV_WALL
                x_lo = PIN_X0[st] if T == 'A' else HUB[0] + BLK_X[0] - 0.0015      # tube B pins: access hole from the block front face
                sub |= ((U - sg * PIN_S) ** 2 + Tt * Tt <= (PIN_D / 2) ** 2) & (x >= x_lo) & (x <= x_hi)
        sub |= (Y * Y + Z * Z <= (PIN_D / 2) ** 2) & (x >= PINC_X0) & (x <= HUB[0] + BLK_X[1])
        if dx_rel >= BORE_X0 - HUB[0]:
            q_ = dx_rel - (BORE_X0 - HUB[0])
            rr = BR_RO if q_ >= BR_CHAMFER else BR_RO - BR_CHAMFER + q_   # D-207 conical floor corner
            sub |= (Y * Y + (Z - BR_Z) ** 2 <= rr * rr)
        tot += float(np.count_nonzero(inside & ~sub)) * h ** 3
    return tot


_HUB_OUTER = []


def hub_outer():
    """Outer hub body mesh (verts, tris, OCC volumes with and without the junction fillets); built once per process (cached on disk)."""
    if not _HUB_OUTER:
        from . import hub_body
        _HUB_OUTER.append(hub_body.hub_outer_mesh(hub_body.cad_params()))
    return _HUB_OUTER[0]


_HUB_VOL = []


def hub_vol_m3():
    """Drawn volume (m3) of the machined hub CGE-001: core volume by hub_core_volume_m3 (block + two octagonal L 32 sleeves minus bores, pins, lead exits) plus the junction fillet material (OCC: filleted minus
    sharp body, hub_body.py) plus the strut sockets, strut webs and tray pad (analytic, overlaps with the core ignored, < 0.2 g) minus the sleeve-mouth and lead-exit chamfers (analytic). No lightening pockets (T-080 s3.1:
    the knee-mill shape is the upper-mass-end hub while Tormach access is unconfirmed; pockets: size "-")."""
    if not _HUB_VOL:
        _HUB_VOL.append(hub_core_volume_m3())
    r_ = hub_outer()
    v = _HUB_VOL[0] + (r_['vol_fillet_mm3'] - r_['vol_sharp_mm3']) * 1e-9      # D-207: junction fillet material (OCC volume with fillets minus the same body without)
    Rs = STRUT_OD / 2 + HUB_W
    ls = HUB_STRUT_S[1] + 0.002
    v += 2 * (math.pi * Rs ** 2 * ls - math.pi * (STRUT_OD / 2) ** 2 * HUB_STRUT_S[1] + HUB_W * 0.006 * (-HUB_STRUT_S[0] - 0.0015))
    v += (HUB_PAD[1][0] - HUB_PAD[0][0]) * (HUB_PAD[1][1] - HUB_PAD[0][1]) * (HUB_PAD[1][2] - HUB_PAD[0][2])
    v -= 4 * 2 * math.pi * (DBL_RO + MOUTH_CH / 3) * MOUTH_CH * MOUTH_CH / 2          # 4 sleeve mouths: triangle MOUTH_CH x MOUTH_CH / 2 swept round the bore
    v -= 4 * 2 * math.pi * (HOLE_R + HOLE_CH / 3) * HOLE_CH * HOLE_CH / 2             # 4 lead exits: same on the hole
    if BORE_MO_R > 0:                                                                # T-077 p5: rounded bore mouth edge: region between the corner and the quarter circle, swept round the bore (numeric Pappus, 2-D grid h = r / 400)
        n_ = 400; hh = BORE_MO_R / n_; acc = 0.0
        for i_ in range(n_):
            for j_ in range(n_):
                xq, rq = (i_ + 0.5) * hh, (j_ + 0.5) * hh                                 # x back from the mouth face, radial excess over the bore
                if (BORE_MO_R - xq) ** 2 + (BORE_MO_R - rq) ** 2 > BORE_MO_R ** 2:         # outside the circle centred (r, r) = removed
                    acc += 2 * math.pi * (BR_RO + rq) * hh * hh
        v -= acc
    return v


def hub_mass_g():
    return hub_vol_m3() * 1e6 * RHO_AL


def _rrect_part(y0, y1, hz, r, round_lo, round_hi, n=6):
    """Rectangle y0..y1 x +-hz in (y, z) with corner radius r only on the low-y and/or high-y end (T-077 p5: the cup plate split into web and cantilever)."""
    out = []
    spec = []
    if round_hi:
        spec += [(y1 - r, hz - r, 0.0), ]
    else:
        spec += [(y1, hz, None)]
    if round_lo:
        spec += [(y0 + r, hz - r, 90.0), (y0 + r, -hz + r, 180.0)]
    else:
        spec += [(y0, hz, None), (y0, -hz, None)]
    if round_hi:
        spec += [(y1 - r, -hz + r, 270.0)]
    else:
        spec += [(y1, -hz, None)]
    for cy, cz, a0 in spec:
        if a0 is None:
            out.append((cy, cz))
            continue
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            out.append((cy + r * math.cos(a), cz + r * math.sin(a)))
    return out


def _rrect(hy, hz, r, n=6):
    """Rounded-rectangle loop in (y, z), half sizes hy, hz, corner radius r."""
    out = []
    for cy, cz, a0 in ((hy - r, hz - r, 0.0), (-hy + r, hz - r, 90.0), (-hy + r, -hz + r, 180.0), (hy - r, -hz + r, 270.0)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            out.append((cy + r * math.cos(a), cz + r * math.sin(a)))
    return out


# D-194 rib fairing: with the datum 5 mm lower the 14 mm rib (axis z 0) stays inside both skins to x 0.135 and then rises out of the upper skin (zu < 7 mm,
# 6.2 mm proud at the hinge x 0.184); the lower skin never exposes it. Blister 17 mm wide, top 1.5 mm over the tube, from x 0.130 to the hinge,
# trimmed by the core and the rib when built. Outboard of the elevon (y 0.35) so no clearance issue. Basis: structures keep the 14x12 rib (STRUCTURES-R), so it is faired not shrunk.
RIBF_X0 = 0.130                             # D-194 blister start (kept for the record; T-077 p8 fairings start at RIB_X0)
RIBF_R = RIB_OD / 2 + 0.0002 + 0.0012       # T-077 p8: fairing outer radius 13.9 mm = rib 12.5 + strap 0.2 (4 plies, undrawn) + 1.2 mm XPS / tape wall (EST)
RIBF_X1 = XH - 0.0075                       # fairings stop 7.5 mm ahead of the hinge: the damper notch starts at x 177.0
RIBF_LOOP_P7 = [(YFIN + dy, z) for dy, z in ((-0.0085, 0.0005), (0.0085, 0.0005), (0.0085, 0.0030), (0.0065, 0.0065), (0.0035, 0.0084),
                                          (-0.0035, 0.0084), (-0.0065, 0.0065), (-0.0085, 0.0030))]


def fin_fairing_loop():
    """XPS fairing section (x, y): elliptical leading edge 4 mm long x 3 mm thick, straight sides, ends at the tube axis (hidden by the tube)."""
    x0, a, b = XH + 0.0003, 0.004, 0.0015
    el = [(x0 + a + a * math.cos(math.radians(th)), b * math.sin(math.radians(th))) for th in range(100, 261, 10)]
    return [(XFIN_T, b), (x0 + a, b)] + el + [(x0 + a, -b), (XFIN_T, -b)]



# ------------------------------------------------------------------ T-077 R1'' pack tray CGE-008 (T-073 / T-076 passing variant, RDQ 2,800 mAh pack 107 x 33 x 46 mm)
# One source for the drawn solids (TRAY_ADD, disjoint boxes) and the window cuts (TRAY_CUT, each fully inside one added box), so build and mass use the same numbers.
# R1'': plate 1.2 mm with windows + ribs + 2.0 mm root pad at the hub, end walls 2.0 mm with 3 windows (T-076 t076_step4.py: "30 % windows"; here the drawn fraction is
# printed by tray_stats()), 2 lip tabs 40 x 2.0 mm per lip (y 7..47 and -47..-7). Rib width 2.0 mm (T-073 used 1.2 mm ribs at 50 % windows; the drawn windows are 54 %, wider ribs
# keep the area: EST, not re-checked by the T-073 hand calc). Orientation: plate flat on the bed (z up in the CAD), tabs and walls rise in z (interlayer allowable, T-073).
TRAY_PLATE_T = 0.0012                       # R1'' thin plate: top z 8.0 (pad / pack floor unchanged), bottom z 6.8
TRAY_RIB = 0.002                            # rib / rim width (EST)
TRAY_ROOT_X1 = -0.035 + CAGE_DX                       # solid 2.0 mm root pad x -45..-35 (R1'' "2.0 mm root pad" over the hub flange end)
TRAY_YB = (0.0142, 0.0238)                  # solid band over the phase-lead raceway footprint (the raceway is bonded to the plate underside, common.RW_YO)
TRAY_YL = 0.0394                            # longitudinal rib in the outboard zone
TRAY_NB = 3                                 # window bays along x
TRAY_WN_X = tuple(v + T083_DX for v in (-0.024 - 0.022, -0.008 - 0.022, 0.008 - 0.022))         # end wall window centres x (EST); T-083: follow the pack 3 mm forward
TRAY_WN_W, TRAY_WN_Z = 0.010, (0.0110, 0.0240)


def _tray_solids():
    x0, x1 = TRAY_X0, TRAY_X1
    zb, zt = 0.008 - TRAY_PLATE_T, 0.008
    yo = TRAY_YO
    add, cut = [], []
    add.append(((x0, -yo, zb), (x1, yo, zt), 'tray plate 1.2 mm (R1'')'))
    add.append(((x0, -yo, 0.006), (TRAY_ROOT_X1, yo, zb), 'root pad under the plate (2.0 mm total)'))
    add.append(((TRAY_ROOT_X1, -TRAY_RIB / 2, 0.006), (x1, TRAY_RIB / 2, zb), 'centre rib under the plate, tangent to the bridge tube (z 6.0)'))
    xs = [TRAY_ROOT_X1 + TRAY_RIB]
    bw = ((x1 - TRAY_RIB) - xs[0] - (TRAY_NB - 1) * TRAY_RIB) / TRAY_NB
    xl = xs[0]
    bays = []
    for k in range(TRAY_NB):
        bays.append((xl, xl + bw))
        xl += bw + TRAY_RIB
    yz = [(TRAY_RIB / 2 + TRAY_RIB / 2, TRAY_YB[0]),                                  # inner zone |y| 2.0 .. 14.2
          (TRAY_YB[1], TRAY_YL - TRAY_RIB / 2), (TRAY_YL + TRAY_RIB / 2, TRAY_YO - TRAY_RIB)]  # outer zones 23.8 .. 38.4 and 40.4 .. 54.0
    for sy in (1, -1):
        for (xa, xb) in bays:
            for (ya, yb) in yz:
                lo, hi = sorted((sy * ya, sy * yb))
                cut.append(((xa, lo, zb - 0.0001), (xb, hi, zt + 0.0001), 'plate window'))
    # end walls (2.0 mm, z 8..wall top) with three windows each
    wx0, wx1 = PACK_X[0] - TRIM_FWD, PACK_X[1] + TRIM
    for sy in (1, -1):
        lo, hi = sorted((sy * TRAY_YI, sy * TRAY_YO))
        add.append(((wx0, lo, zt), (wx1, hi, TRAY_WALL_TOP), 'tray end wall %s' % ('R' if sy > 0 else 'L')))
        for xc in TRAY_WN_X:
            cut.append(((xc - TRAY_WN_W / 2, lo - 0.0001, TRAY_WN_Z[0]), (xc + TRAY_WN_W / 2, hi + 0.0001, TRAY_WN_Z[1]), 'end wall window'))
    # lips: two tabs 40 x 2.0 mm per lip
    for (xa, xb, zh, nm) in ((wx1, wx1 + 0.002, 0.018, 'rear'),):   # T-115 / D-272 sub-decision A: the front lip tabs are dropped: the pack front (x -53.5) is 0.8 mm behind the strap front legs (inner face -54.3), which wrap the plate front and are the forward stop, and the tabs would sit in the upper hub conduits (|y| <= 20.2, rear face -54.1) and the strap legs (x -55.9..-54.3). Was ((wx0 - 0.002, wx0, 0.020, 'front'), (wx1, wx1 + 0.002, 0.018, 'rear'))
        for sy in (1, -1):
            lo, hi = sorted((sy * 0.007, sy * 0.047))
            add.append(((xa, lo, zt), (xb, hi, zh), 'tray %s lip tab' % nm))
    return add, cut


TRAY_ADD, TRAY_CUT = _tray_solids()


def _bv(lo, hi):
    return (hi[0] - lo[0]) * (hi[1] - lo[1]) * (hi[2] - lo[2])


def tray_volume_m3():
    """Solid volume of the drawn tray: added boxes minus the through-windows (windows lie inside one added box; the clip of the 0.1 mm overcut is removed)."""
    v = sum(_bv(lo, hi) for lo, hi, _ in TRAY_ADD)
    for lo, hi, nm in TRAY_CUT:
        lo2 = (lo[0], lo[1], lo[2] + 0.0001) if nm == 'plate window' else (lo[0], lo[1] + 0.0001, lo[2])
        hi2 = (hi[0], hi[1], hi[2] - 0.0001) if nm == 'plate window' else (hi[0], hi[1] - 0.0001, hi[2])
        v -= _bv(lo2, hi2)
    return v


def tray_stats():
    pl = [a for a in TRAY_ADD if a[2].startswith('tray plate')][0]
    pa = (pl[1][0] - pl[0][0]) * (pl[1][1] - pl[0][1])
    wa = sum((hi[0] - lo[0]) * (hi[1] - lo[1]) for lo, hi, nm in TRAY_CUT if nm == 'plate window')
    return dict(plate_area_mm2=pa * 1e6, window_area_mm2=wa * 1e6, window_frac=wa / pa, solid_cm3=tray_volume_m3() * 1e6)

# ------------------------------------------------------------------ wing / fins / cage parts
# wing (MASS-GATE 220 allocation; STRUCTURES iteration 2: 191 g)
# D-278 (T-143b, EST): core mass follows the span. At B = SPAN_OLD (0.90 m) the typed 100.1 g is kept exactly; every metre of span beyond it adds the foam section
# (core section 3372 mm2, CALC from core_loop, hinge-forward part) x 25 kg/m3 and the tape skin at the old rate (24.2 g per 0.9 m of span, iter2_run.py:18; knowledge/span-plus-50-2026-12-06.md s2).
CORE_ADD_FOAM_G = 3372e-6 * (B - SPAN_OLD) * 25.0 * 1000.0          # g: section x added length x 25 kg/m3 (both tips together)
CORE_ADD_TAPE_G = 24.2 * (B - SPAN_OLD) / SPAN_OLD                   # g: tape at 24.2 g per 0.9 m of span
CORE_TAPE_UNDER_GLASS_G = 21.5             # T-335 (E3-8): the glass goes on bare sanded foam, so the tape drawn under it (|y| <= 0.40 m) comes off; 21.5 of 25.5 g (docs/audits/2026-12-22-audit-verification-V4.md s E3-8; mechanism/out/T286_data/V4/tape.txt)
CORE_G = 100.1 + CORE_ADD_FOAM_G + CORE_ADD_TAPE_G - CORE_TAPE_UNDER_GLASS_G
P('WNG-001', 'Wing core, XPS 25 kg/m3, bare foam under the glass skin (|y| <= 400 mm) + tape skin on the two tips only (|y| > 400 mm, 4.0 g, put on after the glass has cured) + hinge tape; glue has no mass of its own: weigh it on the first core (T-335, E3-8)', 'wing', round(CORE_G, 1), 'XPS foam 25 kg/m3 + packing tape')   # QP-4 FIXES item 3: 116 - 13.7 (foam 82 g x 5/30) - 0.3 (elevon span moved 10 mm); D-193 S5010: core section area 3457 -> 3372 mm2 (CALC from core_loop, hinge-forward part) = -85 mm2 x 0.90 m x 25 kg/m3 = -1.9 g
for s_ in 'RL':
    if HAS_STRIP15:      # D-278: no strip is drawn at A_SPAN 0.90 (the old wing has none)
        _sf = strip15_mass_parts()
        P('WNG-015-' + s_, 'Fixed trailing-edge strip (%s, D-278 / T-143b): XPS 25 kg/m3, the wing aft section (hinge x %.1f mm to the trailing edge) with its nose on the slanted cove face, bonded to the core cove face, tape skin, no glass; |y| %.0f..%.0f mm; EST mass = section %.0f mm2 x %.0f mm x 25 kg/m3 foam %.2f g + tape %.2f g (%.0f g/m2 EST) + epoxy bond line %.2f g' % (s_, XH * 1e3, STRIP_Y0 * 1e3, STRIP15_Y1 * 1e3, abs(_poly_area(strip15_loop())) * 1e6, STRIP15_L * 1e3, _sf[0], _sf[1], STRIP15_TAPE_GM2, _sf[2]), 'wing', round(sum(_sf), 2), 'XPS foam 25 kg/m3 + packing tape + epoxy')
if HAS_STRIP16:      # D-279 (T-143e)
    _sf16 = strip15_mass_parts(STRIP16_L, 2)
    P('WNG-016', 'Fixed trailing-edge strip, centre (D-279 / T-143e): XPS 25 kg/m3, the wing aft section (hinge x %.1f mm to the trailing edge) with its nose on the slanted cove face, bonded to the (skinned) core cove face between the two elevons, tape skin, no glass; |y| <= %.1f mm (the elevon end clearance %.1f mm inside ELEV_Y0 %.0f mm); EST mass = section %.0f mm2 x %.0f mm x 25 kg/m3 foam %.2f g + tape %.2f g (%.0f g/m2 EST, both end faces) + epoxy bond line %.2f g' % (XH * 1e3, STRIP16_Y1 * 1e3, GAP_Y * 1e3, ELEV_Y0 * 1e3, abs(_poly_area(strip15_loop())) * 1e6, STRIP16_L * 1e3, _sf16[0], _sf16[1], STRIP15_TAPE_GM2, _sf16[2]), 'wing', round(sum(_sf16), 2), 'XPS foam 25 kg/m3 + packing tape + epoxy')
P('WNG-011', 'Wing torsion skin: 1 ply 48 g/m2 glass at +-45 deg wet-laid on the core, closed over the leading edge and the cove face, y -0.40..+0.40, wet ply 0.054 mm (EST) drawn as a shell inside the core outline; openings as the core (slots, pockets, windows); mass = shell volume x %.2f g/cm3 (88 g/m2 / 0.054 mm, T-071 l.24)' % SKIN_RHO, 'wing', round(skin_mass_g(), 1), 'glass cloth 48 g/m2 + epoxy')
P('WNG-012', 'Cove CF strip %.0f x %.0f mm (BOM T5; the 3 mm2 section of T-071 l.32), y -0.40..+0.40, under the skin on the cove face; mass = volume x 1.55 g/cm3' % (STRIP_W * 1e3, STRIP_TH * 1e3), 'wing', round(strip_mass_g(), 1), 'CFRP strip')
for s_ in 'RL':
    P('WNG-014-' + s_, 'Wing torsion skin plies 2-%d (%s, T-077 p8, D-226 / AM-016): %d more plies of 48 g/m2 glass at +-45 deg wet-laid over ply 1, |y| %.3f..%.3f (the torsion bay between the centre and fin bulkheads plus laps), closed over the LE and the cove face; drawn inside ply 1 (core machined smaller by the total); mass = shell volume x %.2f g/cm3' % (SKIN_N, s_, SKIN_N - 1, SKN2_Y[0], SKN2_Y[1], SKIN_RHO), 'wing', round(ply_mass_g(), 1), 'glass cloth 48 g/m2 + epoxy')
    _cb = centre_bulkhead_masses()
    P('WNG-013-' + s_, 'Centre bulkhead (%s, T-077 p8, D-226 s3): 0.5 mm CF sheet (waterjet, BOM T2) cut to the cell inside the %d skin plies (LE to the cove), y %s%.1f..%.1f mm, spar hole 12 mm (flox), servo-lead slot and (left) I2C hole; 2-ply 1080 tape lap 8 mm on the skin round the edge; CGE-006 flange bonded on its inboard face. Mass = plate %.2f g (area x 0.5 mm x 1.6 g/cm3) + tape lap %.2f g + flange bond line %.2f g (EST)' % (s_, SKIN_N, '' if s_ == 'R' else '-', CN_Y * 1e3, (CN_Y + FNB_T) * 1e3, _cb[0], _cb[1], _cb[2]), 'wing', round(sum(_cb), 1), 'CF fabric laminate (cut sheet) + glass tape')
P('WNG-002', 'Spar, CF tube 12x10 x %.2f m (D-278: full span B, tip to tip, flush with the core tips)' % B, 'wing', round(tube_g(B, SPAR_OD, SPAR_ID), 1), 'CFRP tube')
for pid, nm in (('WNG-003-C', 'centre'), ('WNG-004-R', 'right strut'), ('WNG-004-L', 'left strut'),
                ('WNG-005-R', 'right rib'), ('WNG-005-L', 'left rib')):
    P(pid, 'Spar plug (%s clamp)' % nm, 'wing', 1.2, 'PETG (printed)')   # QP-4 FIXES 1.65 -> 1.2 g (1.2 mm wall, EST)
# D-271 (T-114, AM-102): elevon skin = 2 plies 1080 glass + 635 epoxy wet layup (the same stock and method as the wing skin WNG-011) on both faces and the nose face, replacing the tape skin, so each
# elevon is a closed torsion cell (the tape hinge on the upper surface stays). Mass: 1080 cloth 1.45 oz/yd2 = 49.2 g/m2 (BOM T3) x 2 plies, resin about 1:1 by weight (EST) -> 197 g/m2 x wetted area
# (2 x 61.25 x 310 + 8.6 x 310 mm2 = 0.0407 m2) = 8.0 g, less the tape it replaces (EST 2.3 g) = +5.7 g EST per elevon (mechanism/out/T114_design.md). Horn straps (2 plies 1080 over the rib edges) are undrawn,
# as the wing rib straps (STRAP_PLY): their mass is inside the 8.0 g skin lump (EST).
ELEV_SKIN_PLY = 2                            # D-271: plies of 1080 per face
ELEV_GLASS_DM_G = 5.7                        # D-271 EST: net mass change of the glass skin per elevon
ELEV_MASS_G = round(6.7 + ELEV_GLASS_DM_G, 1)   # 12.4 g EST
P('WNG-006-R', 'Elevon right (D-271: 2 plies 1080 glass + epoxy wet-layup skin on both faces and the nose face, a closed torsion cell; tape hinge on the upper surface only; mass 6.7 g foam + tape + 5.7 g EST glass net of the tape)', 'wing', ELEV_MASS_G, 'XPS foam + 1080 glass / epoxy skin')   # 8.5 - 0.73 (foam 4.4 g x 5/30) + 0.26 (10 mm more span); D-193 S5010: aft-section area 410 -> 247 mm2 (CALC) x 0.309 m x 25 kg/m3 = -1.26 g per elevon
P('WNG-006-L', 'Elevon left (D-271: glass skin as the right elevon)', 'wing', ELEV_MASS_G, 'XPS foam + 1080 glass / epoxy skin')
for s_ in 'RL':
    _bm = bal_masses()
    P('WNG-007-' + s_, 'Elevon balance and stop tabs (D-187 v2, D-205, T-077 p8, T-335 %s): %.1f g lead strip %.0f mm ahead of the hinge (%.1f x %.2f mm x %.0f mm, three layers of 1/64 in lead sheet, two slots %.1f x %.1f mm for the tabs) + 2 carbon stop tabs on edge (%.1f mm in y = two layers of BOM T2 0.5 mm sheet, %.1f mm deep, %.0f mm into the elevon) %.2f g + 2 epoxy-flock ties %.0f mm wide between the glass skins %.2f g (caps are separate parts WNG-008)' % (s_, _bm[0], BAL_REACH * 1e3, BAL_L * 1e3, BAL_T * 1e3, BAL_W * 1e3, BAL_SLOT_W * 1e3, BAL_SLOT_L * 1e3, BAL_ARM_W * 1e3, BAL_ARM_T * 1e3, BAL_BURY * 1e3, _bm[1], BAL_FLK_W * 1e3, _bm[2]), 'wing', round(sum(_bm), 2), 'lead + CFRP sheet + epoxy / flock')
    for sd in 'UL':      # FIXES2: lens caps with the mechanical stop bosses (mass from the drawn volume, PETG 1.27 g/cm3)
        P('WNG-008-%s%s' % (s_, sd), 'Lens cap + stop bosses (%s, %s skin): wall %.1f mm, %.1f mm over a %.0f mm wide band at each boss (T-335), >= %.1f mm clearance to the lead and tabs at the +-%.0f deg stop' % (s_, 'upper' if sd == 'U' else 'lower', CAP_WALL * 1e3, (CAP_WALL + CAP_PAD_T) * 1e3, CAP_PAD_W * 1e3, CAP_CLR * 1e3, ELEV_STOP),
          'wing', round(cap_mass_g(sd), 1), 'PETG (printed)')
    P('WNG-009-' + s_, 'Hinge damper stator (%s): printed housing + pin, 40,000 cSt silicone fluid (D-283; preload strips removed)' % s_, 'wing', DMP_STATOR_G, 'PETG + silicone')
    P('WNG-010-' + s_, 'Hinge damper rotor (%s): sleeve + flange bonded on the elevon tip' % s_, 'wing', DMP_ROTOR_G, 'PETG (printed)')
# fins (allocation 70 g; STRUCTURES iteration 2: 119 g)
for s in 'RL':
    P('FIN-001-' + s, 'Fin tube 16x14 x %.4f m (%s; T-084: 2 x FIN_H, was 0.36 m)' % (2 * FIN_H, s), 'fins', round(tube_g(2 * FIN_H, FIN_OD, FIN_ID), 1), 'CFRP tube')
    P('FIN-002-' + s, 'Fin rib tube 25x23 (%s; blue as the BOM R15 listing says, shade EST)' % s, 'fins', round(tube_g(RIB_X1 - RIB_X0, RIB_OD, RIB_ID), 1), 'CFRP tube')      # D-200: mass from the drawn length (215.5 mm; was 14.8 g for the DOC 0.227 m)
    P('FIN-003-' + s, 'Fin root fitting (%s; T-083b, replaces the PETG root block): machined 6061-T6, ring OD %.1f / bore %.1f x %.0f mm on the fin tube, plug OD %.1f / ID %.1f x %.0f mm bonded inside the 25x23 rib end, end plate %.1f mm x %.1f mm diameter notched by the fin tube; mass = drawn volume (voxel 0.2 mm) x 2.70 g/cm3'
      % (s, 2 * (FIN_OD / 2 + FB_GAP + FB_TR) * 1e3, (FIN_OD + 2 * FB_GAP) * 1e3, FB_HR * 1e3, (RIB_ID - 2 * FB_GAP) * 1e3, (RIB_ID - 2 * FB_GAP - 2 * FB_TP) * 1e3, (RIB_X1 - BLK_X0) * 1e3, FB_TE * 1e3, 2 * FB_RD * 1e3),
      'fins', round(fin_block_volume_m3() * 1e6 * RHO_AL, 2), 'Al 6061-T6 (machined)')
    P('FIN-004-' + s, 'Fin fairing 3 mm XPS + tape (%s; T-084: 2 x FIN_H tall, mass scaled from the listed 8.4 g at 0.36 m by height, EST)' % s, 'fins', round(8.4 * FIN_H / 0.18, 2), 'XPS foam + tape')
    if P5_CLAMSHELL:
        P('FIN-005-' + s, 'Clamshell cradle on spar (%s, T-077 p5, D-221): ring wall 2.0 mm on the spar (60 mm), socket 18 x 18 mm x 40 mm round the 14 mm rib, 4 mm pin bosses, printed PETG; mass = drawn volume x T-067 basis' % s, 'fins', 1.0, 'PETG (printed)')
        P('FIN-007-' + s, 'Clamshell CF plates (%s): 2 plates 0.5 mm x 41.5 x 24 mm (T-077 p6 trim of the p5 50 x 64; the record says about 50 x 75; corner radii -), waterjet-cut from 0.5 mm CF sheet (ACP PDS Dec 2014, 1.6 g/cm3), bonded on the cradle top and bottom faces; mass = drawn volume x 1.6' % s, 'fins', 6.0, 'CF fabric laminate (cut sheet)')
        P('FIN-008-' + s, 'Clamshell pins (%s): 3 x 3 mm carbon rod x 21.8 mm, vertical through the cradle bosses, the rib walls and the plates (T-071b B.2)' % s, 'fins', round(3 * math.pi / 4 * CLAM_PD ** 2 * CLAM_PIN_L * 1.6e6, 2), 'CF rod')
    else:
        _fn = fin_node_masses()
        P('FIN-005-' + s, 'Fin node bulkheads (%s, T-077 p8, D-226 s3; replaces the printed rib saddle): two 0.5 mm CF sheet bulkheads (waterjet, BOM T2) at |y| %.1f..%.1f and %.1f..%.1f mm (0.5 mm from the 25 mm rib flanks), cut to the cell inside the %d skin plies from the LE to x %.0f, spar holes 12 mm (flox), slotted into the core; rib bonded between them by flox fillets (%.0f mm wide per flank, EST) over x %.1f..%.0f; 2-ply 1080 tape laps 8 mm on both skins. Mass = plates %.2f + tape laps %.2f + flox %.2f g (EST)'
          % (s, (RIB_Y - RIB_OD / 2 - FNB_GAP - FNB_T) * 1e3, (RIB_Y - RIB_OD / 2 - FNB_GAP) * 1e3, (RIB_Y + RIB_OD / 2 + FNB_GAP) * 1e3, (RIB_Y + RIB_OD / 2 + FNB_GAP + FNB_T) * 1e3, SKIN_N, FNB_X1 * 1e3, FNB_FIL_W * 1e3, RIB_X0 * 1e3, FNB_X1 * 1e3, _fn[0], _fn[1], _fn[2]),
          'fins', round(_fn[0] + _fn[1] + _fn[2], 1), 'CF fabric laminate (cut sheet) + glass tape + flox')
        P('FIN-009-' + s, 'Fin node in-plane plates (%s, T-077 p8, D-226 s3): two 0.5 mm CF sheet plates (waterjet, BOM T2) under the upper and lower skin plies, x %.0f..%.0f, |y - %.0f| <= %.0f mm, bent to the airfoil, notched round the rib; plus the two rib straps (undrawn laminate: 4 plies 0/90 1080 over the rib top and bottom, 8 mm laps on the skin, x %.1f..%.0f). Mass = plates %.2f (notch EST) + straps %.2f g (EST)'
          % (s, FNP_X[0] * 1e3, FNP_X[1] * 1e3, RIB_Y * 1e3, FNP_HY * 1e3, RIB_X0 * 1e3, FNB_X1 * 1e3, _fn[3], _fn[4]), 'fins', round(_fn[3] + _fn[4], 1), 'CF fabric laminate (cut sheet) + glass tape')
    P('FIN-006-' + s, 'Rib fairing, upper (%s, T-077 p8): XPS + tape blister over the 25 mm rib and its strap, half-round R %.1f mm about the rib axis, x %.1f..%.1f (stops 7.5 mm ahead of the hinge, clear of the damper notch), trimmed to the skin; mass EST' % (s, RIBF_R * 1e3, RIB_X0 * 1e3, RIBF_X1 * 1e3), 'fins', 0.6, 'XPS foam + tape')
    P('FIN-010-' + s, 'Rib fairing, lower (%s, T-077 p8): XPS + tape blister under the 25 mm rib (it stands 0.9..4 mm proud of the lower skin), half-round R %.1f mm, x %.1f..%.1f, trimmed to the skin; mass EST' % (s, RIBF_R * 1e3, RIB_X0 * 1e3, RIBF_X1 * 1e3), 'fins', 0.4, 'XPS foam + tape')
# cage (allocation 135; STRUCTURES iteration 2: 122 g)
P('CGE-001', 'Hub (machined 6061-T6, D-220 / D-221 / D-222: two OCTAGONAL sleeves %.0f mm across flats, %.1f mm wall at the flats, over s +-%.0f mm of both arm tubes, tube bores drawn %.0f mm (%.0f mm over the doublers, s %.0f..%.0f mm), %.1f x %.0f x %.0f mm centre block on the bridge axis to the tray face, 3 mm edge radii, internal radii %.1f / %.1f mm at the junctions, 0.5 mm sleeve-mouth and lead-exit chamfers, 2 strut sockets, tray flange; hub pockets T-077 p4: block aft of x +15.5 and the 30 mm bond collar (D-220) turned to a cylinder R %.2f mm about the bridge axis (wall %.2f mm round the 16 mm bore); final ream and flats: D-289)' % (2e3 * SLV_R, 1e3 * (SLV_R - DBL_RO), SLV_L * 1e3, ARM_OD * 1e3, 2e3 * DBL_RO, DBL_S0 * 1e3, SLV_L * 1e3, (BLK_X[1] - BLK_X[0]) * 1e3, 2e3 * CB, 2e3 * CB, HUB_FIL, HUB_FIL_A, POCKET_R * 1e3, POCKET_R * 1e3 - BR_RO * 1e3), 'cage', round(hub_mass_g(), 1), 'Al 6061-T6 (machined)')
for t_ in 'AB':
    P('CGE-002-' + t_, 'Arm tube %s 10x8 x %.4f m, ONE continuous tube from motor cup to motor cup through the hub (D-202; %s)' % (t_, 2 * TUBE_HL, 'UR + LL' if t_ == 'A' else 'LR + UL'), 'cage', round(tube_g(2 * TUBE_HL, ARM_OD, ARM_ID), 1), 'CFRP tube')
for s in ST:
    P('CGE-003-' + s, 'Motor cup (%s; printed SOLID, 100 %% infill PETG, 14.96 g from the CAD volume, T-135 N-M2; the mass roll-up reads printed_mass.json, not this placeholder)' % s, 'cage', 4.3, 'PETG (printed)')
    P('CGE-009-' + s, 'Doubler 12x10 x %.0f mm (%s), carbon tube sleeve (R08 offcut, T-115) bonded over the arm tube at s %.0f..%.0f mm 15 mm past the sleeve end, outer 5 mm tapered (D-202, D-222 P1); mass = revolved volume x 1.6 g/cm3 (STRUCTURES CF basis)' % ((DBL_S1 - DBL_S0) * 1e3, s, DBL_S0 * 1e3, DBL_S1 * 1e3), 'cage', round(dbl_volume_m3() * 1e6 * 1.6, 2), 'CFRP tube')
    P('CGE-010-' + s, 'Pin 3 mm carbon rod x %.0f mm (%s) through the arm tube and its sleeve at s %+.0f mm (D-202)' % (PIN_L[s] * 1e3, s, STN_S[s] * PIN_S * 1e3), 'cage', round(math.pi / 4 * PIN_D ** 2 * PIN_L[s] * 1600 * 1000, 2), 'CFRP rod')
P('CGE-010-C', 'Crossing pin 3 mm carbon rod x %.0f mm through both arm tubes and the hub block (D-202)' % ((HUB[0] + BLK_X[1] - PINC_X0) * 1e3), 'cage', round(math.pi / 4 * PIN_D ** 2 * (HUB[0] + BLK_X[1] - PINC_X0) * 1600 * 1000, 2), 'CFRP rod')
P('CGE-004', 'Bridge 16x14 (D-206, torsion; axis z -2 mm; D-202: starts 15 mm aft of the hub axis, bored into the boss)', 'cage', round(tube_g(BR_X1 - BR_X0, BR_OD, BR_ID), 1), 'CFRP tube')
for s in 'RL':
    P('CGE-005-' + s, 'V strut %.0fx%.0f (%s), T-077 p7 (D-225 resize; was 6x4.0, D-219)' % (STRUT_OD * 1e3, STRUT_ID * 1e3, s), 'cage', round(tube_g(math.hypot(STRUT_E[0] - STRUT_S[0], STRUT_E[1] - STRUT_S[1]), STRUT_OD, STRUT_ID), 1), 'CFRP tube')   # T-077: from the drawn length x section x 1600 kg/m3 (STRUCTURES); was 6.5 g listed for 6x4.5
    P('CGE-007-' + s, 'Strut clamp on spar (%s), R4 resized T-077 p7: ring OD 21 x 21, socket OD 12.5 / bore 8 x 27, fillet R 4.0 (mass from printed_mass.json)' % s, 'cage', 1.5, 'PETG (printed)')
if P5_NODE:
    P('CGE-006', 'Centre node saddle (T-077 p5, D-221 s3.2, T-071b N2): ring wall 2.0 mm over 30 mm of the spar, 2.5 mm bridge socket, ears to y +-16.5 (x 29.5..71, 19 mm high, 3 mm thick); X7 Onyx + continuous CF rings (the fibre layout is a manufacturing note, not modelled: layout -), printed z-up; mass = drawn volume x T-067 basis x 0.945 (Onyx 1.20 / PETG 1.27 g/cm3)', 'cage', 2.0, 'Onyx + CF (Markforged X7)')
    P('CGE-011', 'Node plates N2: 2 CF plates 0.5 mm x 41.5 x 19 mm (outline = ear footprint; spar hole 12 mm; corner radii -), waterjet from 0.5 mm CF sheet, y +-(16.5..17.0), bonded between the ears (T-071b N2); mass = drawn volume x 1.6', 'cage', 1.2, 'CF fabric laminate (cut sheet)')
    P('CGE-013', 'Node outer clevis ears: 2 x (41.5 x 19 x 1.5 mm, spar hole 12 mm), Onyx printed z-up, y +-(17.0..18.5), bonded on the plates (T-071b N2: ears on both faces of the plate; thickness EST); mass = drawn volume x T-067 basis x 0.945', 'cage', 1.5, 'Onyx + CF (Markforged X7)')
    P('CGE-012', 'Node pins: 8 x 3 mm carbon rod x 5.2 mm along y through the inner ear, the plate and the outer ear (4 per side, double shear, T-071b N2; positions EST)', 'cage', round(8 * math.pi / 4 * NODE_PIN_D ** 2 * (NODE_EAR_OUT[1] - NODE_EAR_IN[0] + 0.0002) * 1.6e6, 2), 'CF rod')
else:
    P('CGE-006', 'Centre node (T-077 p8, D-226 s3; replaces the printed bridge saddle and the audit T-fitting + 6061 tube + flanges with ONE machined 6061-T6 part, Tormach): octagonal sleeve apothem %.1f mm (wall %.2f at the flats) over |y| <= %.1f mm on the spar, bore %.1f mm (0.15 mm slip fit, not bonded), end flanges %.1f mm thick (x %.0f..%.0f, |z| <= %.0f, inside the skin) bonded on the centre bulkheads, bridge socket boss OD %.1f, socket 16 mm from x %.1f to %.1f (bridge bonded); mass = drawn volume (voxel 0.2 mm) x 2.70 g/cm3'
      % (CN_SLV_A * 1e3, (CN_SLV_A - CN_BORE / 2) * 1e3, (CN_Y - 0.0002) * 1e3, CN_BORE * 1e3, CN_FL_T * 1e3, CN_FL_X[0] * 1e3, CN_FL_X[1] * 1e3, CN_FL_Z * 1e3, 2 * CN_SK_RO * 1e3, CN_SK_X0 * 1e3, BR_X1 * 1e3), 'cage', round(cn_volume_m3() * 1e6 * RHO_AL, 1), 'Al 6061-T6 (machined)')
P('CGE-008', 'Pack tray R1'' (T-077: 1.2 mm windowed plate on a 2.0 mm root pad + ribs, 2.0 mm end walls with windows, two 40 x 2.0 mm tabs per lip; mass = drawn solid volume x 1.27, T-067 basis M applied by printed_mass.json when present)', 'cage', round(tray_volume_m3() * 1e6 * RHO_PETG, 1), 'PETG (printed)')   # T-077: from the drawn volume (solid); was 3.8 g EST

# ------------------------------------------------------------------ wing / fins / cage edges
# wing
E('E-WNG-90', 'WNG-011', 'WNG-001', EPX, 'wing', 'glass skin wet-laid on the foam core (T-070): 1 ply +-45 deg, resin is the bond; vacuum bag or hand roll, practice "-"')
E('E-WNG-91', 'WNG-012', 'WNG-001', EPX, 'wing', 'cove CF strip bonded on the cove face under the skin (T-070)')
E('E-WNG-92', 'WNG-012', 'WNG-011', EPX, 'wing', 'cove CF strip wetted into the skin laminate')
if HAS_STRIP15:
    for s_ in 'RL':      # D-278
        E('E-WNG-93' + s_, 'WNG-015-' + s_, 'WNG-001', EPX, 'wing', 'fixed trailing-edge strip bonded on the core cove face at the tip, outboard of the fin node (D-278)')
if HAS_STRIP16:      # D-279
    E('E-WNG-94', 'WNG-016', 'WNG-001', EPX, 'wing', 'centre fixed trailing-edge strip bonded on the core cove face between the two elevons (D-279)')
for s_ in 'RL':     # T-077 p8 (D-226); explicit ids E-WNG-81..84R/L (en('WNG') would shift the plug edges onto the fixed hinge ids E-WNG-10 / 11)
    E('E-WNG-81' + s_, 'WNG-014-' + s_, 'WNG-011', EPX, 'wing', 'skin plies 2-3 wet-laid on ply 1 (D-226)')
    E('E-WNG-82' + s_, 'WNG-014-' + s_, 'WNG-001', EPX, 'wing', 'skin plies over the core (D-226)')
    E('E-WNG-83' + s_, 'WNG-013-' + s_, 'WNG-001', EPX, 'wing', 'centre bulkhead in its core slot (core segments bonded on both faces, D-226)')
    E('E-WNG-84' + s_, 'WNG-013-' + s_, 'WNG-011', EPX, 'wing', 'centre bulkhead 2-ply 1080 tape lap 8 mm on the skin (D-226)')
E('E-WNG-01', 'WNG-002', 'WNG-001', EPX, 'wing', 'spar bonded in its bore; build rule: bond over |y| <= 0.20 m (FIXES2: 0.15 m gave foam shear 78 kPa, MS +0.11 at the board allowable 103 kPa scale; 0.20 m gives 58 kPa, MS +0.48)')
for pid in ('WNG-003-C', 'WNG-004-R', 'WNG-004-L', 'WNG-005-R', 'WNG-005-L'):
    E(en('WNG'), pid, 'WNG-002', EPX, 'wing', 'plug in the spar bore under a clamp (C2 rule)')
for s in 'RL':
    E('E-WNG-1' + ('0' if s == 'R' else '1'), 'WNG-006-' + s, 'WNG-001', 'CT-TAPE-HINGE', 'wing', 'tape hinge, upper surface; tape film not drawn (product and thickness "—", BOM R05; T-022 Q2)',
      motion=dict(axis='Y', range_deg=[-ELEV_POSE, ELEV_POSE]))
for s in 'RL':
    E('E-WNG-2' + ('0' if s == 'R' else '1'), 'WNG-007-' + s, 'WNG-006-' + s, EPX, 'wing', 'two carbon stop tabs run 15 mm into flock-epoxy pockets in the elevon, tied to both glass skins (T-335, was a butt bond on the nose face, D-187)')
    for k_, sd in enumerate('UL'):
        E('E-WNG-3%d%s' % (k_, s), 'WNG-008-%s%s' % (s, sd), 'WNG-001', EPX, 'wing', 'lens cap flange bonded on the glass skin over the strip window; the stop bosses pass through the window to the tab (FIXES2)')
    E('E-WNG-4' + s, 'WNG-009-' + s, 'WNG-001', EPX, 'wing', 'damper housing bonded in the core notch at the elevon tip, axis on the hinge line (FIXES2)')
    E('E-WNG-5' + s, 'WNG-010-' + s, 'WNG-006-' + s, EPX, 'wing', 'damper rotor flange bonded on the elevon tip face (FIXES2)')
    E('E-WNG-6' + s, 'WNG-010-' + s, 'WNG-009-' + s, EPX, 'wing', 'rotor sleeve in the fluid-filled annulus of the stator, 0.30 mm gaps, not bonded (modelled as a bonded contact so the sequence check sees support; FIXES2)')
# fins
for s in 'RL':
    E(en('FIN'), 'FIN-003-' + s, 'FIN-001-' + s, EPX, 'fins', 'root block wraps the tube')
    E(en('FIN'), 'FIN-003-' + s, 'FIN-002-' + s, EPX, 'fins', 'rib end in the block socket')
    E(en('FIN'), 'FIN-002-' + s, 'FIN-005-' + s, EPX, 'fins', 'rib bonded between the two fin bulkheads: flox fillets on both flanks, x 70.5..176 (T-077 p8, D-226)')
    E(en('FIN'), 'FIN-005-' + s, 'WNG-002', EPX, 'fins', 'spar through the 12 mm holes of both bulkheads, flox (D-226)')
    E(en('FIN'), 'FIN-005-' + s, 'WNG-001', EPX, 'fins', 'bulkheads in their core slots (core segments bonded on both faces, D-226)')
    E(en('FIN'), 'FIN-005-' + s, 'WNG-011', EPX, 'fins', 'bulkhead 2-ply 1080 tape laps 8 mm on both skins (D-226)')
    E(en('FIN'), 'FIN-009-' + s, 'WNG-014-' + s, EPX, 'fins', 'in-plane plates under the skin plies, wet-laid (D-226)')
    E(en('FIN'), 'FIN-009-' + s, 'FIN-005-' + s, EPX, 'fins', 'plates bonded on the bulkhead edges (D-226)')
    E(en('FIN'), 'FIN-002-' + s, 'FIN-009-' + s, EPX, 'fins', 'rib straps (4-ply 0/90 1080) over the rib onto the skin over the plates; flox in the plate notch (D-226)')
    E(en('FIN'), 'FIN-010-' + s, 'FIN-002-' + s, CA, 'fins', 'lower rib fairing under the rib (foam-safe CA)')
    E(en('FIN'), 'FIN-010-' + s, 'WNG-001', CA, 'fins', 'lower rib fairing bonded on the lower skin')
    if P5_CLAMSHELL:
        E(en('FIN'), 'FIN-005-' + s, 'WNG-001', EPX, 'fins', 'clamshell bonded in its foam pocket (placed before the spar: the upper plate cannot pass the spar from below)')
        E(en('FIN'), 'FIN-007-' + s, 'FIN-005-' + s, EPX, 'fins', 'CF plates bonded on the cradle top and bottom faces (frame fraction 0.5 EST, T-071b B.2)')
        E(en('FIN'), 'FIN-008-' + s, 'FIN-005-' + s, EPX, 'fins', 'three CF pins through the cradle bosses (4 mm wall)')
        E(en('FIN'), 'FIN-008-' + s, 'FIN-002-' + s, EPX, 'fins', 'pins through the two rib walls (double shear)')
        E(en('FIN'), 'FIN-008-' + s, 'FIN-007-' + s, EPX, 'fins', 'pins through the plates')
    E(en('FIN'), 'FIN-004-' + s, 'FIN-001-' + s, CA, 'fins', 'fairing in the tube slot (foam-safe CA)')
    E(en('FIN'), 'FIN-004-' + s, 'FIN-002-' + s, CA, 'fins', 'fairing round the rib')
    E(en('FIN'), 'FIN-006-' + s, 'FIN-002-' + s, CA, 'fins', 'rib fairing over the rib top (foam-safe CA), sits on the core skin')
    E(en('FIN'), 'FIN-006-' + s, 'WNG-001', CA, 'fins', 'rib fairing bonded on the upper skin')
# cage
for t_ in 'AB':
    E(en('CGE'), 'CGE-002-' + t_, 'CGE-001', EPX, 'cage', 'tube through the two sleeves and the centre block, bonded over s +-24 mm (D-202)')
for s in ST:
    E(en('CGE'), 'CGE-002-' + TUBE_OF[s], 'CGE-003-' + s, EPX, 'cage', 'tube end in cup sleeve (25 mm)')
    E(en('CGE'), 'CGE-009-' + s, 'CGE-002-' + TUBE_OF[s], EPX, 'cage', 'doubler bonded over the tube, s 11..32 mm (D-202)')
    E(en('CGE'), 'CGE-009-' + s, 'CGE-001', EPX, 'cage', 'doubler in the sleeve bore (D-202)')
    E(en('CGE'), 'CGE-010-' + s, 'CGE-002-' + TUBE_OF[s], EPX, 'cage', 'pin through the tube wall, bonded (D-202)')
    E(en('CGE'), 'CGE-010-' + s, 'CGE-001', EPX, 'cage', 'pin ends in the sleeve walls (D-202)')
for t_ in 'AB':
    E(en('CGE'), 'CGE-010-C', 'CGE-002-' + t_, EPX, 'cage', 'crossing pin through the tube, bonded (D-202)')
E(en('CGE'), 'CGE-010-C', 'CGE-001', EPX, 'cage', 'crossing pin through the centre block (D-202)')
E(en('CGE'), 'CGE-004', 'CGE-001', EPX, 'cage', 'bridge in hub')
E(en('CGE'), 'CGE-004', 'CGE-006', EPX, 'cage', 'bridge bonded in the 24 mm socket of the centre node (T-077 p8, D-226)')
for s_ in 'RL':
    E(en('CGE'), 'CGE-006', 'WNG-013-' + s_, EPX, 'cage', 'centre node end flange bonded on the inboard face of the centre bulkhead, 0.2 mm bond line, epoxy injected after docking (D-226; practice EST)')
if P5_NODE:
    E(en('CGE'), 'CGE-011', 'CGE-006', EPX, 'cage', 'N2 plates bonded on the inner ears (2 x 41.5 x 19 mm faces)')
    E(en('CGE'), 'CGE-013', 'CGE-011', EPX, 'cage', 'outer clevis ears bonded on the plates')
    E(en('CGE'), 'CGE-012', 'CGE-006', EPX, 'cage', 'four pins per side through the ears and the plate (double shear)')
    E(en('CGE'), 'CGE-012', 'CGE-011', EPX, 'cage', 'pins through the plate')
    E(en('CGE'), 'CGE-012', 'CGE-013', EPX, 'cage', 'pins through the outer ear')
    E(en('CGE'), 'CGE-011', 'WNG-002', EPX, 'cage', 'plate spar hole 12 mm round the spar (bonded)')
for s in 'RL':
    E(en('CGE'), 'CGE-005-' + s, 'CGE-001', EPX, 'cage', 'strut in hub')
    E(en('CGE'), 'CGE-005-' + s, 'CGE-007-' + s, EPX, 'cage', 'strut end in clamp boss')
    E(en('CGE'), 'CGE-007-' + s, 'WNG-002', EPX, 'cage', 'clamp wraps the spar')
E(en('CGE'), 'CGE-008', 'CGE-001', EPX, 'cage', 'pack tray bonded to the hub aft face and seated in the core tray slot')


# ------------------------------------------------------------------ geometry builders
def build_wing(ctx):
    core = ctx.part('WNG-001', rgb=(0.85, 0.85, 0.80))
    # AM-084: the core is drawn already machined inside the glass skin (1 ply |y| < 52 mm, 3 plies |y| 52..400 mm, bare foam at the tips) instead of
    # subtracting the 0.054 mm skin shell: the thin boolean left near-coincident faces (891 non-manifold edges, no closed STEP solid)
    _o = core_loop(); _i1 = _offset_loop(_o, SKIN_T); _i3 = _offset_loop(_o, SKIN_N * SKIN_T)
    for _y0, _y1, _lp in ((-B / 2, -SKIN_Y, _o), (-SKIN_Y, -SKN2_Y[0], _i3), (-SKN2_Y[0], SKN2_Y[0], _i1), (SKN2_Y[0], SKIN_Y, _i3), (SKIN_Y, B / 2, _o)):
        core.loft('Y', [(_y0, _lp), (_y1, _lp)], smooth=False, name='core box')
    if HAS_STRIP15:      # D-278 (T-143b): fixed trailing-edge strips, right side drawn, left by mirror
        st15 = ctx.part('WNG-015-R', rgb=(0.80, 0.80, 0.75))
        st15.loft('Y', [(STRIP_Y0, strip15_loop()), (STRIP15_Y1, strip15_loop())], smooth=False, name='fixed trailing-edge strip (XPS, tape skin)')
        ctx.mirror('WNG-015-R', 'WNG-015-L', plane='XZ')
    if HAS_STRIP16:      # D-279 (T-143e): centre fixed trailing-edge strip, one piece |y| <= STRIP16_Y1
        st16 = ctx.part('WNG-016', rgb=(0.80, 0.80, 0.75))
        st16.loft('Y', [(-STRIP16_Y1, strip15_loop()), (STRIP16_Y1, strip15_loop())], smooth=False, name='centre fixed trailing-edge strip (XPS, tape skin)')
    spar = ctx.part('WNG-002', rgb=(0.1, 0.1, 0.1))
    spar.tube('Y', (SPAR_X, -B / 2, 0.0), B, SPAR_OD / 2, SPAR_ID / 2, name='spar tube')
    for pid, y in (('WNG-003-C', 0.0), ('WNG-004-R', 0.30), ('WNG-004-L', -0.30), ('WNG-005-R', YFIN), ('WNG-005-L', -YFIN)):
        pl = ctx.part(pid, rgb=(0.9, 0.9, 0.9))
        pl.tube('Y', (SPAR_X, y - 0.010, 0.0), 0.020, PLUG_R, 0.002, name='plug')
    ev = ctx.part('WNG-006-R', rgb=(0.95, 0.5, 0.1))
    k9.elevon(ev, COORDS, C, 1 - ELEV_FRAC, ELEV_Y0, ELEV_Y1, gap=GAP_Y)
    for dy_ in (-BAL_ARM_DY, BAL_ARM_DY):                 # T-335: pockets for the stop tabs and their flock ties (open at the nose face; the cut starts 0.5 mm ahead of the hinge line, because the lofted nose face bulges 0.26 mm ahead of it, collide_a 2026-12-24)
        _pk = bal_flock_loops()[0]
        ev.cut_prism('Y', BAL_YC + dy_ - BAL_FLK_W / 2, [[(x - 0.0005 if abs(x - XH) < 1e-9 else x, z) for x, z in _pk]], BAL_FLK_W, name='stop tab pocket 3 x 15 mm (T-335)')
    ctx.mirror('WNG-006-R', 'WNG-006-L', plane='XZ')
    bw = ctx.part('WNG-007-R', rgb=(0.35, 0.35, 0.4))
    for dy_ in (-BAL_ARM_DY, BAL_ARM_DY):                 # T-335: carbon plate on edge (exposed part + part in the elevon), flock tie on both sides, above and below
        yc_ = BAL_YC + dy_
        bw.prism('Y', yc_ - BAL_ARM_W / 2, [bal_arm_loop()], BAL_ARM_W, name='carbon stop tab, exposed part')
        bw.prism('Y', yc_ - BAL_ARM_W / 2, [bal_bury_loop()], BAL_ARM_W, name='carbon stop tab, 15 mm in the elevon')
        fw_, fu_, fl_ = bal_flock_loops()
        for ya_ in (yc_ - BAL_FLK_W / 2, yc_ + BAL_ARM_W / 2):
            bw.prism('Y', ya_, [fw_], (BAL_FLK_W - BAL_ARM_W) / 2, name='flock-epoxy tie, side')
        for l_ in (fu_, fl_):
            bw.prism('Y', yc_ - BAL_ARM_W / 2, [l_], BAL_ARM_W, name='flock-epoxy tie, plate edge to skin')
    _ll = bal_lead_loop()                                 # lead strip: full-width front half, aft half in three pieces between the two slots
    _x0, _x1 = min(p[0] for p in _ll), max(p[0] for p in _ll)
    _z0, _z1 = min(p[1] for p in _ll), max(p[1] for p in _ll)
    _xm, _hs = _x1 - BAL_SLOT_L, BAL_SLOT_W / 2
    bw.box((_x0, BAL_YC - BAL_W / 2, _z0), (_xm, BAL_YC + BAL_W / 2, _z1), name='balance lead strip')
    for ya_, yb_ in ((-BAL_W / 2, -BAL_ARM_DY - _hs), (-BAL_ARM_DY + _hs, BAL_ARM_DY - _hs), (BAL_ARM_DY + _hs, BAL_W / 2)):
        bw.box((_xm, BAL_YC + ya_, _z0), (_x1, BAL_YC + yb_, _z1), name='balance lead strip, between the tab slots')
    ctx.mirror('WNG-007-R', 'WNG-007-L', plane='XZ')
    for sd in 'UL':                                       # FIXES2: lens caps with stop bosses (right side; left by mirror)
        cp = ctx.part('WNG-008-R' + sd, rgb=(0.8, 0.8, 0.85))
        wl = CAP_WALL
        cp.prism('Y', CAP_Y0 + wl, [cap_loop(sd)[0]], CAP_Y1 - CAP_Y0 - 2 * wl, name='lens cap arch')
        cp.prism('Y', CAP_Y0, [cap_end_loop(sd)], wl, name='lens cap end wall')
        cp.prism('Y', CAP_Y1 - wl, [cap_end_loop(sd)], wl, name='lens cap end wall')
        for dy_ in (-BAL_ARM_DY, BAL_ARM_DY):
            cp.prism('Y', BAL_YC + dy_ - BOSS_W / 2, [boss_loop(sd)], BOSS_W, name='mechanical stop boss')
            for l_, n_ in zip(cap_pad_loops(sd), ('boss pad, outside (T-335)', 'wedge under the fore ramp (T-335)')):
                cp.prism('Y', BAL_YC + dy_ - CAP_PAD_W / 2, [l_], CAP_PAD_W, name=n_)
        fb_, ff_ = cap_flange_loops(sd)
        cp.prism('Y', CAP_Y0 - CAP_FL_W, [fb_], CAP_FL_W, name='cap bonding flange')
        cp.prism('Y', CAP_Y1, [fb_], CAP_FL_W, name='cap bonding flange')
        cp.prism('Y', CAP_Y0 - CAP_FL_W, [ff_], CAP_Y1 - CAP_Y0 + 2 * CAP_FL_W, name='cap bonding flange (fore)')
        ctx.mirror('WNG-008-R' + sd, 'WNG-008-L' + sd, plane='XZ')
    for sd in 'UL':                                       # core pockets for the bosses (grown 0.3 mm) so they sit in air
        for sy in (1, -1):
            for dy_ in (-BAL_ARM_DY, BAL_ARM_DY):
                yc_ = sy * (BAL_YC + dy_)
                bl = boss_loop(sd)
                cx_ = sum(p[0] for p in bl) / 4.0
                cz_ = sum(p[1] for p in bl) / 4.0
                gl = [(p[0] + (p[0] - cx_) / math.hypot(p[0] - cx_, p[1] - cz_) * 0.0003, p[1] + (p[1] - cz_) / math.hypot(p[0] - cx_, p[1] - cz_) * 0.0003) for p in bl]
                core.cut_prism('Y', yc_ - BOSS_W / 2 - 0.0003, [_ccw(gl)], BOSS_W + 0.0006, name='stop boss pocket')
    ro = ctx.part('WNG-010-R', rgb=(0.9, 0.6, 0.2))        # hinge damper: rotor sleeve + flange on the elevon tip, stator housing in a core notch
    ro.tube('Y', (XH, DMP_SLV[0], HINGE_Z), DMP_SLV[1] - DMP_SLV[0], DMP_R_SLV + DMP_T_SLV / 2, DMP_R_SLV - DMP_T_SLV / 2, name='damper rotor sleeve')
    ro.cylinder('Y', (XH, DMP_FLANGE[0], HINGE_Z), DMP_FLANGE[1] - DMP_FLANGE[0], 0.0056, name='damper rotor flange')
    ctx.mirror('WNG-010-R', 'WNG-010-L', plane='XZ')
    st = ctx.part('WNG-009-R', rgb=(0.5, 0.6, 0.7))
    st.tube('Y', (XH, DMP_H0, HINGE_Z), DMP_H1 - DMP_H0, DMP_R_OUT, DMP_R_BORE, name='damper housing')
    st.cylinder('Y', (XH, DMP_H1 - 0.0008, HINGE_Z), 0.0008, DMP_R_OUT, name='damper end disc')
    st.tube('Y', (XH, DMP_H1 - 0.0008, HINGE_Z), -0.0165, DMP_R_PIN, DMP_R_PIN_I, name='damper stator pin')
    ctx.mirror('WNG-009-R', 'WNG-009-L', plane='XZ')
    for sy in (1, -1):                                    # notch in the core for the housing and flange (the core ends at the hinge x = XH here)
        ya, yb = sorted((sy * (DMP_YE - 0.0003), sy * (DMP_H1 + 0.0004)))
        core.cut_box((XH - DMP_R_OUT - 0.0004, ya, HINGE_Z - DMP_R_OUT - 0.0004), (XH + 0.001, yb, HINGE_Z + 0.001), name='elevon-tip damper notch')
    for sy in (1, -1):                                    # pocket for the balance horn and lead over the full elevon travel
        ya, yb = sorted((sy * (BAL_YC - BAL_W / 2 - 0.001), sy * (BAL_YC + BAL_W / 2 + 0.001)))
        core.cut_prism('Y', ya, [bal_sweep_loop()], yb - ya, name='elevon balance pocket (strip window)')
    for sy in (1, -1):                                    # servo pocket open to the upper skin (arm sweep too)
        y0, y1 = sorted((sy * SERVO_Y - 0.0225, sy * SERVO_Y + 0.0225))
        core.cut_box((0.1245, y0, SV_Z1), (0.1655, y1, 0.020), name='servo pocket')
    core.cut_box((0.0, -(BR_RO + 0.0005), -0.05), (0.056, BR_RO + 0.0005, 0.0075), name='bridge slot (open below; D-206 16 mm bridge)')
    core.cut_box((-0.010, -0.0585, 0.0055), (0.0225, 0.0585, 0.060), name='pack tray slot (open above; T-077 y +-58.5 clears the 20 mm strap, outer face 57.6, over the whole trim travel)')
    # T-109: strap channel; STRAP_YC 0.035 / STRAP_W 0.020 are electrical.py values (wing.py STRAP_W is the rib strap, not this)
    for _sy in (1, -1):
        _y0, _y1 = 0.035 - 0.010 - 0.0005, 0.035 + 0.010 + 0.0005
        core.cut_box((0.008, min(_sy * _y0, _sy * _y1), 0.0039), (0.0225, max(_sy * _y0, _sy * _y1), 0.060), name='pack strap channel (T-109: strap bottom run under the plate over the aft trim travel)')
    # T-077 p8 (D-226): the centre node CGE-006 docks from below with the cage: sleeve channel, socket-boss channel and two flange slits, all open below (the lower skin openings are
    # taped over after docking: tape not drawn); the printed bridge saddle slot (x 29.5..71, |y| <= 16.5) is gone
    core.cut_box((SPAR_X - CN_SLV_A - 0.0006, -CN_Y, -0.05), (SPAR_X + CN_SLV_A + 0.0006, CN_Y, CN_SLV_A + 0.0006), name='centre node sleeve channel (open below, T-077 p8)')
    core.cut_box((CN_SK_X0 - 0.0006, -(CN_SK_RO + 0.0005), -0.05), (SPAR_X, CN_SK_RO + 0.0005, BR_Z + CN_SK_RO + 0.0006), name='centre node socket-boss channel (open below, T-077 p8)')
    for sy_ in (1, -1):
        ya_, yb_ = sorted((sy_ * (CN_Y - 0.0002 - CN_FL_T - 0.0002), sy_ * CN_Y))
        core.cut_box((CN_FL_X[0] - 0.0005, ya_, -0.05), (CN_FL_X[1] + 0.0005, yb_, CN_FL_Z + 0.0005), name='centre node flange slit (open below, T-077 p8)')
    if P5_NODE:
        for sy_ in (1, -1):
            ya_, yb_ = sorted((sy_ * 0.0165, sy_ * (NODE_EAR_OUT[1] + 0.0003)))
            core.cut_box((NODE_X[0] - 0.0003, ya_, -0.05), (NODE_X[1] + 0.0003, yb_, NODE_Z + 0.0003), name='node plate and outer ear pocket (open below, T-077 p5)')
    for sy in (1, -1):                                    # D-199: raceway groove under the tray slot, then the open ditch under the bay cover
        ya, yb = sorted((sy * (RW_YO[0] - 0.0002), sy * (RW_YO[1] + 0.0002)))
        core.cut_box((0.0, ya, RW_ZO[0] - 0.0002), (RW_X1 + 0.0001, yb, RW_ZO[1] + 0.0002), name='phase-lead raceway groove (D-199)')
        ya, yb = sorted((sy * RW_YI[0], sy * RW_YI[1]))
        core.cut_box((RW_X1, ya, RW_ZI[0]), (DITCH_X1, yb, 0.0140), name='phase-lead ditch, open top under the bay cover (D-199)')
    core.cut_box((0.0335, 0.2705, -0.05), (0.0710, 0.3110, 0.0075), name='clamp slot R (open below; T-077 p7 to y 311 for the 21 mm ring)')
    core.cut_box((0.0335, -0.3110, -0.05), (0.0710, -0.2705, 0.0075), name='clamp slot L (open below; T-077 p7)')
    for sg in (1, -1):
        y0, y1 = sorted((sg * (YFIN - 0.0305), sg * (YFIN + 0.0305)))
        if P5_CLAMSHELL:
            y0, y1 = sorted((sg * (YFIN - CLAM_POCKET_HY - 0.0003), sg * (YFIN + CLAM_POCKET_HY + 0.0003)))
            core.cut_box((SPAR_X - CLAM_RING_R - 0.0003, y0, -0.05), (CLAM_PL_X[1] + 0.0003, y1, CLAM_PL_Z + CLAM_PL_T + 0.0003), name='clamshell pocket (open below, top 9.8 mm): plates, cradle; the pin bosses (z to 11) are cut by their own seats (T-077 p5)')
        # T-077 p8: the printed rib saddle slot is gone (the fin-node bulkheads and plates are seats in the core; the 25 mm rib bore is the rib's own seat)
        d = (STRUT_E[0] - STRUT_S[0], STRUT_E[1] - STRUT_S[1])
        L_ = math.hypot(*d)
        ux, uy = d[0] / L_, d[1] / L_
        nx, ny = -uy * 0.0050, ux * 0.0050
        p0 = (-0.012, STRUT_S[1] + (-0.012 - STRUT_S[0]) / ux * uy)
        p1 = (STRUT_E[0], STRUT_E[1])
        loop = [(p0[0] + nx, sg * (p0[1] + ny)), (p1[0] + nx, sg * (p1[1] + ny)), (p1[0] - nx, sg * (p1[1] - ny)),
                (p0[0] - nx, sg * (p0[1] - ny))]
        core.cut_prism('Z', -0.05, [loop], 0.055, name='strut slot (open below, 0.5 mm clear)')
        hw_ = CLAMP_RS * 1e-3 + 0.0015                           # T-083: 1.5 mm clear (assembly run 1 at 0.5 mm: 0.30 mm, run 2 at 1.0 mm: 0.095 mm: the clamp socket touched the skin opening at 12 mm of the B1 rise after the 3 mm cage shift turned the strut 0.55 deg). T-077 p7: the OD 12.5 clamp socket is wider than the 10 mm strut slot: socket slot 0.5 mm clear, s -28..+2 mm about the strut end, open below
        qa_, qb_ = (STRUT_E[0] - (CLAMP_SL * 1e-3 + 0.001) * ux, STRUT_E[1] - (CLAMP_SL * 1e-3 + 0.001) * uy), (STRUT_E[0] + 0.002 * ux, STRUT_E[1] + 0.002 * uy)
        nx2, ny2 = -uy * hw_, ux * hw_
        sl_ = [(qa_[0] + nx2, sg * (qa_[1] + ny2)), (qb_[0] + nx2, sg * (qb_[1] + ny2)), (qb_[0] - nx2, sg * (qb_[1] - ny2)), (qa_[0] - nx2, sg * (qa_[1] - ny2))]
        core.cut_prism('Z', -0.05, [_ccw(sl_)], 0.05 + CLAMP_RS * 1e-3 + 0.0015, name="clamp socket slot (open below, 1.5 mm clear, T-083; 0.5 mm in T-077 p7)")
    # T-070 glass skin (WNG-011) and cove strip (WNG-012), drawn inside the core outline: same openings as the core (every cut above), core and strip pockets from the skin / strip bodies
    o_, i_ = skin_loops()
    sk = ctx.part('WNG-011', rgb=(0.75, 0.85, 0.80))
    sk.prism('Y', -SKIN_Y, [o_, i_], 2 * SKIN_Y, name='glass skin shell 1 ply +-45 deg, 0.054 mm (EST)')
    stp = ctx.part('WNG-012', rgb=(0.1, 0.1, 0.1))
    stp.prism('Y', -SKIN_Y, [strip_loop()], 2 * SKIN_Y, name='cove CF strip %.0f x %.0f mm (BOM T5)' % (STRIP_W * 1e3, STRIP_TH * 1e3))
    # AM-084: no WNG-001 <- WNG-011 seat: the core is drawn inside the skin (build_wing core segments)
    ctx.seat('WNG-001', 'WNG-012', 'cove strip pocket under the skin')
    # T-077 p8 (D-226): skin plies 2..SKIN_N over the torsion bay (WNG-014-R/L) and the centre bulkheads (WNG-013-R/L)
    po_, pi_ = ply_loops()
    for s_, sg__ in (('R', 1), ('L', -1)):
        pl_ = ctx.part('WNG-014-' + s_, rgb=(0.70, 0.82, 0.76))
        y0_ = SKN2_Y[0] if sg__ > 0 else -SKN2_Y[1]
        pl_.prism('Y', y0_, [po_, pi_], SKN2_Y[1] - SKN2_Y[0], name='glass skin plies 2-%d +-45 deg, %.3f mm (EST), |y| %.0f..%.0f mm (D-226)' % (SKIN_N, (SKIN_N - 1) * SKIN_T * 1e3, SKN2_Y[0] * 1e3, SKN2_Y[1] * 1e3))
        # AM-084: no WNG-001 <- WNG-014 seat: the core is drawn inside the plies (build_wing core segments)
        ctx.seat('WNG-012', 'WNG-014-' + s_, 'cove strip under the plies', fill=False)
    bh_ = ctx.part('WNG-013-R', rgb=(0.15, 0.15, 0.15))
    bh_.prism('Y', CN_Y, [bulkhead_loop()], FNB_T, name='centre bulkhead 0.5 mm CF sheet, cell inside the plies, LE to the cove (D-226)')
    ctx.mirror('WNG-013-R', 'WNG-013-L', plane='XZ')
    for s_ in 'RL':
        ctx.seat('WNG-013-' + s_, 'WNG-002', 'spar hole 12 mm (flox)')
    guests = ['HWC-001', 'HWC-003', 'WNG-002', 'CGE-004', 'CGE-005-R', 'CGE-005-L', 'CGE-006', 'CGE-007-R', 'CGE-007-L', 'FIN-002-R', 'FIN-002-L',
              'FIN-005-R', 'FIN-005-L', 'AVN-006', 'MEC-001-R', 'MEC-001-L', 'CGE-008', 'HRN-003-R', 'HRN-003-L',
              'FIN-009-R', 'FIN-009-L', 'WNG-013-R', 'WNG-013-L']             # T-077 p8: fin-node plates, centre bulkheads
    if P5_CLAMSHELL:
        guests += ['FIN-007-R', 'FIN-007-L', 'FIN-008-R', 'FIN-008-L']
    if P5_NODE:
        guests += ['CGE-011', 'CGE-012', 'CGE-013']
    for g in guests:
        ctx.seat('WNG-001', g, 'groove / bore / pocket cut in the core for ' + g, shop=True)
        ctx.seat('WNG-011', g, 'opening in the skin for ' + g, shop=True)
        ctx.seat('WNG-012', g, 'cove strip interrupted for ' + g, shop=True)
        for s_ in 'RL':
            ctx.seat('WNG-014-' + s_, g, 'opening in the skin plies for ' + g, shop=True)


def sg_(s):
    return 1 if s == 'R' else -1


def build_fins(ctx):
    t = ctx.part('FIN-001-R', rgb=(0.1, 0.1, 0.1))
    t.tube('Z', (XFIN_T, YFIN, -FIN_H), 2 * FIN_H, FIN_OD / 2, FIN_ID / 2, name='fin tube')
    ctx.mirror('FIN-001-R', 'FIN-001-L', plane='XZ')
    r = ctx.part('FIN-002-R', rgb=(0.05, 0.15, 0.50))      # T-349 F5: BOM R15 is listed as a blue tube; shade EST
    r.tube('X', (RIB_X0, RIB_Y, 0.0), RIB_X1 - RIB_X0, RIB_OD / 2, RIB_ID / 2, name='rib tube %.0fx%.0f CF (T-077 p8, D-226), axis |y| %.0f mm' % (RIB_OD * 1e3, RIB_ID * 1e3, RIB_Y * 1e3))
    ctx.mirror('FIN-002-R', 'FIN-002-L', plane='XZ')
    b = ctx.part('FIN-003-R', rgb=(0.80, 0.80, 0.82))
    fr_, rp_ = FIN_OD / 2 + FB_GAP, RIB_ID / 2 - FB_GAP
    b.tube('Z', (XFIN_T, YFIN, -FB_HR / 2), FB_HR, fr_ + FB_TR, fr_, name='root fitting ring OD %.1f / bore %.1f x %.0f mm on the fin tube (6061, T-083b)' % (2 * (fr_ + FB_TR) * 1e3, 2 * fr_ * 1e3, FB_HR * 1e3))
    b.tube('X', (BLK_X0, RIB_Y, 0.0), RIB_X1 - BLK_X0, rp_, rp_ - FB_TP, name='root fitting plug OD %.1f / ID %.1f x %.0f mm, bonded inside the 25x23 rib end (T-083b)' % (2 * rp_ * 1e3, 2 * (rp_ - FB_TP) * 1e3, (RIB_X1 - BLK_X0) * 1e3))
    b.cylinder('X', (RIB_X1, RIB_Y, 0.0), FB_TE, FB_RD, name='root fitting end plate %.1f mm, diameter %.1f, the rib end bears on it (T-083b)' % (FB_TE * 1e3, 2 * FB_RD * 1e3))
    b.cut_cylinder('Z', (XFIN_T, YFIN, -FB_HR / 2 - 0.001), FB_HR + 0.002, fr_, name='fin tube bore %.1f mm through the ring and the plate notch' % (2 * fr_ * 1e3))
    b.cut(fk.Shape('revolve', 'rib-wall clearance annulus ahead of the rib end (the ring front clears the rib wall)', axis='X', center=(BLK_X0 - 0.001, RIB_Y, 0.0),
                   profile=[(0.0, rp_), (RIB_X1 - BLK_X0 + 0.001, rp_), (RIB_X1 - BLK_X0 + 0.001, RIB_OD / 2 + 0.00005), (0.0, RIB_OD / 2 + 0.00005)]))
    b.cut_cylinder('X', (BLK_X0 - 0.001, RIB_Y, 0.0), RIB_X1 - BLK_X0 + 0.001, rp_ - FB_TP, name='plug bore %.1f mm' % (2 * (rp_ - FB_TP) * 1e3))
    ctx.mirror('FIN-003-R', 'FIN-003-L', plane='XZ')
    f = ctx.part('FIN-004-R', rgb=(0.95, 0.95, 0.8))
    f.prism('Z', -FIN_H, [[(x_, YFIN + y_) for x_, y_ in fin_fairing_loop()]], 2 * FIN_H, name='fairing')
    ctx.mirror('FIN-004-R', 'FIN-004-L', plane='XZ')
    rf = ctx.part('FIN-006-R', rgb=(0.95, 0.95, 0.8))
    th0_ = math.asin(0.0005 / RIBF_R)
    up_ = [(RIB_Y + RIBF_R * math.cos(th0_ + (math.pi - 2 * th0_) * k / 24), RIBF_R * math.sin(th0_ + (math.pi - 2 * th0_) * k / 24)) for k in range(25)]
    rf.prism('X', RIB_X0, [_ccw(up_)], RIBF_X1 - RIB_X0, name='upper rib fairing blister, half-round R %.1f mm (T-077 p8)' % (RIBF_R * 1e3))
    rf.cut_cylinder('X', (RIB_X0 - 0.001, RIB_Y, 0.0), RIBF_X1 - RIB_X0 + 0.002, RIB_OD / 2 + 0.0002, name='rib + strap groove 12.7 mm radius (strap 4 plies, undrawn)')
    ctx.mirror('FIN-006-R', 'FIN-006-L', plane='XZ')
    lf_ = ctx.part('FIN-010-R', rgb=(0.95, 0.95, 0.8))
    lf_.prism('X', RIB_X0, [_ccw([(y_, -z_) for y_, z_ in up_])], RIBF_X1 - RIB_X0, name='lower rib fairing blister, half-round R %.1f mm (T-077 p8)' % (RIBF_R * 1e3))
    lf_.cut_cylinder('X', (RIB_X0 - 0.001, RIB_Y, 0.0), RIBF_X1 - RIB_X0 + 0.002, RIB_OD / 2 + 0.0002, name='rib + strap groove 12.7 mm radius (strap undrawn)')
    ctx.mirror('FIN-010-R', 'FIN-010-L', plane='XZ')
    # T-077 p8 (D-226 s3): fin node = two CF bulkheads either side of the rib + two in-plane plates under the skin plies
    fp_ = ctx.part('FIN-009-R', rgb=(0.12, 0.12, 0.12))
    for sd_ in 'UL':
        fp_.prism('Y', RIB_Y - FNP_HY, [plate_loop(sd_)], 2 * FNP_HY, name='fin-node in-plane plate %s, 0.5 mm CF, x %.0f..%.0f, 40 mm wide, bent to the airfoil, notched by the rib (D-226)' % ('upper' if sd_ == 'U' else 'lower', FNP_X[0] * 1e3, FNP_X[1] * 1e3))
    ctx.mirror('FIN-009-R', 'FIN-009-L', plane='XZ')
    sdl = ctx.part('FIN-005-R', rgb=(0.15, 0.15, 0.15))
    if False:                                  # T-077 p8: the D-221 clamshell and the part-4 saddle are withdrawn (D-226)
        sdl.tube('Y', (SPAR_X, YFIN - 0.030, 0.0), 0.060, SPAR_OD / 2 + CLAM_WALL, SPAR_OD / 2, name='cradle spar ring, wall 2.0 mm (T-077 p5, D-221)')
        sdl.box((CLAM_X0, YFIN - CLAM_H, -CLAM_H), (CLAM_X1, YFIN + CLAM_H, CLAM_H), name='cradle rib socket 18 x 18 mm, 40 mm engagement of the rib (D-221)')
        for xp_ in CLAM_PX:
            for sz_ in (1, -1):
                z0_, z1_ = sorted((sz_ * (CLAM_H - 0.001), sz_ * CLAM_BZ))
                sdl.cylinder('Z', (xp_, YFIN, z0_), z1_ - z0_, CLAM_BR, name='pin boss, 4 mm wall at the pin (T-071b B.2 fix)')
    blf_ = bulkhead_loop(FNB_X1)
    for y0_, nm_ in ((RIB_Y - RIB_OD / 2 - FNB_GAP - FNB_T, 'inner'), (RIB_Y + RIB_OD / 2 + FNB_GAP, 'outer')):
        sdl.prism('Y', y0_, [blf_], FNB_T, name='fin-node bulkhead %s, 0.5 mm CF sheet, cell inside the plies from the LE to x %.0f (D-226)' % (nm_, FNB_X1 * 1e3))
    ctx.mirror('FIN-005-R', 'FIN-005-L', plane='XZ')
    if P5_CLAMSHELL:
        pp = ctx.part('FIN-007-R', rgb=(0.1, 0.1, 0.1))
        for z0_, nm_ in ((CLAM_PL_Z, 'upper'), (-CLAM_PL_Z - CLAM_PL_T, 'lower')):
            pp.prism('Z', z0_, [[(CLAM_PL_X[0], YFIN - CLAM_PL_HY), (CLAM_PL_X[1], YFIN - CLAM_PL_HY), (CLAM_PL_X[1], YFIN + CLAM_PL_HY), (CLAM_PL_X[0], YFIN + CLAM_PL_HY)]], CLAM_PL_T,
                     name='clamshell CF plate %s, 0.5 mm, 41.5 x 24 mm (T-077 p6: the socket face x 66.5..108, y +-12; p5 50 x 64, record 50 x 75; waterjet; corner radii -)' % nm_)
        ctx.mirror('FIN-007-R', 'FIN-007-L', plane='XZ')
        pn = ctx.part('FIN-008-R', rgb=(0.1, 0.1, 0.1))
        for xp_ in CLAM_PX:
            pn.cylinder('Z', (xp_, YFIN, -CLAM_BZ), CLAM_PIN_L, CLAM_PD / 2, name='clamshell pin 3 mm carbon rod')
        ctx.mirror('FIN-008-R', 'FIN-008-L', plane='XZ')
    for s in 'RL':
        for g, note in (('FIN-001-' + s, 'tube slot'), ('FIN-003-' + s, 'block notch')):
            ctx.seat('FIN-004-' + s, g, 'fairing ' + note)
        ctx.components['FIN-004-' + s].cut_cylinder('X', (XH, sg_(s) * RIB_Y, 0.0), XFIN_T - XH, RIB_OD / 2 + 0.0015, name='rib groove (1.5 mm clearance round the 25 mm rib: the fairing slides in 40 mm from outboard across the rib axis, 0.5 mm swept 0.65 mm into the rib, assembly gate T-077 p8 run 1; it splits the 3 mm fairing into an upper and a lower piece)')
        ctx.seat('FIN-003-' + s, 'FIN-001-' + s, 'block bore on the tube')
        ctx.seat('FIN-003-' + s, 'FIN-002-' + s, 'block rib socket')
        ctx.seat('FIN-005-' + s, 'WNG-002', 'spar holes 12 mm in both bulkheads (flox)')
        ctx.seat('FIN-005-' + s, 'FIN-009-' + s, 'bulkhead tops / bottoms trimmed under the in-plane plates')
        ctx.seat('FIN-009-' + s, 'FIN-002-' + s, 'plate notch round the rib (flox)')
        ctx.seat('FIN-010-' + s, 'WNG-011', 'lower blister trimmed to the skin outer surface (sits on it; AM-084: was trimmed to the core, which is now drawn inside the skin)')
        if P5_CLAMSHELL:
            ctx.seat('FIN-005-' + s, 'FIN-008-' + s, 'pin holes in the cradle bosses and walls')
            ctx.seat('FIN-002-' + s, 'FIN-008-' + s, 'pin cross holes in the rib walls')
            ctx.seat('FIN-007-' + s, 'FIN-005-' + s, 'plates cut round the cradle bosses')
            ctx.seat('FIN-007-' + s, 'FIN-008-' + s, 'pin holes in the plates')
        ctx.seat('FIN-006-' + s, 'WNG-011', 'blister trimmed to the skin outer surface (sits on it; AM-084: was trimmed to the core)')
    for st in ST:
        ctx.seat('FIN-004-' + ('R' if ST[st][0] > 0 else 'L'), 'GER-001-' + st, 'fairing notch for the shoe')


def _tube_cyl(axis, c, a0, a1, r):
    """Solid cylinder along `axis` from a0 to a1 (that coordinate) about the line through c (the other two coordinates)."""
    k = 'XYZ'.index(axis)
    cc = list(c)
    cc[k] = a0
    return fk.Shape('revolve', None, axis=axis, center=tuple(cc), profile=[(0.0, 0.0), (a1 - a0, 0.0), (a1 - a0, r), (0.0, r)])


CLAMP_FIL = 4.0                             # T-077 p7 (D-225): R 4.0 so that the junction annulus (socket OD 12.5 + 2 x 4.0 = 20.5 mm, bore 8) passes x2.23 (RF 1.01, interlayer 9.5, Kt 2.0 EST; R 2.0 on the OD 9 socket: 0.84 RB). Was T-077 p5 (R4) 2.0: junction fillet radius mm (the brief asks for >= 1.5; OCC makes 2.0 on the socket-to-ring edges once the socket end is buried in the ring wall; at 1.5 / 1.0 it also works, the probe is in T077_cad.md part 5)
CLAMP_Y = (289.5, 310.5)                    # T-077 p7: ring 21 mm on the spar (R4 ring bond D12 x 21: RF 2.31 RB, 1.04 at x2.23; p5 292..308 = 16 mm: 0.79), centred on the plug WNG-004 at y 300
CLAMP_RR = 10.5                             # T-077 p7: ring OD 21 (wall 4.5; p5 OD 17) so the R 4.0 fillet base (OD 20.5) lands on the ring; the part-4 saddle rings at the same x are R 10.5 (inside the airfoil)
CLAMP_RS, CLAMP_SL = 6.25, 27.0            # T-077 p7: socket OD 12.5 / bore 8 (wall axial RF 2.45 RB, 1.10 at x2.23), strut bond 27 mm (D8 x 27: 2.29 RB, 1.03); p5 OD 9 / bore 6, 25 mm


def clamp_params():
    """R4 strut clamp (right) as occ_bodies params, mm: ring OD 17 x 16 mm (y 292..308) on the spar, socket cylinder OD 9 along the strut axis from 25 mm behind the strut end to 14 mm past it (the end disc is buried in the ring wall)."""
    d = (STRUT_E[0] - STRUT_S[0], STRUT_E[1] - STRUT_S[1])
    L = math.hypot(*d)
    return dict(kind='strut_clamp', sx=SPAR_X * 1e3, y0=CLAMP_Y[0], y1=CLAMP_Y[1], RR=CLAMP_RR, ex=STRUT_E[0] * 1e3, ey=STRUT_E[1] * 1e3, ux=d[0] / L, uy=d[1] / L, RS=CLAMP_RS, SL=CLAMP_SL, SE=14.0, FIL=CLAMP_FIL)


def build_cage(ctx):
    hub = ctx.part('CGE-001', rgb=(0.9, 0.9, 0.9))
    # D-207: the outer body (centre block with its 3 mm edge radii + both sleeves + the 2.0 / 1.5 mm junction fillets) is ONE mesh body from the OpenCASCADE geometry of fea_hub.staged_fillet
    # (amodel/hub_body.py, cached in hub_body_cache.npz): the fusionkit prism / loft kinds cannot fillet. Every bore, pin hole, lead exit and the bridge bore are still cut below.
    r_ = hub_outer()
    hub.mesh(r_['verts'], r_['tris'], name='hub outer body, machined 6061: centre block %.1f x %.0f x %.0f mm on the bridge axis to the tray face, 3 mm edge radii, two octagonal sleeves (%.0f mm across flats) over s +-%.0f mm, junction radii %.1f / %.1f mm (OpenCASCADE; D-220, D-221 s7.1, D-222 P2)' % ((BLK_X[1] - BLK_X[0]) * 1e3, 2e3 * CB, 2e3 * CB, 2e3 * SLV_R, SLV_L * 1e3, HUB_FIL, HUB_FIL_A))
    hub.box(HUB_PAD[0], HUB_PAD[1], name='hub tray pad flange (D-208: inboard of the raceway notches, |y| <= 13.6)')
    for sy_ in (1, -1):                          # D-199: the raceway notches also clear the hub body beside the flange (the UR / UL conduits pass here)
        ya_, yb_ = sorted((sy_ * PADN_Y[0], sy_ * PADN_Y[1]))
        hub.cut_box((PADN_X[0], ya_, PADN_Z[0]), (PADN_X[1], yb_, PADN_Z[1]), name='raceway notch beside the tray pad flange (D-199)')
    # bridge bore: 12 mm from x = HUB_x + 15 mm to the aft face, 45 deg conical corner at the floor (matches the chamfered bridge end); explicit cut, not a seat (a seat would fill the chamfer)
    hub.cut(fk.Shape('revolve', 'bridge bore 16 mm, 30 mm long to the collar mouth (D-220), floor corner a 0.8 mm x 45 deg cone matching the bridge chamfer (D-207)', axis='X', center=(BORE_X0, 0.0, BR_Z),
                     profile=[(0.0, 0.0), (0.0, BR_RO - BR_CHAMFER), (BR_CHAMFER, BR_RO)]
                     + [(HUB[0] + COL_X1 - BORE_X0 - BORE_MO_R, BR_RO)]
                     + [(HUB[0] + COL_X1 - BORE_X0 - BORE_MO_R + BORE_MO_R * math.cos(math.radians(a_)), BR_RO + BORE_MO_R + BORE_MO_R * math.sin(math.radians(a_))) for a_ in (-75, -60, -45, -30, -15, 0)]
                     + [(HUB[0] + COL_X1 - BORE_X0 + 0.001, BR_RO + BORE_MO_R), (HUB[0] + COL_X1 - BORE_X0 + 0.001, 0.0)]), None, 'bridge bore D-202')
    tubes = {}
    for T in 'AB':
        tube = ctx.part('CGE-002-' + T, at=(TUBE_X[T], 0.0, 0.0), rotate=('X', TUBE_PHI[T]), rgb=(0.1, 0.1, 0.1))
        tube.tube('Y', (0.0, -TUBE_HL, 0.0), 2 * TUBE_HL, TUBE_RO, TUBE_RI, name='arm tube (one continuous tube, motor cup to motor cup)')
        tubes[T] = tube
    for st in ST:
        T, sg, sig = TUBE_OF[st], STN_S[st], SIG[st]
        tube = tubes[T]
        hs = sg * HOLE_S
        z0, z1 = sorted((sig * 0.0035, sig * 0.0075))
        tube.cut(_tube_cyl('Z', (0.0, hs, 0.0), z0, z1, HOLE_R), None, 'phase-lead exit hole 4.8 mm through the tube wall (D-202)')
        db = ctx.part('CGE-009-' + st, at=(TUBE_X[T], 0.0, 0.0), rotate=('X', TUBE_PHI[T]), rgb=(0.15, 0.15, 0.15))
        ys0 = DBL_S0 if sg > 0 else -DBL_S1
        db.revolve('Y', (0.0, ys0, 0.0), dbl_profile(sg), name='doubler 12x10 CF tube, s %.0f..%.0f mm, outer end tapered over %.0f mm (D-222 P1: staggered %.0f mm past the sleeve end)' % (DBL_S0 * 1e3, DBL_S1 * 1e3, DBL_TAPER * 1e3, DBL_STAG * 1e3))
        z0, z1 = sorted((sig * 0.0040, sig * 0.0075))       # D-272: starts 1.1 mm inside the 5.1 mm doubler bore (from 5.0: with the 10 mm arm the flat hole floor left a doubler sliver across the hole at |x| > 1.0, which clipped the phase strands by 0.4-0.5 mm; same rule as the tube 3.5 and the sleeve T-099 F-2b)
        db.cut(_tube_cyl('Z', (0.0, hs, 0.0), z0, z1, HOLE_R), None, 'phase-lead exit hole 4.8 mm through the doubler (D-202)')
        z0, z1 = sorted((sig * 0.0050, sig * 0.0095))       # D-272: 1.0 mm inside the 6.0 mm bore radius of the 12 mm doubler (was 0.0060 for the 7.0 mm bore: a flat floor at the bore radius left a hub sickle that clipped E-HRN-02..05 by 0.65 mm in collide_glb_a). T-099 F-2b (D-247): the hole starts 1.0 mm inside the 7.0 mm bore radius (was 6.9 mm: a flat hole floor 0.1 mm inside a curved bore left a sickle of hub, 0.3-0.4 mm thick at the hole edges, across the lead)
        ctx.components['CGE-001'].cut(_tube_cyl('Z', (0.0, hs, 0.0), z0, z1, HOLE_R), tube.matrix(), 'phase-lead exit hole 4.8 mm through the sleeve (D-202)')
        hz0 = sig * (SLV_R - HOLE_CH) if sig > 0 else -(SLV_R + 0.001)       # D-221 s7.1.5: 0.5 mm x 45 deg chamfer on the exit where it meets the flat
        hprof = ([(0.0, 0.0), (0.0, HOLE_R), (HOLE_CH, HOLE_R + HOLE_CH), (HOLE_CH + 0.001, HOLE_R + HOLE_CH), (HOLE_CH + 0.001, 0.0)] if sig > 0 else
                 [(0.0, 0.0), (0.0, HOLE_R + HOLE_CH), (0.001, HOLE_R + HOLE_CH), (0.001 + HOLE_CH, HOLE_R), (0.001 + HOLE_CH, 0.0)])
        ctx.components['CGE-001'].cut(fk.Shape('revolve', 'phase-lead exit chamfer 0.5 x 45 deg (T-080 s7.1.5; grommet not drawn: bundle 3.9 mm in a 4.8 mm hole leaves no room)', axis='Z', center=(0.0, hs, hz0), profile=hprof), tube.matrix(), 'exit chamfer')
        mz0 = (SLV_L - MOUTH_CH) if sg > 0 else -(SLV_L + 0.001)             # D-222 P1: internal chamfer at the sleeve mouth (the epoxy fillet that goes with it is an adhesive bead, not drawn)
        mprof = ([(0.0, 0.0), (0.0, DBL_RO), (MOUTH_CH, DBL_RO + MOUTH_CH), (MOUTH_CH + 0.001, DBL_RO + MOUTH_CH), (MOUTH_CH + 0.001, 0.0)] if sg > 0 else
                 [(0.0, 0.0), (0.0, DBL_RO + MOUTH_CH), (0.001, DBL_RO + MOUTH_CH), (0.001 + MOUTH_CH, DBL_RO), (0.001 + MOUTH_CH, 0.0)])
        ctx.components['CGE-001'].cut(fk.Shape('revolve', 'sleeve mouth internal chamfer 0.5 x 45 deg (D-222 P1)', axis='Y', center=(0.0, mz0, 0.0), profile=mprof), tube.matrix(), 'mouth chamfer')
        cup = ctx.part('CGE-003-' + st, at=station(st), rotate=mrot(st), rgb=(0.9, 0.9, 0.9))
        cup.prism('X', -0.012, [_rrect_part(CUP_WEB_Y0, 0.00355, 0.0165, CUP_R_WEB, True, False)], 0.012 + CUP_WEB_X, name='cup plate web 4.2 mm over the sleeve side y -25..+3.5 (D-272: to the sleeve mouth; T-077 p6: reaches the sleeve crest at -7.9 with 0.1 mm overlap; T-077 p6 4.2 mm; p5 3.5 mm)')
        cup.prism('X', -0.012, [_rrect_part(0.0035, CUP_Y1, 0.0165, CUP_R, False, True)], 0.005, name='cup plate cantilever 5.0 mm over +y 3.5..22.5 (T-073 R3fix: the strike S2 row; T-083: +6 mm for the X2216 lead hole at y 18)')
        cup.tube('Y', (0.0, -0.025, 0.0), 0.0285, CUP_RO, ARM_OD / 2 + 0.0001, name='cup arm sleeve OD 15.8 mm, wall 2.8 mm (T-115: bore 10.2 mm, 0.1 mm epoxy gap round the 10 mm arm; wall was 1.8 round the 12 mm arm; D-198: no coincident cylinder faces)')
        # T-083: the MN2212 screw-head pocket bosses are gone (no motor screws behind the plate)
        f_up, f_dn, f_ch, f_zc = cup_fillet_loops(xf=CUP_WEB_X, ro=CUP_RO)
        f_ch = cup_chord_loop(xf=-0.007)
        f_zc = math.sqrt(CUP_RO ** 2 - 0.007 ** 2)
        cup.prism('Y', CUP_WEB_Y0, [f_up], 0.0035 - CUP_WEB_Y0, name='cup fillet 2 mm, sleeve to plate along the arm (+z side, D-210, D-272)')
        cup.prism('Y', CUP_WEB_Y0, [f_dn], 0.0035 - CUP_WEB_Y0, name='cup fillet 2 mm, sleeve to plate along the arm (-z side, D-210, D-272)')
        cup.prism('Z', -f_zc, [f_ch], 2 * f_zc, name='cup fillet 2 mm where the sleeve end meets the plate (D-210, D-272)')
        w_loop, w_zc = cup_web_loop()
        cup.prism('Y', 0.0035 - 0.00005, [w_loop], CUP_COL_Y1 + 0.0008 - 0.0035 + 0.00005, name='collar-to-plate web with 2 mm fillets (D-272; D-210: the collar only touched the plate along a line; T-083: to the longer collar)')
        cup.prism('Z', -w_zc, [cup_chord_loop(ys=CUP_COL_Y1 + 0.0008)], 2 * w_zc, name='cup fillet 2 mm where the web and collar cap end on the plate (D-210, D-272)')
        for k_ in range(4):                          # T-083: X-mount bolt holes, r 17 on the diagonals (M3 clearance 3.4 mm, ISO 273 medium)
            a_ = math.radians(45.0 + 90 * k_)
            cup.cut_cylinder('X', (-0.0126, 0.017 * math.cos(a_), 0.017 * math.sin(a_)), 0.0060, 0.0017, name='X-mount bolt hole M3 clearance 3.4 mm (T-083)')
        # D-198: phase-lead conduit. Lead hole through the plate and sleeve wall into a collar bore (the 4 mm bend stays inside), the lead
        # then runs inside the arm bore. The old open slot at z 10.5..17.5 (leads outside the arm) is dropped.
        cup.tube('Y', (0.0, 0.0035, 0.0), CUP_COL_Y1 - 0.0035, CUP_COL_RO, ARM_OD / 2 + 0.0001, name='lead collar (D-198, 1.9 mm wall since T-115; D-272 O3 1.0 mm trial reverted: bore 10.2 for the 10 mm arm; T-083: to y 20.5 for the lead hole at y 18)')
        cup.cylinder('Y', (0.0, CUP_COL_Y1, 0.0), 0.0008, CUP_COL_RO, name='lead collar end cap (D-198, 0.8 mm)')
        cup.loft('Y', cup_step_loft_sections(), name='sleeve-to-collar transition 1.5 mm (D-272 review M1)')
        cup.revolve('Y', (0.0, 0.0035, 0.0), cup_step_cone_profile(), name='sleeve-to-collar cone 1.5 mm, r 7.9 -> 7.0 (D-272 review M1)')
        cup.cut_cylinder('X', (-0.0128, PH_Y, 0.0), 0.0085, PH_HOLE_R, name='phase-lead hole 4.8 mm (D-198)')
        ctx.seat('CGE-003-' + st, 'CGE-002-' + T, 'arm tube end in the cup sleeve')
        ctx.seat('CGE-001', 'CGE-009-' + st, 'doubler bore in the sleeve (%.0f mm over s %.0f..%.0f)' % (2e3 * DBL_RO, DBL_S0 * 1e3, SLV_L * 1e3))
        c_, s_ = math.cos(math.radians(TUBE_PHI[T])), math.sin(math.radians(TUBE_PHI[T]))
        pn = ctx.part('CGE-010-' + st, at=(PIN_X0[st], sg * PIN_S * c_, sg * PIN_S * s_), rgb=(0.1, 0.1, 0.1))
        pn.cylinder('X', (0.0, 0.0, 0.0), PIN_L[st], PIN_D / 2, name='pin 3 mm carbon rod')
        if T == 'B':      # access hole from the block front face to the pin (see PIN_X0)
            ctx.components['CGE-001'].cut(_tube_cyl('X', (0.0, sg * PIN_S * c_, sg * PIN_S * s_), HUB[0] + BLK_X[0] - 0.0015, PIN_X0[st], PIN_D / 2), None, 'pin access hole 3.0 mm from the block front face (D-202 CAD note)')
        ctx.seat('CGE-001', 'CGE-010-' + st, 'pin hole 3.0 mm in the sleeve walls')
        ctx.seat('CGE-002-' + T, 'CGE-010-' + st, 'pin hole 3.0 mm through the tube')
    for T in 'AB':
        ctx.seat('CGE-001', 'CGE-002-' + T, 'tube bore through the sleeves and the block')
    pc = ctx.part('CGE-010-C', at=(PINC_X0, 0.0, 0.0), rgb=(0.1, 0.1, 0.1))
    pc.cylinder('X', (0.0, 0.0, 0.0), HUB[0] + BLK_X[1] - PINC_X0, PIN_D / 2, name='crossing pin 3 mm carbon rod')
    ctx.seat('CGE-001', 'CGE-010-C', 'crossing pin hole 3.0 mm through the block')
    ctx.seat('CGE-008', 'CGE-001', 'tray plate and root pad notched for the hub collar (T-071b C6: 24 mm notch, collar top flush with the plate top)')
    for T in 'AB':
        ctx.seat('CGE-002-' + T, 'CGE-010-C', 'crossing pin hole 3.0 mm through the tube')
    br = ctx.part('CGE-004', rgb=(0.1, 0.1, 0.1))
    L_br = BR_X1 - BR_X0
    br.revolve('X', (BR_X0, 0.0, BR_Z), [(0.0, BR_RI), (L_br, BR_RI), (L_br, BR_RO), (BR_CHAMFER, BR_RO), (0.0, BR_RI + 0.0002)], name='bridge tube 16x14, 0.8 mm x 45 deg chamfer on the forward end (D-202, D-206)')
    d = (STRUT_E[0] - STRUT_S[0], STRUT_E[1] - STRUT_S[1])
    L = math.hypot(*d)
    ang = math.degrees(math.atan2(d[1], d[0]))
    for s, sg in (('R', 1), ('L', -1)):
        st_ = ctx.part('CGE-005-' + s, at=(STRUT_S[0], sg * STRUT_S[1], 0.0), rotate=('Z', sg * ang), rgb=(0.1, 0.1, 0.1))
        st_.tube('X', (0.0, 0.0, 0.0), L, STRUT_OD / 2, STRUT_ID / 2, name='strut tube')
        ctx.seat('CGE-001', 'CGE-005-' + s, 'strut socket in the hub')
        secs_, Rs_ = hub_strut_boss(sg)
        ctx.components['CGE-001'].loft('Z', secs_, name='hub strut socket boss')
        ctx.components['CGE-001'].prism('Z', -HUB_W / 2, [hub_strut_web(sg)], HUB_W, name='hub strut web')
        ctx.components['CGE-001'].cut(fk.Shape('revolve', 'strut socket bore (6 mm)', axis='X', center=(0.0, 0.0, 0.0),
                                               profile=[(0.0, 0.0), (HUB_STRUT_S[1] + 0.002, 0.0), (HUB_STRUT_S[1] + 0.002, STRUT_OD / 2), (0.0, STRUT_OD / 2)]), st_.matrix(), 'strut socket bore')
        ctx.components['WNG-001'].cut(fk.Shape('revolve', 'strut groove (0.5 mm per side clearance)', axis='X', center=(0.0, 0.0, 0.0),
                                               profile=[(0.0, 0.0), (L + 0.002, 0.0), (L + 0.002, STRUT_OD / 2 + 0.0005),
                                                        (0.0, STRUT_OD / 2 + 0.0005)]), st_.matrix(), 'strut groove, bonded slip fit clearance EST')
        ctx.seat('CGE-007-' + s, 'CGE-005-' + s, 'strut socket in the clamp')
        ctx.seat('CGE-007-' + s, 'WNG-002', 'clamp bore on the spar')
    # T-077 p8 (D-226 s3): centre node, ONE machined 6061-T6 part (replaces the printed bridge saddle; the audit's T-fitting, 6061 tube and flanges would have needed bonded
    # metal-to-metal torque joints of 78 mm / 53 mm length on the 5/8 in tube, which do not fit: T077_cad.md P8.3)
    sd = ctx.part('CGE-006', rgb=(0.80, 0.80, 0.82))
    ye_ = CN_Y - 0.0002
    sd.prism('Y', -ye_, [octagon_loop(CN_SLV_A, SPAR_X, 0.0)], 2 * ye_, name='octagonal sleeve, apothem %.1f mm, |y| <= %.1f mm (6061-T6, D-226)' % (CN_SLV_A * 1e3, ye_ * 1e3))
    for sy_ in (1, -1):
        y0_ = ye_ - CN_FL_T if sy_ > 0 else -ye_
        sd.prism('Y', y0_, [flange_loop()], CN_FL_T, name='end flange %.1f mm, x %.0f..%.0f, |z| <= %.0f, inside the skin (bonded on the centre bulkhead)' % (CN_FL_T * 1e3, CN_FL_X[0] * 1e3, CN_FL_X[1] * 1e3, CN_FL_Z * 1e3))
    sd.cylinder('X', (CN_SK_X0, 0.0, BR_Z), SPAR_X - CN_SK_X0, CN_SK_RO, name='bridge socket boss OD %.1f, mouth x %.1f' % (2 * CN_SK_RO * 1e3, CN_SK_X0 * 1e3))
    sd.cut_cylinder('Y', (SPAR_X, -CN_Y, 0.0), 2 * CN_Y, CN_BORE / 2, name='spar bore %.1f mm (0.15 mm slip fit, not bonded)' % (CN_BORE * 1e3))
    ctx.seat('CGE-006', 'CGE-004', 'bridge socket 16 mm, x %.1f..%.1f (bonded)' % (CN_SK_X0 * 1e3, BR_X1 * 1e3))
    cl = ctx.part('CGE-007-R', rgb=(0.9, 0.9, 0.9))
    from . import occ_bodies
    cb_ = occ_bodies.body_mesh('strut_clamp_R', clamp_params())
    cl.mesh(cb_['verts'], cb_['tris'], name='strut clamp R4 (T-073, T-077 p5, p7 resize): ring OD %.0f mm (wall %.1f) x %.0f mm on the spar, tubular socket OD %.1f mm x %.0f mm bond length along the strut axis (wall %.2f round the 8 mm strut), the socket runs into the ring wall, junction fillet R %.1f mm (OpenCASCADE mesh body); the T-073 two 2 x 2.5 x 9 mm junction strips are replaced by the fused socket-to-ring section (my geometry: the strip footprint is an EST)' % (2 * CLAMP_RR, CLAMP_RR - 6.0, CLAMP_Y[1] - CLAMP_Y[0], 2 * CLAMP_RS, CLAMP_SL, CLAMP_RS - STRUT_OD * 500, CLAMP_FIL))
    cl.cut_box((SPAR_X - 0.0065, 0.2780, 0.0), (SPAR_X + 0.0065, CLAMP_Y[1] * 1e-3 + 0.0005, 0.012), name='clip slot (T-077 p7: from y 278 so that it also opens the OD 12.5 socket where it passes the spar footprint, to the 21 mm ring end; p5 280..309)')
    ctx.mirror('CGE-007-R', 'CGE-007-L', plane='XZ')
    tr = ctx.part('CGE-008', rgb=(0.9, 0.9, 0.9))
    for lo_, hi_, nm_ in TRAY_ADD:
        tr.box(lo_, hi_, name=nm_)
    for lo_, hi_, nm_ in TRAY_CUT:
        tr.cut_box(lo_, hi_, name=nm_)
