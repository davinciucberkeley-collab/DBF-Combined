"""T-133 candidates (phase-1 screen).  Base = fin13 as drawn (t133_s13.py, both model fixes), CAD read with A_FC_SOFT=0 + mount lump.
Each candidate is registered twice: '<id> fwd' (pack centre CAD x -37 mm, forward stop) and '<id> fly' (x -8 mm, aft stop = flying).
cfg(z, ft_scale, node): z = FC-mount damping ratio (translation and rotation filters), ft_scale = all six mount frequencies x s (fin13: 39/40/39 Hz, 95/155/95 Hz), node = FE FC node.
Structural zeta (0.5 % / 1 %), sweep 6,000-11,415 rpm and the 72-case set are unchanged."""
import t133_s13 as S
X = S.X
KW = dict(mod=S.mod_all, detail=True, over=dict(arm_tube=(0.010, 0.008)))
CANDS = {
 'K0 baseline fin13 (Sorbothane 30, zeta 0.40)': [S.cfg(0.40)],
 'K1 FC at spar centre s+0.000': [S.cfg(0.40, node='s+0.000')],
 'K2 FC at s+0.150': [S.cfg(0.40, node='s+0.150')],
 'K3 mount f x0.8, zeta 0.40': [S.cfg(0.40, 0.8)],
 'K4 mount f x0.7, zeta 0.40': [S.cfg(0.40, 0.7)],
 'K5 mount f x1.0, zeta 0.15': [S.cfg(0.15, 1.0)],
 'K6 mount f x0.8, zeta 0.15': [S.cfg(0.15, 0.8)],
 'K7 mount f x0.8, zeta 0.20': [S.cfg(0.20, 0.8)],
 'K8 mount f x0.7, zeta 0.20': [S.cfg(0.20, 0.7)],
 'K9 mount f x0.9, zeta 0.15': [S.cfg(0.15, 0.9)],
}
for k, c in CANDS.items():
    X.reg(k + ' | fwd', 'screen', '', cfg=c, pack=dict(x=S.X_FWD), **KW)
    X.reg(k + ' | fly', 'screen', '', cfg=c, pack=dict(x=S.X_FLY), **KW)

# finalists, full 72 cases (cfg labels carry the tag):
#   K6 = mount f x0.8, zeta 0.15 (recommended candidate); K7 = mount f x0.8, zeta 0.20;
#   risk rows on K6: zeta 0.30 (pad damping higher than assumed), f x0.9 / x1.1 of the K6 design (= x0.72 / x0.88 of fin13), zeta 0.10 (lower damping, GM side)
FIN = [S.cfg(0.15, 0.8, tag=' K6'), S.cfg(0.20, 0.8, tag=' K7'), S.cfg(0.30, 0.8, tag=' K6 risk zeta0.30'),
       S.cfg(0.15, 0.72, tag=' K6 risk f x0.9'), S.cfg(0.15, 0.88, tag=' K6 risk f x1.1'), S.cfg(0.10, 0.8, tag=' K6 risk zeta0.10')]
X.reg('FIN | fwd', 'final', '', cfg=FIN, pack=dict(x=S.X_FWD), **KW)
X.reg('FIN | fly', 'final', '', cfg=FIN, pack=dict(x=S.X_FLY), **KW)
