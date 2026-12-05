"""T-115: vibration trade (subtract / modify / rearrange / add) on the T-085 FE via the T-091 tooling (imported, unchanged).  fe_a.py, fu_cage.py, claims, params NOT edited.
Category: FEA-lite beam frame + linear control analysis + modal forced response (EST inputs as T-089 / T-091).
Band / hover rpm / window follow structures_a.py s4 (BAND_LO = min(op)/60/1.2, BAND_HI = max(op)/30*1.2, op = hover derate 1.0, hover 0.93, lean 1.3 W 0.93, cruise 7300 / 7600) at the candidate's take-off mass;
sweep 6,000-11,415 rpm fixed (t089_fvib.py RPM_MIN / RPM_MAX, independent of mass)."""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); T91 = os.path.join(HERE, '..', 'T091_data')
sys.path.insert(0, T91)
import numpy as np
import t091_lib as L
import fe_a
from t084_modes_probe import fekw
import t089_fvib as FV, t089_gm as GM
import t085_modes as T
FC = L.FC
PA = FV.PA
M0 = 1.922                  # kg, CAD basic 1.67802 x 1.1174 + 0.032 x 1.47 (params-A.json mass.growth_factor note, MASS-GATE s7)
M_OLD = 1.8796              # kg, basis of the claims' 6,789 rpm (gen_params_a.py hover_1p_rpm_lo)
PACK_G0 = fekw()['pack_g']
RR = FV.RR
TFULL = FC.TFULL
CANT = FC.CANT_DEG


def rpms(m):
    lo = PA.hover(m, 1.0)[1]; h93 = PA.hover(m, PA.DER)[1]; lean = PA.hover(1.3*m, PA.DER)[1]
    op = [lo, h93, lean, 7300.0, 7600.0]
    return dict(rpm_lo=lo, rpm_h93=h93, rpm_lean=lean, band_lo=min(op)/60/1.2, band_hi=max(op)/30*1.2)


def tw(m): return 4*TFULL*math.cos(math.radians(CANT))/(m*9.807)


def drop(F, pred):
    F.el = [e for e in F.el if not pred(e)]
    used = set()
    for e in F.el: used.add(e[0]); used.add(e[1])
    for s in F.se: used.update(s[0])
    for s in F.springs: used.update([s[0], s[1]])
    for nm in list(F.n):
        if nm not in used: del F.n[nm]; F.mass.pop(nm, None); F.rot.pop(nm, None)


def is_strut(e): return e[8] == 'bridge' and 's+0.000' not in (e[0]+'|'+e[1])
def is_bridge(e): return e[8] == 'bridge' and 's+0.000' in (e[0]+'|'+e[1])


def tz(w, fiso, z=0.1):
    r = w/(2*math.pi*fiso); return math.sqrt(1+(2*z*r)**2)/math.sqrt((1-r*r)**2+(2*z*r)**2)


PADZ = [0.3]                 # modal damping of the 'pad' energy group when a candidate credits it (Sorbothane class, zeta 0.3 at 30 Hz; knowledge/vibration-flutter-parts-2026-12-02.md)


def _plant3(modes, zeta):
    """fu_cage.plant with an optional third tuple element = strain-energy share s of the 'pad' group: mode damping = zeta (1-s) + PADZ s (modal strain-energy damping)."""
    from fu_cage import tfss, ss_par
    sysm = None
    for m in modes:
        f, g = m[0], m[1]; w = 2*math.pi*f
        z_ = zeta if len(m) < 3 else zeta*(1-m[2])+PADZ[0]*m[2]
        blk = tfss([g], [1.0, 0.0]) if f < 1.0 else tfss([g, 0.0], [1.0, 2*z_*w, w*w])
        sysm = blk if sysm is None else ss_par(sysm, blk)
    return sysm
FC.plant = _plant3


def pad_share(res, f, grp='pad'):
    j = min(range(len(res)), key=lambda i: abs(res[i][0]-f))
    return res[j][1].get(grp, 0.0) if abs(res[j][0]-f) < 1e-6*max(f, 1.0)+1e-9 else 0.0


