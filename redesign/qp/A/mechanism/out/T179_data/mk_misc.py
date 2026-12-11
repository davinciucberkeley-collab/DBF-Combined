import json, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mk179 as M
from mk179 import e, w, c, mm, pl
NL = chr(10)
S = {}

# ---- FIN-004-R fairing (wing.py:1321-1323 prism of fin_fairing_loop at YFIN, z +-FIN_H; seats 1363 with FIN-001-R tube slot and FIN-003-R block notch; rib groove cylinder 1364).
# NOT built: FIN-003 plate/plug detail beyond the ring disc, GER-001 shoe notches (wing.py:1378).  Frame = repo frame; top_plane (x,y) -> world (x,y), extrusion along z.
fl = w.fin_fairing_loop(); yf = c.YFIN * mm; fh = w.FIN_H * mm
loop = '[' + ','.join('[%.4f,%.4f]' % (a * mm, b * mm + yf) for a, b in fl) + ']'
xt = c.XFIN_T * mm; ry = w.RIB_Y * mm
t = '// FIN-004-R fairing, wing.py:1321-1323 + seats 1363 (FIN-001-R tube slot = filled tube r %.1f at (x %.2f, y %.2f), full length) and 1363 (FIN-003-R ring: disc r %.2f, z +-%.1f) + rib groove wing.py:1364 (cylinder along x on (y %.2f, z 0), r %.2f, x %.2f..%.2f). GER-001 shoe notches included (R2 source).' % (c.FIN_OD * mm / 2, xt, yf, w.FIN_OD * mm / 2 + w.FB_GAP * mm + w.FB_TR * mm, w.FB_HR * mm / 2, ry, w.RIB_OD * mm / 2 + 1.5, w.XH * mm, xt) + NL
zs = fh - 12.0
def sk(n, body, plane='top_plane'): return 'sketch s%d(%s) { const p%d = %s; }' % (n, plane, n, body) + NL
def ex(n, d, op, dr, tg=None): return 'const b%d = new Extrude(s%d, %.4f, { operation: "%s", direction: "%s"%s });' % (n, n, d, op, dr, (', target: b%d' % tg) if tg else '') + NL
P = 'polygon(%s)' % loop
t += '// GER-001 shoe ring (electrical.py:1561: tube z FIN_H-12..FIN_H, r 10.5 / 8) notches the fairing ends z +-(%.1f..%.1f) (stations UR, LR = R side): end slabs are built first (add [0,193.7], cut back [0,181.7]), notched with the r 10.5 disc, then the middle is added symmetric.' % (zs, fh) + NL
t += sk(1, P) + ex(1, fh, 'new', 'forward')
t += sk(2, P) + ex(2, zs, 'cut', 'forward', 1)
t += sk(3, P) + ex(3, fh, 'add', 'reverse', 2)
t += sk(4, P) + ex(4, zs, 'cut', 'reverse', 3)
t += sk(5, 'circle(%.4f, %.4f, 10.5)' % (xt, yf)) + ex(5, 2 * fh + 2, 'cut', 'symmetric', 4)
t += sk(6, P) + ex(6, 2 * zs, 'add', 'symmetric', 5)
t += sk(7, 'circle(%.4f, %.4f, %.4f)' % (xt, yf, c.FIN_OD * mm / 2)) + ex(7, 2 * fh + 2, 'cut', 'symmetric', 6)
t += sk(8, 'circle(%.4f, %.4f, %.4f)' % (xt, yf, w.FIN_OD * mm / 2 + w.FB_GAP * mm + w.FB_TR * mm)) + ex(8, w.FB_HR * mm, 'cut', 'symmetric', 7)
t += sk(9, 'circle(%.4f, 0, %.4f)' % (ry, w.RIB_OD * mm / 2 + 1.5), 'right_plane') + ex(9, xt, 'cut', 'forward', 8)
S['FIN-004-R2'] = t

