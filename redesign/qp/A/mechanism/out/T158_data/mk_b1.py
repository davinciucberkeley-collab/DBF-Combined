import json,os
N='native/'
def tube(pid,hdr,OD,ID,L,plane='front_plane',axis='-y'):
    s=f"""{hdr}
// OD {OD} mm, ID {ID} mm, length {L} mm; sketch units mm (T-154). Own origin at the centre of one end face; axis along {axis} (forward extrude on {plane}).
const OD = parameter({OD}, 1, 100, 0.01);
const ID = parameter({ID}, 0, 100, 0.01);
const L = parameter({L}, 1, 2000, 0.01);
sketch s({plane}) {{
  const outer = circle(0, 0, OD / 2);
  const inner = circle(0, 0, ID / 2);
}}
const body = new Extrude(s, L, {{ operation: "new", direction: "forward" }});
"""
    return s
def rod(pid,hdr,D,L,plane='front_plane',axis='-y'):
    return f"""{hdr}
// D {D} mm solid rod, length {L} mm; sketch units mm. Own origin at the centre of one end face; axis along {axis} (forward extrude on {plane}).
const D = parameter({D}, 0.5, 100, 0.01);
const L = parameter({L}, 1, 2000, 0.01);
sketch s({plane}) {{
  const c = circle(0, 0, D / 2);
}}
const body = new Extrude(s, L, {{ operation: "new", direction: "forward" }});
"""
S={}
plug=lambda p,y:tube(p,f"// {p} spar plug, printed PETG: OD 9.8 = 2 x PLUG_R 4.9 (wing.py:15), bore radius 2 mm and length 20 mm (wing.py:1171 `pl.tube('Y', ..., 0.020, PLUG_R, 0.002)`), centre y {y} mm (wing.py:1170; YFIN common.py:49)",9.8,4.0,20)
for p,y in [('WNG-003-C',0),('WNG-004-R',300),('WNG-004-L',-300),('WNG-005-R',380),('WNG-005-L',-380)]: S[p]=plug(p,y)
for sd,sg in (('R','+'),('L','-')):
    S['FIN-002-'+sd]=tube('',f"// FIN-002-{sd} fin rib tube 25x23 CF: wing.py:120 RIB_OD 0.025 RIB_ID 0.023 RIB_X0 0.0705; wing.py:161 RIB_X1 = XFIN_T - FIN_OD/2 = 0.294 - 0.008 = 0.286 (common.py:49-50); L = 215.5 mm; wing.py:1309 `r.tube('X', (RIB_X0, RIB_Y, 0), RIB_X1-RIB_X0, ...)`; repo axis |y| {sg}383 (wing.py:122). Left is the mirror (wing.py:1310); about its own origin it is identical to the right part",25,23,215.5)
    S['CGE-005-'+sd]=tube('',f"// CGE-005-{sd} V strut 8x6 CF: wing.py:114 STRUT_OD 0.008 STRUT_ID 0.006; wing.py:115-116 STRUT_S (-0.074, 0.0229, 0) STRUT_E (0.050, 0.285, 0) => L = hypot(0.124, 0.2621) = 289.95 mm, angle 64.68 deg (wing.py:1485-1493, `st_.tube('X', (0,0,0), L, ...)`). The tilt is a placement rotate, not modelled here",8,6,289.952)
