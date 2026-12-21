"""stage-2 combination candidates (registered in X.CANDS).  Subtract / modify first, then the smallest mass add (AM-104)."""
import t115_lib as X
for arms, tag in (((0.010, 0.008), '10x8'), (((0.009, 0.007)), '9x7')):
    for dm in (100, 200, 300):
        X.reg('C1 arms %s + %d g at the hub' % (tag, dm), 'subtract+add', 'arms strength rows + hub mass', over=dict(arm_tube=arms), mod=X.lump_hub(dm))
X.reg('C2 arms 9x7 + pack moved -10 mm', 'subtract+rearrange', 'arms rows, CG', over=dict(arm_tube=(0.009, 0.007)), pack=dict(x=X.T.XP-10e-3))
X.reg('C3 arms 9x7 + hub joint x0.5', 'subtract+modify', 'arms rows, hub joint not designed', over=dict(arm_tube=(0.009, 0.007)), mod=lambda F, kind: setattr(F, 'se', [(n_, K_*0.5, g_) for (n_, K_, g_) in F.se]))
X.reg('C4 arms 9x7 + bridge z x0.5', 'subtract+modify', 'arms rows, bridge section not designed', over=dict(arm_tube=(0.009, 0.007)), mod=lambda F, kind: X.L.edit_bridge(F, 'main', fIy=0.5))
for fi in (20.0, 30.0, 45.0):
    for zi in (0.3, 0.5):
        X.reg('I%g z%g FC isolator %g Hz zeta %g at s+0.075 (info, beyond the brief zeta 0.1)' % (fi, zi, fi, zi), 'modify', 'isolator zeta %g is an EST of a damped foam / elastomer mount; not in the brief' % zi, cfg=[('iso%gz%g@0.075' % (fi, zi), 's+0.075', fi, zi)])
for fi in (20.0, 45.0):
    X.reg('C5 arms 9x7 + isolator %g Hz zeta 0.3 at s+0.075' % fi, 'subtract+modify', 'arms rows + isolator', over=dict(arm_tube=(0.009, 0.007)), cfg=[('iso%gz0.3@0.075' % fi, 's+0.075', fi, 0.3)])
# stage 3 (not yet run): best subtract + rearrange + isolator
for fi in (20.0, 30.0, 45.0):
    X.reg('C6 arms 9x7 + pack -10 mm + isolator %g Hz zeta 0.3 at s+0.075' % fi, 'subtract+rearrange+modify', 'arms rows, CG, isolator zeta 0.3 EST', over=dict(arm_tube=(0.009, 0.007)), pack=dict(x=X.T.XP-10e-3), cfg=[('iso%gz0.3@0.075' % fi, 's+0.075', fi, 0.3)])
X.reg('C6r arms 9x7 + pack -10 mm + isolator 20 Hz zeta 0.1 at s+0.075', 'subtract+rearrange+modify', 'brief zeta 0.1', over=dict(arm_tube=(0.009, 0.007)), pack=dict(x=X.T.XP-10e-3), cfg=[('iso20z0.1@0.075', 's+0.075', 20.0, 0.1)])
# conductor 2026-12-02 (T-115 resume): isolator damping margin of the C6 design
for fi in (30.0, 45.0):
    for zi in (0.15, 0.2):
        X.reg('C6z arms 9x7 + pack -10 mm + isolator %g Hz zeta %g at s+0.075' % (fi, zi), 'subtract+rearrange+modify', 'isolator zeta margin', over=dict(arm_tube=(0.009, 0.007)), pack=dict(x=X.T.XP-10e-3), cfg=[('iso%gz%g@0.075' % (fi, zi), 's+0.075', fi, zi)])
# conductor 2026-12-02: 9x7 tube not sold in the US (knowledge/vibration-flutter-parts-2026-12-02.md); RMRC 10x8 variant of C6
for fi, zi in ((30.0, 0.3), (30.0, 0.2), (45.0, 0.3)):
    X.reg('C6b arms 10x8 + pack -10 mm + isolator %g Hz zeta %g at s+0.075' % (fi, zi), 'subtract+rearrange+modify', 'RMRC 10x8 tube', over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=X.T.XP-10e-3), cfg=[('iso%gz%g@0.075' % (fi, zi), 's+0.075', fi, zi)])