# ---- CGE-006 centre node as constructed (wing.py:1507-1514 and seat 1515 with the bridge CGE-004 socket). Frame = repo frame.
ye = (w.CN_Y - 0.0002) * mm; ft = w.CN_FL_T * mm
oc = w.octagon_loop(w.CN_SLV_A, c.SPAR_X, 0.0); fl2 = w.flange_loop();
t = '// CGE-006 centre node, wing.py:1507-1515: octagonal sleeve apothem %.1f at x %.1f, |y| <= %.2f; two end flanges %.1f mm thick at |y| %.2f..%.2f (flange_loop, x %.0f..%.0f); bridge socket boss OD %.2f on (y 0, z %.1f), x %.1f..%.1f; spar bore %.1f along y at x %.1f; bridge socket r %.1f to x %.1f. Frame = repo frame.' % (w.CN_SLV_A * mm, c.SPAR_X * mm, ye, ft, ye - ft, ye, w.CN_FL_X[0] * mm, w.CN_FL_X[1] * mm, 2 * w.CN_SK_RO * mm, c.BR_Z * mm if hasattr(c, 'BR_Z') else w.BR_Z * mm, w.CN_SK_X0 * mm, c.SPAR_X * mm, w.CN_BORE * mm, c.SPAR_X * mm, w.BR_RO * mm, w.BR_X1 * mm) + NL
fp = pl(fl2)
brz = (c.BR_Z if hasattr(c, 'BR_Z') else w.BR_Z) * mm
# flanges first (new), +y: add [0,ye] cut [0,ye-ft]; -y mirrored; sleeve after (symmetric add restores the sleeve region the cut-backs removed)
t += 'sketch s1(front_plane) { const p1 = polygon(%s); }' % fp + NL
t += 'const b1 = new Extrude(s1, %.4f, { operation: "new", direction: "reverse" });' % ye + NL
t += 'sketch s2(front_plane) { const p2 = polygon(%s); }' % fp + NL
t += 'const b2 = new Extrude(s2, %.4f, { operation: "cut", direction: "reverse", target: b1 });' % (ye - ft) + NL
t += 'sketch s3(front_plane) { const p3 = polygon(%s); }' % fp + NL
t += 'const b3 = new Extrude(s3, %.4f, { operation: "add", direction: "forward", target: b2 });' % ye + NL
t += 'sketch s4(front_plane) { const p4 = polygon(%s); }' % fp + NL
t += 'const b4 = new Extrude(s4, %.4f, { operation: "cut", direction: "forward", target: b3 });' % (ye - ft) + NL
t += 'sketch s5(front_plane) { const p5 = polygon(%s); }' % pl(oc) + NL
t += 'const b5 = new Extrude(s5, %.4f, { operation: "add", direction: "symmetric", target: b4 });' % (2 * ye) + NL
t += 'sketch s6(right_plane) { const p6 = circle(0, %.4f, %.4f); }' % (brz, w.CN_SK_RO * mm) + NL
t += 'const b6 = new Extrude(s6, %.4f, { operation: "add", direction: "forward", target: b5 });' % (c.SPAR_X * mm) + NL
t += 'sketch s7(right_plane) { const p7 = circle(0, %.4f, %.4f); }' % (brz, w.CN_SK_RO * mm) + NL
t += 'const b7 = new Extrude(s7, %.4f, { operation: "cut", direction: "forward", target: b6 });' % (w.CN_SK_X0 * mm) + NL
t += 'sketch s8(front_plane) { const p8 = circle(%.4f, 0, %.4f); }' % (c.SPAR_X * mm, w.CN_BORE * mm / 2) + NL
t += 'const b8 = new Extrude(s8, %.4f, { operation: "cut", direction: "symmetric", target: b7 });' % (2 * ye + 2) + NL
t += 'sketch s9(right_plane) { const p9 = circle(0, %.4f, %.4f); }' % (brz, w.BR_RO * mm) + NL
t += 'const b9 = new Extrude(s9, %.4f, { operation: "cut", direction: "forward", target: b8 });' % (w.BR_X1 * mm) + NL
S['CGE-006'] = t
if __name__ == '__main__':
    for k, v in S.items(): open('%s/native/%s.cadl.txt' % (HERE, k), 'w').write(v)
    json.dump(S, open(HERE + '/build_in5.json', 'w'), indent=1)
    print({k: len(v) for k, v in S.items()}, 'voxel drawn volume CGE-006 mm3', w.cn_volume_m3() * 1e9)
