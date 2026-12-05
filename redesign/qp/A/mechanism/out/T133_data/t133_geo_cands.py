"""T-133 1c: geometry candidates for an ordinary silicone (Shore 20A, E 0.73 MPa by Gent, EST) four-pad inclined mount.
Six mount frequencies from t133_geo.geo (model_inc); rotations scaled by the fin13 ratio layout-json / model_inc (rx, rz x 94.51/97.53, ry x 155.43/166.25)
so they sit on the same basis as the fin13 cfg.  cfgx(z, f6, tag): translation (x, y, z) -> SDOF transmissibility, rotation (rx, ry, rz) -> gyro filter, damping z both."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t133_cands as C
import t133_geo as G
S = C.S; X = C.X; KW = C.KW
E20 = 0.73e6
RX, RY = 94.508/97.533, 155.434/166.250


def f6(dx, phi, E=E20, ft=31.0):
    xs = (0.067-dx/2, 0.067+dx/2); s = G.size_for(ft, xs=xs, phi=phi, E=E); f, mc = G.geo(xs=xs, phi=phi, s=s, E=E)
    return dict(x=f['x'], y=f['y'], z=f['z'], rx=f['rx']*RX, ry=f['ry']*RY, rz=f['rz']*RX, s_mm=s*1e3, dx=dx, phi=phi, car_g=mc)


def cfgx(z, f, tag, sc=1.0):
    fd = dict(pit=f['ry']*sc, rll=f['rx']*sc, yaw=f['rz']*sc); fi = (f['x']*sc, f['y']*sc, f['z']*sc)
    return ('geo zeta%g%s f_trans %s f_rot %s@s+0.075' % (z, tag, '/'.join('%.1f' % v for v in fi), '/'.join('%.0f' % fd[k] for k in ('rll', 'pit', 'yaw'))), 's+0.075', fi, z, dict(frot=fd, zrot=z))


GEOS = {'G1 dx120 phi35': f6(0.120, 35.26), 'G3 dx120 phi50': f6(0.120, 50.0), 'G5 dx120 phi42': f6(0.120, 42.0)}
ZS = (0.035, 0.07, 0.10, 0.14)
for g, f in GEOS.items():
    for pos, x in (('fly', S.X_FLY), ('fwd', S.X_FWD)):
        X.reg('A %s | %s' % (g, pos), 'geo', '', cfg=[cfgx(z, f, ' ' + g.split()[0]) for z in ZS], pack=dict(x=x), **KW)
# mixed: 2 Sorbothane 30 + 2 silicone 20A on diagonal posts, pads sized to equal stiffness -> same frequencies; zeta_eff = (eta_sor + eta_sil) / 4
for pos, x in (('fly', S.X_FLY), ('fwd', S.X_FWD)):
    X.reg('A MIX G3 | %s' % pos, 'geo', '', cfg=[cfgx(0.22, GEOS['G3 dx120 phi50'], ' MIX sil0.07'), cfgx(0.24, GEOS['G3 dx120 phi50'], ' MIX sil0.15')], pack=dict(x=x), **KW)
if __name__ == '__main__':
    for g, f in GEOS.items(): print(g, {k: round(v, 2) for k, v in f.items()})

# ---- 1c B: full 72 at both stops for G1 (dx 120) and G6 (dx 140), phi 35.26 (translation isotropic, z stays at 31 Hz; steeper phi raised f_z and failed the sweep)
GEOS['G6 dx140 phi35'] = f6(0.140, 35.26)
for g in ('G1 dx120 phi35', 'G6 dx140 phi35'):
    f = GEOS[g]; t = ' ' + g.split()[0]
    rows = [cfgx(z, f, t) for z in (0.035, 0.07, 0.10, 0.14, 0.20)] + [cfgx(0.035, f, t + ' f x0.9', 0.9), cfgx(0.14, f, t + ' f x1.1', 1.1)]
    for pos, x in (('fly', S.X_FLY), ('fwd', S.X_FWD)):
        X.reg('B %s | %s' % (g, pos), 'geo', '', cfg=rows, pack=dict(x=x), **KW)
