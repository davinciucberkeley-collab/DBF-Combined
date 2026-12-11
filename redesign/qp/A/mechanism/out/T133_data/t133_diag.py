"""T-133 step 1 diagnosis: per-mode contribution to the FC sweep peak (fin13 mount model, zeta 0.5 %, forced12 formula of t133_s13.py).
python -I t133_diag.py > diag.txt   (run with A_FC_SOFT=0)"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import t133_s13 as S
X = S.X; L = X.L
import t089_fvib as FV

PADN = {n.split(' ')[0] + ('' if n == 'rigid+rot' else ' ' + n.split(' ')[1]): n for n in L.PAD_NAMES}


def pname(s):
    return next(n for n in L.PAD_NAMES if n.startswith(s))


def diag(cell, hub, pad, kind, x, fw=S.FW, z=0.005, zi=0.40, node='s+0.075', extra=None, top=6, quiet=False):
    cd = dict(cfg=S._cf[:1], mod=S.mod_all, over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=x, **(extra or {})))
    F, res = X.solve2(kind, cell, hub, pname(pad), cd)
    M = FV.Modal(F, res); idx = F._idx; V = np.array([r[2] for r in res]); wi = 2*math.pi*M.f
    phi = np.array([[abs(v[6*idx[node]+q]) for q in range(3)] for v in V])
    fiso = (fw['x'], fw['y'], fw['z'])
    best = (-1, None)
    for rpm in X.RR:
        om = rpm/60*2*math.pi; thr = FV.thrust_static(rpm); per = []
        for tag, mult, fm, g in (('1P', 1, FV.UUN*om**2, M.g1), ('2P', 2, 0.05*thr, M.g2)):
            w = mult*om; h = 1.0/np.sqrt((wi*wi-w*w)**2+(2*z*wi*w)**2); c = w*w*fm*g*h
            tq = np.array([X.tz(w, f, zi) for f in fiso]); per.append((tag, w/2/math.pi, c[:, None]*phi*tq[None, :], tq))
        tot = sum(p[2].sum() for p in per)
        if tot > best[0]: best = (tot, rpm, per)
    tot, rpm, per = best
    out = dict(case='%s|%s|%s|%s' % (cell, hub, pad, kind), x_mm=x*1e3, sweep=tot, rpm=rpm, modes=[])
    pk = 'pack' if 'pack' in idx else 'pk'
    rows = []
    for tag, fex, A, tq in per:
        for j in range(len(res)):
            a = A[j].sum()
            if a > 0.03*tot: rows.append((a, tag, fex, j, tq))
    rows.sort(reverse=True)
    for a, tag, fex, j, tq in rows[:top]:
        v = V[j]; e = res[j][1]
        mp = F.mass.get(pk, 0.0); vp = v[6*idx[pk]:6*idx[pk]+3]; vh = v[6*idx['hub']:6*idx['hub']+3]; vf = v[6*idx[node]:6*idx[node]+6]
        mm = {m: v[6*idx[m]:6*idx[m]+3] for m in ('m+1+1', 'm-1-1')}
        out['modes'].append(dict(share=a/tot, acc=a, order=tag, f_exc=fex, f_mode=float(M.f[j]), g1=float(M.g1[j]), g2=float(M.g2[j]),
                                 pack_KE_trans=float(mp*np.dot(vp, vp)), energy={k: round(float(val), 3) for k, val in e.items() if val > 0.03},
                                 fc_xyz=[round(float(q), 4) for q in vf[:3]], fc_rot=[round(float(q), 3) for q in vf[3:]], pack_xyz=[round(float(q), 4) for q in vp], hub_xyz=[round(float(q), 4) for q in vh],
                                 mot_UR=[round(float(q), 3) for q in mm['m+1+1']], mot_LL=[round(float(q), 3) for q in mm['m-1-1']], T_iso=[round(float(q), 3) for q in tq], cx=float(res[j][3]), cy=float(res[j][4])))
    out['low_modes'] = [(round(float(r[0]), 1), round(float(F.mass.get(pk, 0)*np.dot(r[2][6*idx[pk]:6*idx[pk]+3], r[2][6*idx[pk]:6*idx[pk]+3])), 3)) for r in res if 60 < r[0] < 420]
    if not quiet:
        print('== %s  pack x %.1f mm: sweep(0.5%%) %.2f m/s2 at %.0f rpm (1P %.1f Hz, 2P %.1f Hz)' % (out['case'], out['x_mm'], tot, rpm, rpm/60, rpm/30))
        for mo in out['modes']: print('   ', json.dumps(mo))
        print('   modes 60-420 Hz (f, pack trans KE share):', out['low_modes'])
    return out


if __name__ == '__main__':
    XF, XA = S.X_FWD, S.X_FLY
    print('XP %.4f X_FLY %.4f MOUNT_LUMP %s' % (XF, XA, S.MOUNT_LUMP), flush=True)
    R = []
    cases = [('lower', 'petg', 'rigid+rot', 'hi'), ('nominal', 'petg', 'rigid+rot', 'kd'), ('nominal', 'al6061', 'pad nom', 'kd'), ('nominal', 'al6061', 'pad nom', 'nom'), ('nominal', 'al6061', 'pad nom', 'hi')]
    for c in cases:
        for x in (XF, XA):
            R.append(diag(*c, x))
    json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'diag.json'), 'w'), indent=1, default=str)