def forced(F, res, node, win, fiso=None, zetas=(0.01, 0.005), ziso=0.1, zpad=None):
    M = FV.Modal(F, res); idx = F._idx; V = np.array([r[2] for r in res])
    phi = np.array([[abs(v[6*idx[node]+q]) for q in range(3)] for v in V]); wi = 2*math.pi*M.f; out = {}
    sh = np.array([r[1].get('pad', 0.0) for r in res])
    for z in zetas:
        zv = z if zpad is None else z*(1-sh)+zpad*sh
        tot = []
        for rpm in RR:
            om = rpm/60*2*math.pi; thr = FV.thrust_static(rpm); a = np.zeros(3)
            for mult, fm, g in ((1, FV.UUN*om**2, M.g1), (2, 0.05*thr, M.g2)):
                w = mult*om; h = 1.0/np.sqrt((wi*wi-w*w)**2+(2*zv*wi*w)**2); c = w*w*fm*g*h
                if fiso: c = c*tz(w, fiso, ziso)
                a += (c[:, None]*phi).sum(axis=0)
            tot.append(a.sum())
        tot = np.array(tot); k = int(np.argmax(tot)); lo, hi = win
        out[str(z)] = dict(sweep=float(tot[k]), rpm=float(RR[k]), window=float(tot[(RR >= lo) & (RR <= hi)].max()), sweep_from_hover=float(tot[RR >= lo].max()))
    return out


def forced_multi(F, res, nodes, win, zetas=(0.01, 0.005), zpad=None):
    """stage 5 (info): summed acceleration over several nodes (the four motor nodes), same metric as forced() (modal abs sum, no isolator); returns the sum of the node values"""
    out = None
    for nd in nodes:
        o = forced(F, res, nd, win, None, zetas=zetas, zpad=zpad)
        out = o if out is None else {z: {k: out[z][k]+o[z][k] for k in o[z]} for z in o}
    return out


def lim_freq(Lp):
    """(k, f Hz) of the mode that goes unstable first when the loop gain is raised (the GM-limiting mode)"""
    A, B_, C, D = Lp; BC = B_ @ C
    for k in np.geomspace(1.0, 100, 300):
        ev = np.linalg.eigvals(A - k*BC)
        if ev.real.max() >= -1e-9:
            e = ev[np.argmax(ev.real)]; return float(k), float(abs(e.imag)/2/math.pi)
    return float('inf'), None


def gm_node(F, node, base_I, fiso=None, ks_mult=1.0, ziso=0.1, zpad=None, res=None, frot=None, zrot=None, gscale=None, detail=False):
    """pit / rll / yaw gain margins at `node` (T-091 gm_axes_node + isolator).  fiso / ziso: isolator on the FC translation (forced response) and, unless frot / zrot are given, the rotation seen by the gyro.
    zpad: credit that modal damping to the 'pad' strain-energy share of each mode (needs res).  gscale: {ax: s} rate-loop gain scale (P, I, D of that axis x s; a control change).  detail: also return the limiting-mode frequency."""
    from fu_cage import ss_series, tfss
    out = {}; lim = {}
    fr0 = fiso if frot is None else ((None if frot <= 0 else frot) if not isinstance(frot, dict) else frot); zr = zrot if zrot is not None else ziso; PADZ[0] = zpad if zpad is not None else 0.3
    for ax in ('pit', 'rll', 'yaw'):
        c = L.axis_case(F, node, ax); I_fe = 1.0/c['inv_I']; I_t = L._cad[GM.AX_IAXIS[ax]]*GM.M_PRED/GM.M_BASIC + (I_fe-base_I[ax]); ks = I_fe/I_t*ks_mult; r = {}; lm = {}
        fr = fr0.get(ax) if isinstance(fr0, dict) else fr0     # stage 5: frot may be a dict {axis: Hz} (per-axis rotational mount frequency)
        gs = (gscale or {}).get(ax, 1.0); r0 = dict(FC.RATE[ax]); prm = dict(getattr(FC, 'A_PARAM_GM', FC.A_PARAM_D191_ORIG)[ax])   # T-133 review m3: the D-191 record by default; T-133 scripts set FC.A_PARAM_GM to their filter set
        if gs != 1.0:
            FC.RATE[ax] = dict(r0, I=r0['I']*gs); prm = dict(prm, P=prm.get('P', r0['P'])*gs, D=prm.get('D', r0['D'])*gs)
        try:
            for sc in GM.SCALES:
                modes = []
                for ff, gg in c['modes']:
                    if ff < 1.0: modes.append((ff, gg))
                    elif zpad is not None: modes.append((ff*sc, gg, pad_share(res, ff)))
                    else: modes.append((ff*sc, gg))
                gm = 99.0; arg = None
                for z in GM.ZETAS:
                    for ts in GM.TSCALES:
                        Lp = FC.loop(modes, ax, z, tfull_scale=ts, kscale=ks, **prm)
                        if fr:
                            wn = 2*math.pi*fr; Lp = ss_series(Lp, tfss([2*zr*wn, wn*wn], [1, 2*zr*wn, wn*wn]))
                        g = 1.0 if FC.maxre(Lp) >= -1e-6 else GM.gm_scan(Lp)
                        if g < gm: gm, arg = g, Lp
                r[sc] = gm
                if detail and arg is not None: lm[sc] = lim_freq(arg)[1]
        finally:
            FC.RATE[ax] = r0
        out[ax] = r; lim[ax] = lm
    return (out, lim) if detail else out