# ---------------- stage 3-4 (conductor brief 2026-12-02): C6 base = arms 9x7 + pack -10 mm + FC isolator 30 Hz zeta 0.3 at s+0.075
C6 = 'C6 arms 9x7 + pack -10 mm + isolator 30 Hz zeta 0.3 at s+0.075'
BASE6 = dict(over=dict(arm_tube=(0.009, 0.007)), pack=dict(x=X.T.XP-10e-3))
MP = X.PACK_G0*1e-3 - 13.3e-3          # pack cell mass kg (pack incl. tray 295.7 g - tray CGE-008 13.3 g)
_ORDER = ['pad soft', 'pad nom (50A', 'pad stiff (70A, E 5.52, zm 108), tray 24', 'pad nom, K', 'pad stiff (70A, E 5.52, zm 108), tray 112', 'rigid+rot']


def pad_variants(fb, kmults=(0.6, 1.0, 1.6), widths=(0.024, 0.112)):
    """pack on a tuned soft mount: pad modulus set so the whole-pad bounce (z, unenhanced) is fb Hz at the nominal stiffness (T-085 levers pk_iso rule k = m (2 pi f)^2, E = k t / A, A 3.0e-3 m2, t 1.0 mm);
    bounds = stiffness x0.6 / 1.0 / 1.6 (elastomer lot / temperature / preload, EST) x tray root width 24 / 112 mm; mapped onto the 6 pad-case names so the 24-group set keeps its size."""
    k0 = MP*(2*X.math.pi*fb)**2; vs = [(km, w) for w in widths for km in kmults]
    out = {}
    for nm, (km, w) in zip(L_PADS(), vs):
        out[nm] = dict(pad_E=k0*km*1.0e-3/3.0e-3, pad_t=1.0e-3, z_mult=1.0, w=w)
    return out


def L_PADS(): return X.L.PAD_NAMES


def reg2(name, rung, note, cfg, **kw): X.reg(name, rung, note, cfg=cfg, **kw)


ISO30 = ('iso30z0.3@0.075', 's+0.075', 30.0, 0.3)
ISO30D = ('iso30z0.3+pad zeta@0.075', 's+0.075', 30.0, 0.3, dict(zpad=0.3))
for fb in (40.0, 60.0):
    reg2('PM%g C6 + pack soft mount bounce %g Hz (zeta 0.3 credited / not)' % (fb, fb), 'modify', 'pack mount: elastomer pad swapped for a tuned soft mount; EST stiffness; pad damping Sorbothane class only if credited', [ISO30, ISO30D], pad_map=pad_variants(fb), **BASE6)


# ---- fast D-185 screens (cfg = [], no GM / forced): levers on top of C6 (arms 9x7 + pack -10 mm), 'screen' groups
def lump_spar(dm_g):
    def mod(F, kind):
        ys = sorted(n for n in F.n if n.startswith('s') and '>' not in n and n[1] in '+-')
        for n in ys: F.lump(n, dm_g*1e-3/len(ys))
    return mod
def lump_node(node, dm_g):
    def mod(F, kind): F.lump(node, dm_g*1e-3)
    return mod
def hubj(f): return lambda F, kind: setattr(F, 'se', [(n_, K_*f, g_) for (n_, K_, g_) in F.se])
def Q(name, cfg=None, **kw):
    d = dict(BASE6); d['over'] = dict(d['over']); ov = kw.pop('over', {}); d['over'].update(ov); d.update(kw)
    X.reg(name, 'screen', 'T-115 stage 3 lever screen', cfg=cfg if cfg is not None else [], **d)
Q('Q0 C6 base, no isolator (D-185 only)')
Q('Q1 C6 -35 g at the wing spar nodes', mod=lump_spar(-35))
Q('Q2 C6 -35 g at the centre node', mod=lump_node('s+0.000', -35))
Q('Q3 C6 -35 g at the hub', mod=lump_node('hub', -35))
Q('Q4 C6 arm modulus x1.15', over=dict(arm_E_scale=1.15))
Q('Q5 C6 hub joint x1.5', mod=hubj(1.5))
Q('Q6 C6 hub joint x0.7', mod=hubj(0.7))
Q('Q7 C6 bridge z-bending x1.5', mod=lambda F, kind: X.L.edit_bridge(F, 'main', fIy=1.5))
Q('Q8 C6 arm length x0.9', over=dict(arm_len_scale=0.9))
Q('Q9 C6 +35 g at the hub', mod=lump_node('hub', 35))


