"""T-135 (N-M4): INS_HNTCH filter screen at the limiting roll case of t135_gm.json (C1d D30 | fly, lower / petg / pad soft, hi, mount zeta 0.14 x0.9, modes x0.8),
throttle 0.42 and 0.50; filters only (gains unchanged).  python -I t135_hscreen.py  (A_FC_SOFT=0)"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t133_filt as C
import t135_gm as TG
X = C.X; FC = C.FC
name = TG.NAMES[0]; group = ('lower', 'petg', 'pad soft (30A, E 1.142, Ec=E), tray 24'); kind = 'hi'
cd = dict(X.CANDS[name]); F, res = X.solve2(kind, *group, cd); bi = X.base_I(group, kind)
c_ = [c for c in cd['cfg'] if c[0].startswith('geo zeta0.14 D30 s0.9')][0]; lab, node, fiso, zi, op = c_[:5]
VARS = [('as A.param: BW 40 ATT 40 H1+2', {}), ('BW 30', dict(bw=30.0)), ('BW 20', dict(bw=20.0)), ('ATT 30', dict(att=30.0)), ('ATT 20', dict(att=20.0)),
        ('H1 only', dict(harmonics=(1,))), ('BW 30 ATT 30', dict(bw=30.0, att=30.0)), ('FREQ 125', dict(freq=125.0)), ('no HNTCH', None)]
for vn, kw in VARS:
    out = []
    for thr in (0.42, 0.50, 1.0):
        bank = () if kw is None else tuple(FC.hntch_bank(thr, **kw))
        FC.A_PARAM_GM = {ax: dict(TG.F14[ax], notches=bank) for ax in TG.F14}
        g = X.gm_node(F, node, bi, fiso, cd.get('ks_mult', 1.0), zi, res=res, frot=op.get('frot'), zrot=op.get('zrot'), detail=False)
        out.append('thr %.2f: ' % thr + ' '.join('%s %s' % (ax, '/'.join('%.3f' % g[ax][k] for k in (0.8, 1.0, 1.2) if k in g[ax]) or g[ax]) for ax in ('pit', 'rll', 'yaw')))
    print('%-30s %s' % (vn, ' | '.join(out)), flush=True)