S['CGE-010-C']=rod('','// CGE-010-C crossing pin, 3 mm CF rod: wing.py:718 PIN_D 0.003 (line 715 PIN_D, PIN_S); length = HUB[0] + BLK_X[1] - PINC_X0 = 37.5 mm (wing.py:1480; PINC_X0 wing.py:721; BLK_X wing.py:707; HUB common.py:45) ',3,37.5)
S['CGE-010-LL']=rod('','// CGE-010-LL pin, 3 mm CF rod: PIN_D wing.py:715, length PIN_L[LL] = TUBE_X[A] + SLV_R - 1.0 mm - PIN_X0[LL] = 13.0 mm (wing.py:720; PIN_X0 wing.py:719; wing.py:1472)',3,13.0)
S['CGE-010-C_rightplane']=rod('','// PROBE: CGE-010-C on right_plane to read the extrude axis convention',3,37.5,plane='right_plane',axis='(read from response)')
# doubler LL: taper at the start (sg<0), dbl_profile wing.py:728-733: [(0,RI),(0,RT),(T,RO),(L,RO),(L,RI)]
def dbl(pid,sg):
    hdr=f"""// {pid} doubler 12x10 CF with 5 mm taper, REVOLVE about world z (sketch x = radius, sketch y = axial). wing.py:696 DBL_RO 6.0 DBL_RI 5.1; wing.py:697 DBL_S0 11, DBL_S1 47 => L 36; wing.py:704 DBL_TAPER 5; wing.py:725 DBL_RT = RI + 0.2 = 5.3; profile wing.py:728-733 (sg {sg}); wing.py:1431 revolve. Exit hole 4.8 mm (wing.py:1432-1436) NOT modelled."""
    if sg<0: pts="[[RI,0],[RT,0],[RO,T],[RO,L],[RI,L]]"
    else: pts="[[RI,0],[RO,0],[RO,L-T],[RT,L],[RI,L]]"
    return hdr+f"""
// Own origin at the centre of the inboard-or-outboard start face; axial extent 0..36 along native z, radial 5.1..6.0.
const RO = parameter(6.0, 1, 100, 0.01);
const RI = parameter(5.1, 1, 100, 0.01);
const RT = parameter(5.3, 1, 100, 0.01);
const T = parameter(5, 0.1, 100, 0.01);
const L = parameter(36, 1, 2000, 0.01);
sketch s(front_plane) {{
  const p = polygon({pts});
}}
const body = new Revolve(s, [0,0,1], 360, {{ operation: "new", direction: "forward" }});
"""
S['CGE-009-LL']=dbl('CGE-009-LL',-1)
S['CGE-009-UR']=dbl('CGE-009-UR',1)
os.makedirs('native',exist_ok=True)
for k,v in S.items():
    if k.endswith('_rightplane'): continue
    open(N+k+'.cadl.txt','w').write(v)
# workaround tests
W={}
W['a1_offset_boss']="""const A = parameter(1,1,1,1);
sketch s(front_plane) { const c = circle(0, 0, 5); }
const boss = new Extrude(s, 20, { operation: "new", direction: "forward" });
sketch k(front_plane) { const r = rect(30, 30); }
const cut1 = new Extrude(k, 15, { operation: "cut", direction: "forward", target: boss });
"""
W['a2_offset_boss_and_plate']="""sketch p(front_plane) { const r = rect(40, 40); }
const plate = new Extrude(p, 5, { operation: "new", direction: "forward" });
sketch s(front_plane) { const c = circle(0, 0, 5); }
const boss = new Extrude(s, 20, { operation: "new", direction: "forward" });
sketch k(front_plane) { const r = rect(30, 30); }
const cut1 = new Extrude(k, 15, { operation: "cut", direction: "forward", target: boss });
"""
W['b0_new_reverse']="""sketch s(front_plane) { const r = rect(20, 20); }
const body = new Extrude(s, 10, { operation: "new", direction: "reverse" });
"""
W['b1_cut_reverse']="""sketch s(front_plane) { const r = rect(20, 20); }
const body = new Extrude(s, 10, { operation: "new", direction: "reverse" });
sketch h(front_plane) { const c = circle(0, 0, 3); }
const c1 = new Extrude(h, 4, { operation: "cut", direction: "reverse", target: body });
"""
W['b2_cut_symmetric']="""sketch s(front_plane) { const r = rect(20, 20); }
const body = new Extrude(s, 10, { operation: "new", direction: "forward" });
sketch h(front_plane) { const c = circle(0, 0, 3); }
const c1 = new Extrude(h, 6, { operation: "cut", direction: "symmetric", target: body });
"""
W['b3_cut_reverse_on_forward_body']="""sketch s(front_plane) { const r = rect(20, 20); }
const body = new Extrude(s, 10, { operation: "new", direction: "forward" });
sketch h(front_plane) { const c = circle(0, 0, 3); }
const c1 = new Extrude(h, 4, { operation: "cut", direction: "reverse", target: body });
"""
for k,v in W.items(): open('native/WORKAROUND_'+k+'.cadl.txt','w').write(v)
json.dump({**S,**{'W_'+k:v for k,v in W.items()}},open('build_b1.json','w'),indent=1)
print(len(S),len(W))
