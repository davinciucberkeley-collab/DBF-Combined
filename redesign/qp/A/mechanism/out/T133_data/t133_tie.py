"""T-133 phase 1b: structural detuning levers (EST stiffnesses), registered on top of t133_cands (fin13 base, both model fixes, A_FC_SOFT=0 + lump).
Tie ('bridge saddle'): a translational spring (fe_a Frame.spring, global axes, no offset, group 'tie') between
  node 'tieP' at the pack's aft edge (x_pack + 16.5 mm, y 0, z 7.4 mm = tray mid-plane), joined by a stiff link (fe_a._link) to the pack carrier
  ('pack' node for the rigid bounds, tray node 'trc' for the pad / tray bounds), and the nearest bridge-tube node (bridge hub -> spar centre, y 0, z 0).
  Physical part: a printed PETG / CF saddle under the tray that clips onto the bridge tube; ky = lateral (yaw) restraint, kz = vertical.
Hub-joint lever: the hub superelement stiffness x s (stiffer hub block; EST)."""
import numpy as np
import t133_cands as C
from fe_a import _link
S = C.S; X = C.X; KW = C.KW


def tie(ky, kz=0.0, kx=0.0):
    def mod(F, kind):
        car = 'pack' if 'pack' in F.n else 'trc'
        p = F.n[car]; xt = p[0]+0.0165
        F.node('tieP', (xt, 0.0, 0.0074)); _link(F, car, 'tieP'); F.lump('tieP', 1e-4)
        br = [n for n in F.n if (n.startswith('bb>') or n in ('bb', 's+0.000')) and abs(F.n[n][1]) < 1e-9 and abs(F.n[n][2]) < 2e-3]
        nb = min(br, key=lambda n: abs(F.n[n][0]-xt))
        # fix (1b): the spring must join COINCIDENT nodes (Frame.spring has no offset; an offset spring resists rigid-body rotation and gave
        # spurious 2.8 / 15 Hz 'rigid' modes and GM 1.0 in the first c72 run, kept as c72_offsetbug.json).  tieB sits at tieP and is linked to the bridge node.
        F.node('tieB', (xt, 0.0, 0.0074)); _link(F, nb, 'tieB'); F.lump('tieB', 1e-4)
        F.spring('tieP', 'tieB', (kx, ky, kz), 'tie')
    return mod


def hubj(s):
    def mod(F, kind): F.se = [(n_, K_*s, g_) for (n_, K_, g_) in F.se]
    return mod


def full(*extra):
    return X.chain(S.mod_all, *extra)


VAR = {
 'Ty 2e4': full(tie(2e4)), 'Ty 1e5': full(tie(1e5)), 'Ty 5e5': full(tie(5e5)),
 'Tyz 2e4': full(tie(2e4, 2e4)), 'Tyz 1e5': full(tie(1e5, 1e5)), 'Tyz 5e5': full(tie(5e5, 5e5)),
 'Tz 1e5': full(tie(0.0, 1e5)), 'HJ x2': full(hubj(2.0)),
}
for k, m in VAR.items():
    for pos, x in (('fly', S.X_FLY), ('fwd', S.X_FWD)):
        X.reg('B %s | K0 | %s' % (k, pos), 'tie', '', cfg=[S.cfg(0.40)], pack=dict(x=x), mod=m, detail=True, over=KW['over'])

# ---- phase 1b C: best structural change = tie ky = kz = 1e6 N/m (from tiescan.txt); full 72 at both positions
TIE = 1e6
CF1 = [S.cfg(0.40, 1.0, tag=' K0'), S.cfg(0.15, 0.8, tag=' K6'), S.cfg(0.10, 0.8, tag=' K6 z0.10'), S.cfg(0.20, 0.8, tag=' K6 z0.20'),
       S.cfg(0.30, 0.8, tag=' K6 z0.30'), S.cfg(0.40, 0.8, tag=' K6 z0.40'), S.cfg(0.15, 0.72, tag=' K6 f x0.9'), S.cfg(0.15, 0.88, tag=' K6 f x1.1')]
for pos, x in (('fly', S.X_FLY), ('fwd', S.X_FWD)):
    X.reg('C tie1e6 | %s' % pos, 'tie', '', cfg=CF1, pack=dict(x=x), mod=full(tie(TIE, TIE)), detail=True, over=KW['over'])
    for s_ in (0.5, 2.0):
        X.reg('C tie%.0e K6 | %s' % (TIE*s_, pos), 'tie', '', cfg=[S.cfg(0.15, 0.8, tag=' K6')], pack=dict(x=x), mod=full(tie(TIE*s_, TIE*s_)), detail=True, over=KW['over'])
# budget cut (1b): robustness rows at the governing flying position only; forward stop runs K0 and K6
X.reg('C tie1e6 K0K6 | fwd', 'tie', '', cfg=CF1[:2], pack=dict(x=S.X_FWD), mod=full(tie(TIE, TIE)), detail=True, over=KW['over'])
