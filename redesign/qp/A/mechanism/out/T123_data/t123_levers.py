"""T-123a lever SCREEN at the flying pack position (nominal group: nominal cell, 6061 hub, 50A pad / tray 24, kd / nom / hi), levers catalogued in T115_report.md, no mass added (AM-104):
 L1 modify: softer FC mount, all mount frequencies x0.8 (smaller pad section; T115_report 5.3 / T115_impl E1 sensitivity family), zeta 0.40;
 L2 rearrange: FC at the s+0.150 node (T115_report 5.4 FC station sweep), mount as fin13;
 L3 rearrange: pack on the opposite face of the tray, z mirrored (T115_report M4), at the flying x."""
import t123_setup as SU
X = SU.X; S13 = SU.S13
kw = dict(mod=S13.mod_all, detail=True, over=dict(arm_tube=(0.010, 0.008)))
X.reg('L0 flying baseline (nominal group)', 'check', '', cfg=[S13.cfg(0.40)], pack=dict(x=SU.X_FLY), **kw)
X.reg('L1 flying + FC mount f x0.8', 'modify', '', cfg=[S13.cfg(0.40, 0.8, tag=' f x0.8')], pack=dict(x=SU.X_FLY), **kw)
X.reg('L2 flying + FC at s+0.150', 'rearrange', '', cfg=[S13.cfg(0.40, node='s+0.150')], pack=dict(x=SU.X_FLY), **kw)
X.reg('L3 flying + pack on the opposite tray face', 'rearrange', '', cfg=[S13.cfg(0.40)], pack=dict(x=SU.X_FLY, z=2*0.0074-X.T.ZP), **kw)