def solve2(kind, cell, hub, pad, cand):
    """as t091_lib.solve, plus cand['pad_map'][pad name] = dict (replaces the pad / tray design of that group) | callable(pk) -> pk, so a candidate can swap the pack mount for every group"""
    cl = None if cell == 'spar' else L.CP.cell_for(kind, lower=(cell == 'lower'))
    kw = fekw(wing_cell=cl, **cand.get('over', {}))
    if hub != 'rigid': kw['hub_se'] = L.T.HUB[hub]
    pk = L.T.PACKS[pad]
    pm = cand.get('pad_map')
    if pm is not None and pad in pm:
        v = pm[pad]
        pk = v(pk) if callable(v) else dict(L.T.PACKS['tray nom'], **v)
    if pk is not None:
        pk = dict(pk, **cand.get('pack', {})); kw['pack_cfg'] = pk
    F, info = L.fe_a.build(kind, **kw)
    if cand.get('mod'): cand['mod'](F, kind)
    return F, F.solve(cand.get('nmodes', 60))


def mass_fe(F): return float(sum(F.mass.values())+sum(el[6]*float(np.linalg.norm(F.n[el[1]]-F.n[el[0]])) for el in F.el))


_BASE = {}
def base_I(group, kind):
    k = (tuple(group), kind)
    if k not in _BASE:
        F, res = L.solve(kind, *group, None, nmodes=40)
        _BASE[k] = {ax: 1.0/L.axis_case(F, 's+0.000', ax)['inv_I'] for ax in ('pit', 'rll', 'yaw')}
        _BASE[k]['mass'] = mass_fe(F)
    return _BASE[k]


# ---------------- candidates
CANDS = {}
def reg(name, rung, note='', cfg=None, **kw): CANDS[name] = dict(rung=rung, note=note, cfg=cfg or [('rigid@0.075', 's+0.075', None)], **kw)


def chain(*fs):
    def mod(F, kind):
        for f in fs: f(F, kind)
    return mod


def lump_hub(dm_g):
    def mod(F, kind): F.lump('hub', dm_g*1e-3)
    return mod


reg('B0 as drawn', 'baseline')
# 1 subtract
reg('R1 drop the V struts (keep bridge)', 'subtract', 'strength rows: bridge torsion D-206 and bending (alone carries cage pitch / yaw), spar-clamp plug rows WNG-003..005 at |y| 0.285, landing loads through the cage (D-243); strut buckling D-225 row removed', mod=lambda F, kind: drop(F, is_strut))
reg('R2 drop the bridge tube (keep V struts)', 'subtract', 'strength rows: strut buckling D-225, hub strut sockets, strut-clamp bearing on the spar, cage pitch moment 3.77 N m (A-P8) through the struts; D-206 bridge rows removed', mod=lambda F, kind: drop(F, is_bridge))
reg('R3 arms 10x8 (T-091 C5)', 'subtract', 'strength rows: arm bending / buckling, prop strike, hub socket, D-206', over=dict(arm_tube=(0.010, 0.008)))
reg('R4 arms 9x7 (T-091 C5b)', 'subtract', 'strength rows: arm bending / buckling, prop strike, hub socket, D-206', over=dict(arm_tube=(0.009, 0.007)))
# 2 modify
for f in (0.5, 0.25):
    reg('M1 bridge z-bending x%g (T-085 C1)' % f, 'modify', 'needs a real softer bridge section (not designed); bridge bending / torsion rows', mod=lambda F, kind, f=f: L.edit_bridge(F, 'main', fIy=f))