# ---- roll-GM screen (stage 3 item 2): isolator frequency / position / rotational parameters / roll gain scale on C6, petg + al6061 hub, nominal cell, pad nom
_cf = []
for pos in ('s+0.000', 's+0.075', 's+0.150', 'hub'):
    for fi in (20.0, 30.0, 45.0, 60.0):
        _cf.append(('p%s f%g' % (pos, fi), pos, fi, 0.3))
for fr, zr in ((45.0, 0.3), (60.0, 0.3), (-1, 0.3), (30.0, 0.15), (30.0, 0.6)):
    _cf.append(('rot f30 trans, rot f%g z%g @0.075' % (fr, zr), 's+0.075', 30.0, 0.3, dict(frot=fr, zrot=zr)))
for gs in (0.8, 0.6):
    _cf.append(('CONTROL roll gain x%g, iso30 @0.075' % gs, 's+0.075', 30.0, 0.3, dict(gscale={'rll': gs})))
X.reg('R5 roll-GM screen on C6', 'modify', 'isolator position / frequency / rotational stiffness-damping; roll gain rows are a control change (SITL re-check A-P11)', cfg=_cf, detail=False, **BASE6)


# ---- stage 3 item 3: small mass SUBTRACTIONS (band top 323.2 Hz at 1.905 kg; the 322 Hz kd mode needs band top < ~321 -> about -20 g) from places away from the hub
def lump_nodes(nodes, dm_g):
    def mod(F, kind):
        for n in nodes: F.lump(n, dm_g*1e-3/len(nodes))
    return mod
Q('Y1 C6 -20 g at the spar tips (+-0.450)', mod=lump_nodes(['s-0.450', 's+0.450'], -20))
Q('Y2 C6 -20 g at the fin roots', mod=lump_nodes(['f+1r', 'f-1r'], -20))
Q('Y3 C6 -20 g spread over the outer spar (|y| >= 0.285)', mod=lump_nodes(['s-0.450', 's-0.380', 's-0.300', 's-0.285', 's+0.285', 's+0.300', 's+0.380', 's+0.450'], -20))
Q('Y4 C6 -10 g at the spar tips', mod=lump_nodes(['s-0.450', 's+0.450'], -10))


# ---- stage 4 best combination: C7 = arms 9x7 + pack -10 mm + 20 g off the outer wing (|y| >= 0.285) + FC mount (translation 30 Hz zeta 0.3 at s+0.075, rotation 60 Hz zeta 0.3); net -36.7 g
_Y3 = ['s-0.450', 's-0.380', 's-0.300', 's-0.285', 's+0.285', 's+0.300', 's+0.380', 's+0.450']
X.reg('C7 arms 9x7 + pack -10 mm + 20 g off outer wing + FC mount 30 Hz trans / 60 Hz rot zeta 0.3', 'subtract+rearrange+modify', 'arms rows, CG, wing tip mass (not designed), FC mount with rotational mode 2x translational (EST)',
      cfg=[('mount t30 r60 z0.3@0.075', 's+0.075', 30.0, 0.3, dict(frot=60.0, zrot=0.3)), ('mount t30 r45 z0.3@0.075', 's+0.075', 30.0, 0.3, dict(frot=45.0, zrot=0.3)), ('iso60 z0.3@0.075', 's+0.075', 60.0, 0.3)],
      mod=lump_nodes(_Y3, -20), nmodes=150, detail=True, **BASE6)
X.reg('C7b same, FC mount rotation frequency sweep', 'subtract+rearrange+modify', 'as C7; rotational mode of the FC mount 80 / 100 Hz / rigid in rotation',
      cfg=[('mount t30 r80 z0.3@0.075', 's+0.075', 30.0, 0.3, dict(frot=80.0, zrot=0.3)), ('mount t30 r100 z0.3@0.075', 's+0.075', 30.0, 0.3, dict(frot=100.0, zrot=0.3)), ('mount t30 rot rigid@0.075', 's+0.075', 30.0, 0.3, dict(frot=-1)),
           ('mount t30 r60 z0.6@0.075', 's+0.075', 30.0, 0.3, dict(frot=60.0, zrot=0.6))],
      mod=lump_nodes(_Y3, -20), nmodes=150, detail=True, **BASE6)
