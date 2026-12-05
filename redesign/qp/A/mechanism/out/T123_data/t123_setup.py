"""T-123a (2026-12-04, AM-112): fin13 forced-response + gain-margin set with the pack at the FLYING (aft-stop) position.
Everything is the T-115 fin13 setup (t115_s13.py: mount model fc_layout_fin13.json, mod_all, cfg list), imported unchanged;
only the pack CG x of the candidate changes (same mechanism as the T-115 pack-move rows: t115_lib.py M3 rows, pack=dict(x=...)).
Pack x source: CAD common.py (redesign/qp/A/cad/amodel/common.py) lines 50-51 (T115_PACK_DX -0.008, PACK_X), 53 (TRIM 0.029 aft travel),
54 (TRIM_FWD 0.0); FE x = CAD x (t085_modes.py XP = 0.5 (PACK_X[0] + PACK_X[1])).  XP is read at import from the CAD (a_model), so it already
contains T115_PACK_DX.  As in the M3 pack-move rows the pad nodes follow the pack, the hub-collar patch (collar_x, collar_A) stays at the drawn value (EST)."""
import os, sys
T115 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'T115_data'))
sys.path.insert(0, T115)
import t115_lib as X
import t115_extra  # noqa
import t115_s5  # noqa
import t115_s13 as S13  # registers the fin13 candidate exactly as run on 2026-12-02 (pack x = XP - 8e-3)
F13 = 'F13 as drawn: arms 10x8, pack -8 mm, INCLINED (focalised) Sorbothane-30 pads, T-carrier, cups / doublers'
XP = X.T.XP; TRIM = X.T.m.TRIM
X_FWD_CAD = XP                 # CAD forward stop (pack centre), PACK_X incl. T115_PACK_DX
X_FLY = XP + TRIM              # aft stop = flying position
kw = dict(cfg=S13._cf, mod=S13.mod_all, detail=True, over=dict(arm_tube=(0.010, 0.008)))
X.reg('T123 fwd stop CAD: pack x = XP (CAD forward stop)', 'check', 'fin13 with the pack at the CAD forward-stop centre', pack=dict(x=X_FWD_CAD), **kw)
X.reg('T123 flying: pack x = XP + TRIM (aft stop)', 'check', 'fin13 with the pack at the aft stop (flying position)', pack=dict(x=X_FLY), **kw)