for f in (0.5, 0.25):
    reg('M2 hub joint x%g' % f, 'modify', 'CAVEAT: a real softer joint is not designed ("-"); joint / pin FEA rows (D-202) to re-run', mod=lambda F, kind, f=f: setattr(F, 'se', [(n_, K_*f, g_) for (n_, K_, g_) in F.se]))
for dx in (-10.0, 10.0, 22.5):
    reg('M3 pack moved %+.1f mm along the tray' % dx, 'rearrange', 'FE x +%s toward the spar; pad / collar geometry kept at the drawn place (EST); CG shifts, NP / CG rows (TP-11) to redo' % '', pack=dict(x=T.XP+dx*1e-3))
reg('M4 pack on the opposite face of the tray (z mirrored)', 'rearrange', 'EST: pack CG mirrored about the tray plane z 7.4 mm, pad nodes kept; needs wing-core clearance under the tray ("-"), CG z shifts', pack=dict(z=2*0.0074-T.ZP))
for s in (0.9, 0.8):
    reg('M5 shorter arms x%g (arm_len_scale)' % s, 'modify', 'motor y / z x%g; control lever kt x%g (EST); prop clearance / cant rows, arm and bridge rows, CAD redraw' % (s, s), over=dict(arm_len_scale=s), ks_mult=s)
for fi in (20.0, 30.0, 45.0):
    reg('M6 FC soft mount %g Hz, zeta 0.1, at s+0.075' % fi, 'modify', 'isolator model: SDOF transmissibility on the FC translation and rotation (same f), EST; gyro sees the rotational response', cfg=[('iso%g@0.075' % fi, 's+0.075', fi)])
    reg('M6c FC soft mount %g Hz, zeta 0.1, at centre' % fi, 'modify', 'as M6 but the FC stays at the spar centre', cfg=[('iso%g@0.000' % fi, 's+0.000', fi)])
# 4 add
for dm in (100, 200, 300):
    reg('P%d pack +%d g at the tray' % (dm, dm), 'add', 'heavier pack at the drawn tray position, pack inertia scaled', over=dict(pack_g=PACK_G0+dm))
for dm in (100, 200, 300):
    reg('H%d point mass +%d g at the hub node' % (dm, dm), 'add', 'lump on the hub node', mod=lump_hub(dm))

EXTRA = {}


def do(task):
    name, group, kind = task[:3]; cd = dict(CANDS[name]) if name in CANDS else dict(EXTRA[name])
    cell, hub, pad = group
    F, res = solve2(kind, cell, hub, pad, cd)
    bi = base_I(group, kind); m_fe = mass_fe(F); dm = m_fe-bi['mass']; mass = M0+dm; rp = rpms(mass)
    out = dict(name=name, group=list(group), kind=kind, dm_g=dm*1e3, mass=mass, tw=tw(mass), **rp)
    strong = [(float(f), float(cx), float(cy)) for (f, e, v, cx, cy) in res if (cx >= 0.5 or cy >= 0.5) and 60 <= f <= 400]
    out['strong'] = strong; out['d185_fail'] = any(rp['band_lo'] <= f <= rp['band_hi'] for f, cx, cy in strong)
    out['d185_fail_old_band'] = any(94.0 <= f <= 321.0 for f, cx, cy in strong)
    out['first_modes'] = [(float(f), float(cx), float(cy)) for (f, e, v, cx, cy) in res if f < 135 and max(cx, cy) > 0.3][:12]
    out['cfg'] = {}
    out['motor'] = forced_multi(F, res, [n for n in ('m+1+1', 'm+1-1', 'm-1+1', 'm-1-1') if n in F._idx], (rp['rpm_lo'], rp['rpm_lean']))
    for c_ in cd['cfg']:
        lab, node, fiso = c_[:3]; zi = c_[3] if len(c_) > 3 else 0.1; op = c_[4] if len(c_) > 4 else {}
        zp = op.get('zpad')
        g = gm_node(F, node, bi, fiso, cd.get('ks_mult', 1.0), zi, zpad=zp, res=res, frot=op.get('frot'), zrot=op.get('zrot'), gscale=op.get('gscale'), detail=cd.get('detail', True))
        lim = {}
        if cd.get('detail', True): g, lim = g
        out['cfg'][lab] = dict(gm={ax: {str(k): v for k, v in g[ax].items()} for ax in g}, lim={ax: {str(k): v for k, v in lim[ax].items()} for ax in lim} if lim else {}, forced=forced(F, res, node, (rp['rpm_lo'], rp['rpm_lean']), fiso, ziso=zi, zpad=zp))
    return out
