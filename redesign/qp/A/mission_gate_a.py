"""Concept A mission and mass-gate arithmetic (D-183 props/pack, D-184 arm x1.2, D-189 cant 17 deg, D-190 gate 1.47 kg).  Reproduce: python -I mission_gate_a.py  (stdlib; prints; writes nothing)
Inputs are SIZING-A.md / BOARD.md numbers (cited in the dict); EST where marked."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prop_a as pa   # APC 9x4.5MR model, CANT 17 deg (prop_a.py), derate 0.93
G, RHO = 9.807, 1.20
import planform_a as pf                                                    # D-278 (T-143c): span and DRAWN planform from the CAD (common.B, common.wing_area_drawn())
S, CLMAX, CD0, E = pf.S, 0.75, 0.0356, 0.8                                # S: was the typed 0.22 (SIZING-A s2, the B x C rectangle; the drawn 0.90 m wing was 0.2034 m2)
AR = pf.B**2/S
VS = math.sqrt(2*1.226*G/(RHO*S*CLMAX))                               # at 1.226 kg sized mass (SIZING-A)
def vs(m): return math.sqrt(2*m*G/(RHO*S*CLMAX))
print("Stall (CLmax 0.75 EST):", {m: round(vs(m), 2) for m in (1.226, 1.37, 1.45, 1.50)})
print("1.3 Vs at 1.50 kg:", round(1.3*vs(1.50), 2), " 1.45 Vs:", round(1.45*vs(1.5), 2))

def aero(V, m=1.37):
    q = 0.5*RHO*V*V; CL = m*G/(q*S); CD = CD0 + CL*CL/(math.pi*AR*E); D = q*S*CD
    return CL, CD, CL/CD, D, D*V
for V in (15.0, 16.0, 17.0):
    CL, CD, LD, D, Pa = aero(V); print(f"V {V}: CL {CL:.3f} L/D {LD:.2f} drag {D:.2f} N aero {Pa:.1f} W elec {Pa/(0.26*0.76):.0f} W (eta_p 0.26 x 0.76 EST)")

V = 17.0
R = V*V/(G*math.tan(math.radians(30)))
LEG_REF, LEG = 300.0, 150.0          # QP-4 (BOARD s3): requirement time defined on the 300 m reference lap; flown leg 150 m
lap_ref = 2*LEG_REF + 2*math.pi*R; tl_ref = lap_ref/V
lap = 2*LEG + 2*math.pi*R; tl = lap/V
settle, laps2, goaround, runin = 15.0, 2*tl_ref, tl_ref, 0.5*tl_ref
cruise_s = settle + laps2 + goaround + runin
print(f"R {R:.1f} m; reference lap (300 m leg) {lap_ref:.1f} m = {tl_ref:.2f} s; cruise requirement {cruise_s:.1f} s = {cruise_s/60:.2f} min")
print(f"flown: leg {LEG:.0f} m, lap {lap:.1f} m = {tl:.2f} s, {(cruise_s-settle)/tl:.1f} laps of cruise after the {settle:.0f} s settle; racetrack far point {LEG/2+R:.0f} m; any-direction bound after BATT_LOW L/2 + 51 + 94 = {LEG/2+R+94:.0f} m vs fence 250 - 10 = 240 m (margin {240-(LEG/2+R+94):.0f} m)")
# ---- mass roll-up (basic g, maturity, growth by ASM-A3-MGA: EST 20, CALC 10, DATASHEET 5, CAD 5, WEIGHED 1, pack 0) ----
items = [("wing: foam core + 12x10 spar + 2 elevons (6.7 g each) + 2 balances 32.2 g + 4 lens caps + 2 hinge dampers (CAD 2026-11-15, D-193/D-194; S5010 section; 2026-11-19 re-roll: WNG group 216.1 g after D-205 lead 12.8 g)", 216.1, "EST", .20),
         ("2 fins + 4 landing feet (CAD: fins 108.2 incl. rib fairings, D-200 rib at drawn length + feet 8.4, EST)", 116.6, "EST", .20),
         ("4 x SunnySky X2216 V3 880KV with 100 mm leads (67.5 g, SunnySky page 2026-11-21; T-083) + 4 SunnySky X-mounts with M3 hardware (9.2 g CALC/EST each)", 4*67.5 + 4*9.2, "DATASHEET", .05), ("4 x APC 9x4.5MR/MRP (11.06 g each, RMRC page; CAD 44.24)", 44.24, "DATASHEET", .05),
         ("4 x SunnySky prop adapter + washer 3.6 g + 4 x M5 nyloc 1.4 g (CALC; T-083)", 20.0, "CALC", .10),
         ("ESC 4-in-1 board + leads/caps (page; leads EST; CAD PRP-003 20.0)", 20.0, "EST", .20), ("1 x Tattu 2300 (listing 270 g)", 270, "pack", 0.0), ("pack strap PWR-002 20 mm buckle strap 5.5 g (V, STRIX listing) + anti-slip pad PWR-003 3.5 g (EST), D-199", 9.0, "EST", .20),
         ("FC stack + GPS + RX + airspeed + plate + bay cover 9.6 g + wiring harness (2026-11-19 re-roll from the CAD part table: AVN 62.5 + HRN 37.96 + FC screws and nuts 3.38; D-202: raceways + 4 hub conduits 7.8 g, phase extensions 10.3 g on the D-202 route (tube exit hole, chimney, aft run, drop); D-199 / D-198: bottom-up harness)", 103.84, "EST", .20), ("2 x ES3054HV 20.5 g + linkage (CAD mechanisms MEC 47.06 + servo-arm screws 0.64; D-212 rev 3: printed horn MEC-004 0.95 g and keeper MEC-008 0.08 g per side)", 47.70, "DATASHEET", .05),
         ("motor cage incl. tray (D-202: two continuous 12x10 arm tubes 61.2 g, hub 19.0 g, 4 doublers 5.6 g, 5 pins 1.0 g, bridge 6.3 g, 4 cups 4.3 g each; 2026-11-19 re-roll: CGE group 131.04 g from the CAD part table after D-205..D-207: hub 18.0, tubes 61.2, bridge 8.1, tray 3.8, struts + clamps + saddle 18.0)", 131.04, "EST", .20), ("hardware, tape (HRD-001 CAD lump 25.98 g; was 26.08)", 25.98, "EST", .20)]
base = sum(i[1] for i in items); gr = sum(i[1]*i[3] for i in items); OVER = 0.032*1500
PRED = base+gr+OVER; M = PRED/1000
print(f"basic {base} g; growth {gr:.1f} g; predicted {base+gr:.1f} g; overrun {OVER:.0f} g; predicted+overrun {PRED:.0f} g; headroom to the 1.47 kg gate {1470-PRED:.0f} g (to the old 1.50 kg: {1500-PRED:.0f} g), to 1440 {1440-PRED:.0f} g")
# ---- stall ----
print("Stall (CLmax 0.75 EST):", {m: round(vs(m), 2) for m in (1.226, round(M,3), 1.44, 1.50)})
print(f"1.3 Vs at 1.50 kg: {1.3*vs(1.50):.2f} (cruise 17 is {100*(17/(1.3*vs(1.5))-1):.1f} % over); at {M:.3f} kg: {1.3*vs(M):.2f}")
# ---- thrust-to-weight (prop_a model, x0.93 derate, hot x0.97 on sag; uncapped and 0.90 spin cap) ----
th = {}
for tag, vr in (("fresh", 16.8), ("sag", 3.73*4)):
    for duty in (1.0, 0.90):
        n, i, t_, pw, vb = pa.full(vr, duty); hot = 0.97 if tag == "sag" else 1.0
        th[(tag, duty)] = 4*t_/9.807*1000*hot*pa.DER*math.cos(math.radians(pa.CANT))   # total vertical gf
for m in (round(M,3), 1.44, 1.455, 1.46, 1.47, 1.50):
    r = {k: v/(m*1000) for k, v in th.items()}
    print(f"m {m}: T/W fresh {r[('fresh',1.0)]:.2f} (cap {r[('fresh',0.9)]:.2f}); sag {r[('sag',1.0)]:.2f} (cap {r[('sag',0.9)]:.2f})")
    for tag, k in (("uncapped sag", ("sag",1.0)), ("0.90-capped sag", ("sag",0.9))):
        lo, hi = 1.33, 0.80*r[k]; print(f"   window {tag}: {lo}-{hi:.3f} W, +-{100*(hi-lo)/(hi+lo):.1f} %")
for tag, k, lim in (("fresh 2.0", ("fresh",1.0), 2.0), ("fresh 2.0 capped", ("fresh",0.9), 2.0), ("sag 1.6", ("sag",1.0), 1.6), ("sag 1.6 capped", ("sag",0.9), 1.6)):
    print(f"max mass T/W {tag}: {th[k]/lim/1000:.3f} kg")
hi5 = 1.33*1.05/0.95
for tag, k in (("uncapped", ("sag",1.0)), ("capped", ("sag",0.9))):
    print(f"mass for +-5 % window {tag}: {th[k]*0.80/hi5/1000:.3f} kg")
# ---- energy: Tattu 2300 4S ----
O4B = '--o4b' in sys.argv      # T-077 part 2: O4b pack (RDQ Series 2800 mAh 4S 100C, 270 g, racedayquads.com read 2026-11-19) and the CURRENT CAD basic mass / CG from sitl/cad_mass.json; default (no flag) unchanged
PACK_MAH = 2800 if O4B else 2300
PACK_WH = PACK_MAH/1000*14.8; USABLE = PACK_WH*0.90*0.80
print(f"{'O4b RDQ 2800' if O4B else 'Tattu 2300'} pack {PACK_WH:.1f} Wh, usable after 0.90 floor and 20 % reserve {USABLE:.1f} Wh; BATT_LOW remaining = {PACK_MAH-USABLE/PACK_WH*PACK_MAH:.0f} mAh of {PACK_MAH}")
for m in (round(M,3), 1.44, 1.455, 1.46, 1.47, 1.50):
    Ph = pa.hover(m, pa.DER)[4]; Eh = Ph*180/3600; Etr = 1.56*(m/1.37)**1.5; Ecl = 0.29*(m/1.37)
    Pc = 161*(m/1.37)**0.58; Ecr = Pc*cruise_s/3600; E_ = Eh+Etr+Ecl+Ecr
    tc = (USABLE-Eh-Etr-Ecl)/Pc*3600
    print(f"m {m}: hover {Ph:.0f} W {Eh:.2f} Wh (180 s incl 40 s go-around); trans {Etr:.2f}; climb {Ecl:.2f}; cruise {Pc:.0f} W {Ecr:.2f} Wh; total {E_:.2f} Wh; pack margin {USABLE/E_:.2f}x; "
          f"hover pack {Ph/14.8:.1f} A; max cruise to BATT_LOW {tc:.0f} s = {tc/60:.2f} min (need {cruise_s/60:.2f}); spare laps (150 m leg) {(tc-cruise_s)/tl:.1f}")
# aero cross-check of cruise power
for V_ in (17.0,):
    CL, CD, LD, D, Pa = aero(V_, M); print(f"aero check at {M:.3f} kg, {V_} m/s: CL {CL:.3f} L/D {LD:.2f} elec {Pa/(0.26*0.76):.0f} W (EST eta)")
# landing
print("hard landing 1.2 m/s on 6 mm crush: decel g =", round(1.2**2/(2*0.006)/G, 1), "; impact energy at 1.50 kg (J) =", round(0.5*1.5*1.44, 2))
# CG (QP-4): anchored on the CAD (QP-3 CAD s4): basic 1,204.6 g, CG 16.2 mm aft of LE with the pack centred at x -20 mm. The old 'rest of aircraft 35.7 mm' estimate is withdrawn.
NP, CHORD = 45.9, 245.0   # D-280 (T-145): NP 45.9 mm EST (D-265 method on the drawn planform; was 47.0, band 44-51 at D-265); was 38.2 from the uncited prop rule (AM-071)
CAD_BASIC, CAD_CG, PACK_X = 1273.30, 21.37, -10.0   # 2026-11-19 re-roll (T-025 follow-up): CAD part table 1,273.30 g, CG 21.366 mm (sitl/cad_mass.py run to a scratch file; D-205 hub 6 mm aft and lead -5.6 g, D-206 bridge, D-207 fillets, D-208 pitot, D-212 rev 3 horn/keeper; was 1277.97 / 19.52 at D-202); D-202 hub (continuous arm tubes, doublers, pins, new conduits, bridge 114 mm: +16.7 g, CG -1.0 mm; was 1261.24 / 20.51 at D-200); D-200 fin ribs at the drawn 215.5 mm (-1.4 g); D-199 (raceways + hub conduits +6.8 g, phase extensions -9.7 g, buckle strap +2.5 g, drawn pad +3.5 g, hub slots -0.2 g; was 1259.74 / 21.32 at D-198); D-198 (bay cover +9.6 g, bottom-up harness -22.8 g, cup collars +1.2 g; was 1263.74 / 21.13 at D-196); older: D-196 (hub walls; was 1259.14 / 21.47 at D-195): as-drawn CAD 2026-11-15, cad_mass.json (was 1215.9 / 22.5 at QP-4 FIXES)
if O4B:
    import json as _j, os as _o
    _cm = _j.load(open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), 'sitl', 'cad_mass.json')))
    CAD_BASIC, CAD_CG = _cm['mass_basic_kg']*1000, _cm['cg_x_m']*1000
    PACK_X = (_cm['pack_x_m'][0] + _cm['pack_x_m'][1])/2*1000
    print(f"O4b: CAD basic {CAD_BASIC:.1f} g, CG {CAD_CG:.2f} mm from sitl/cad_mass.json (pack centre x {PACK_X:+.1f} mm); fixed NP {NP} mm; SM at the CAD CG {(NP-CAD_CG)/CHORD*100:.2f} % (limits 5..15 %); A-P4 band 19..25.5 mm, hard aft 25.9 mm")
cg = CAD_CG
for px in (PACK_X-10, PACK_X+7, PACK_X+17) if O4B else (-20.0, -3.0, +7.0):
    print(f"CAD CG with the pack centre at x {px:+.0f} mm: {CAD_CG + 270*(px-PACK_X)/CAD_BASIC:.1f} mm aft of LE, SM {(NP-(CAD_CG + 270*(px-PACK_X)/CAD_BASIC))/CHORD*100:.1f} %")
print(f"CG {cg:.1f} mm aft of LE, SM {(NP-cg)/CHORD*100:.1f} %; pack 10 mm aft -> CG {cg+270*10/PRED:.1f}")
print("CG aft limit SM 5 %:", NP-0.05*CHORD, " fwd limit SM 15 %:", NP-0.15*CHORD)
# ---- T-074 check 3 (O4b, AM-006), added 2026-11-19: scheduled spin cap.  Off by default; python -I mission_gate_a.py --sched [--mass 1.64] ----
if "--sched" in sys.argv:
    _m = float(sys.argv[sys.argv.index("--mass")+1]) if "--mass" in sys.argv else 1.64
    print("\n# O4b scheduled cap (EST), window = 1.33 W low, 0.80 x T/W sag high, as above")
    print(pa.sched_report(_m))
