"""Build the Explorer "Simulations" view from the physics-rerun results and inject it into app.html.

    python -I redesign/site/make_sims_view.py && python -I redesign/site/make_index.py

Reads redesign/qp/A/mechanism/out/T097_results.json (AR-014 landing, AR-015 SITL; T-097, 2026-11-23) and, when it
exists, T098_results.json (T-098 landing decision). Copies the plots into site/assets/sims/. The view sits between the
markers <!-- sims-view:begin --> / <!-- sims-view:end --> in app.html; everything between them is regenerated.
"""
import html, importlib.util, json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'redesign', 'qp', 'A', 'mechanism', 'out')
GH = 'https://github.com/davinciucberkeley-collab/DBF-Combined/blob/redesign/v1/'
BEGIN, END = '<!-- sims-view:begin', '<!-- sims-view:end -->'

e = html.escape
_sp = importlib.util.spec_from_file_location('make_replays_view', os.path.join(HERE, 'make_replays_view.py'))
_rv = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_rv)
replays_html, replays_manifest = _rv.build()      # copies the sims3d data to assets/sims3d/ and writes its manifest
def link(path, text=None):
    return '<a class="ds-link" href="%s%s" target="_blank" rel="noopener">%s</a>' % (GH, path, e(text or path.split('/')[-1]))
def badge(ok):
    if ok is None: return '<span class="ds-tag">info</span>'
    return '<span class="ds-badge" data-status="%s">%s</span>' % (('CHECKED', 'PASS') if ok else ('FAIL', 'FAIL'))
def num(v, f='%.2f'):
    return '&mdash;' if v is None else (f % v)

t97 = json.load(open(os.path.join(OUT, 'T097_results.json'), encoding='utf-8'))
t98p = os.path.join(OUT, 'T098_results.json')
t98 = json.load(open(t98p, encoding='utf-8')) if os.path.exists(t98p) else None

# plots
dst = os.path.join(HERE, 'assets', 'sims'); os.makedirs(dst, exist_ok=True)
plots = []
for sub in ('T109_plots', 'T097_plots', 'T098_plots'):      # T109_plots: the current landing basis (D-267, X1)
    d = os.path.join(OUT, sub)
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.lower().endswith(('.png', '.svg')):
                shutil.copyfile(os.path.join(d, f), os.path.join(dst, f))
                if f.lower().endswith(('-dark.png', '-light.png')):
                    if f.lower().endswith('-dark.png'): plots.append((sub, f[:-9] + '.png'))      # X1: themed pair, listed once by its base name
                elif not os.path.exists(os.path.join(d, f[:-4] + '-dark.png')): plots.append((sub, f))   # old single PNG, only when no themed pair exists

LIM = dict(stroke_mm=('<=', 20.0), n_g=('<=', 12.0), tilt_deg=('<=', 3.0), rib_rf=('>=', 1.0))
def ok(k, v):
    op, lim = LIM[k]
    return v <= lim if op == '<=' else v >= lim

def landing_table(run):
    rows = []
    for name, c in run['cases'].items():
        cells, allok = [], True
        for k, f in (('stroke_mm', '%.1f'), ('n_g', '%.2f'), ('tilt_deg', '%.1f'), ('rib_rf', '%.2f')):
            good = ok(k, c[k]); allok &= good
            cells.append('<td class="val">%s%s</td>' % ('<b>' + f % c[k] + '</b>' if not good else f % c[k], ''))
        rows.append('<tr><td class="first">%s</td>%s<td class="val">%.1f</td><td>%s</td></tr>' % (e(name), ''.join(cells), c['side_N'], badge(allok)))
    return ('<div class="scroll"><table class="ds-table"><thead><tr><th>Touchdown case</th><th>Foam stroke, mm (&le; 20)</th>'
            '<th>Peak load, g (&le; 12)</th><th>End tilt, &deg; (&le; 3)</th><th>Fin-rib root strength ratio (&ge; 1.0)</th>'
            '<th>Side load per foot, N</th><th>Result</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')

L = t97['landing_raw']; S = t97['sitl_raw']
p30, p45 = L['cad_1881_p30'], L['cad_1881_p45']
tip = p30['static']['tip_narrow_edge_toward_cg']
n30 = sum(1 for c in p30['cases'].values() if all(ok(k, c[k]) for k in LIM))
n45 = sum(1 for c in p45['cases'].values() if all(ok(k, c[k]) for k in LIM))

def sitl_row(label, key, f, limit, judge):
    vals = [S[t][key] for t in ('T097_Z5', 'T097_Z5_lua')]
    good = None if judge is None else all(judge(v) for v in vals)
    return '<tr><td class="first">%s</td>%s<td>%s</td><td>%s</td></tr>' % (
        label, ''.join('<td class="val">%s</td>' % (f % v) for v in vals), limit, badge(good))

sitl = ''.join([
    sitl_row('Highest climb during the transition, m', 'alt_max_gain', '%.1f', 'under 60', lambda v: v < 60),
    sitl_row('Peak altitude, m (start 50 m)', 'alt_peak_abs', '%.1f', 'under 110', lambda v: v < 110),
    sitl_row('Time to 1.3 &times; stall speed (17.75 m/s: rho 1.20, CLmax 0.75 estimate, 1.881 kg), s', 't_to_1.3Vs_s', '%.1f', '15 or less', lambda v: v <= 15),
    sitl_row('Longest run at the motor cap, s', 't_cap_run_s', '%.1f', '1 or less', lambda v: v <= 1),
    sitl_row('Elevon pitch use, share of &plusmn;15&deg;', 'pitch_use_15', '%.2f', '0.60 or less', lambda v: v <= 0.60),
    sitl_row('Elevon pitch use, share of &plusmn;20&deg; (information only)', 'pitch_use_20', '%.2f', 'not a pass line (D-244, D-245)', None),
    sitl_row('Elevon pitch use, share of &plusmn;25&deg; (information only)', 'pitch_use_25', '%.2f', 'not a pass line', None),
    sitl_row('Peak pack current, A', 'I_pack_peak_A', '%.1f', 'reported', None),
    sitl_row('Cruise speed at the end, m/s', 'V_end', '%.1f', '1.3 &times; stall 17.75 (A-P6, already failing)', lambda v: v >= 17.75),
    '<tr><td class="first">Touchdown sink speed after the back-transition, m/s</td>%s<td>1.2 or less, no tip-over</td><td>%s</td></tr>' % (
        ''.join('<td class="val">%.2f</td>' % S[t]['landing']['sink_peak_last1s_ms'] for t in ('T097_Z5', 'T097_Z5_lua')),
        badge(all(S[t]['landing']['sink_peak_last1s_ms'] <= 1.2 and not S[t]['landing']['tipped_over'] for t in ('T097_Z5', 'T097_Z5_lua')))),
])

def fig(sub, f, alt, cap):
    """Figure card: border, caption under it. Themed pair (X1): <picture> follows the system theme, and site.js swaps
    the <img> src when the site's own theme toggle (data-theme on <html>) changes. Falls back to the single PNG."""
    base = f[:-4]
    srcpath = '<span class="ds-source">' + e('qp/A/mechanism/out/%s/%s' % (sub, base)) + '-dark|light.png</span>'
    if os.path.exists(os.path.join(dst, base + '-dark.png')) and os.path.exists(os.path.join(dst, base + '-light.png')):
        img = ('<picture><source srcset="assets/sims/%s-dark.png" media="(prefers-color-scheme: dark)">'
               '<img class="themed-plot" src="assets/sims/%s-light.png" data-dark="assets/sims/%s-dark.png" data-light="assets/sims/%s-light.png" '
               'style="background:transparent" alt="%s" loading="lazy"></picture>') % (base, base, base, base, e(alt))
        return '<figure class="fea-fig">%s<figcaption>%s %s</figcaption></figure>' % (img, cap, srcpath)
    return '<figure class="fea-fig"><img src="assets/sims/%s" alt="%s" loading="lazy"><figcaption>%s %s</figcaption></figure>' % (
        f, e(alt), cap, '<span class="ds-source">' + e('qp/A/mechanism/out/%s/%s' % (sub, f)) + '</span>')

t98html = ''
if t98:
    R = t98.get('rows', [])
    def worst(prefix):
        out = {}
        for r in R:
            if r['case'].startswith(prefix + '/'):
                out[r['case'].split('/')[1]] = ([float(x) for x in str(r['value']).split(' / ')], r['pass'])
        return out
    LIMS = [('<=', 20), ('<=', 12), ('<=', 3.0), ('>=', 1.0)]
    def wcells(v, lims=LIMS):
        return ''.join('<td class="val">%s</td>' % (('<b>%s</b>' if not (x <= L if op == '<=' else x >= L) else '%s') % f)
                       for x, (op, L), f in zip(v, lims, ('%.1f' % v[0], '%.2f' % v[1], '%.2f' % v[2], '%.2f' % v[3])))
    # joint grid: plateau x damping, 20 mm stroke, drawn rib
    grid = {}
    for k, (v, g) in worst('plateau_sweep_rib25x23').items():
        grid.setdefault(float(k[:-1]), {})[0.05] = g
    for pre in ('zeta_grid_rib25x23', 'zeta_sensitivity_rib25x23'):
        for k, (v, g) in worst(pre).items():
            fp, z = k.split('N_zeta'); grid.setdefault(float(fp), {})[float(z)] = g
    zs = sorted({z for d in grid.values() for z in d})
    def cell(fp, z):
        g = grid[fp].get(z)
        if g is None: return '<td class="val">&middot;</td>'
        if g and fp > 39.0: return '<td class="val">pass*</td>'
        if g and 37.5 <= fp <= 39.0 and 0.02 <= z <= 0.05: return '<td class="val"><b>PASS</b></td>'
        return '<td class="val">%s</td>' % ('pass' if g else 'fail')
    grows = ''.join('<tr><td class="first">%g N</td>%s</tr>' % (fp, ''.join(cell(fp, z) for z in zs)) for fp in sorted(grid))
    srows = ''.join('<tr><td class="first">%s</td>%s<td>%s</td></tr>' % (e(k.replace('N', ' N')), wcells(v), badge(g))
                    for k, (v, g) in worst('plateau_sweep_rib25x23').items())
    frows = ''.join('<tr><td class="first">%s</td>%s<td>%s</td></tr>' % (e(k.replace('N_zeta', ' N, damping ')), wcells(v, [('<=', 24)] + LIMS[1:]), badge(g))
                    for pre in ('fallback_24mm_stroke24_rib25x23', 'fallback_24mm_zeta_rib25x23') for k, (v, g) in worst(pre).items())
    chosen = {}
    for r in R:
        if r['case'].startswith('chosen_37.5N'):
            chosen.setdefault(r['case'].split('/', 1)[1], {})[r['metric']] = (r['value'], r['pass'])
    crows = ''
    for k, m in chosen.items():
        vals = [m.get(x, (None, None)) for x in ('foam stroke (mm)', 'peak load factor (g)', 'end tilt (deg)', 'rib-root RF (min over run)')]
        crows += '<tr><td class="first">%s</td>%s<td>%s</td></tr>' % (
            e(k), ''.join('<td class="val">%s</td>' % ('&mdash;' if v is None else v) for v, _ in vals), badge(all(g for _, g in vals if g is not None)))
    trows = ''.join('<tr><td class="first">%s</td><td class="val">%s&deg;</td><td>%s</td></tr>' % (e(r['case'].split(', ', 1)[1]), r['value'], badge(r['pass']))
                    for r in R if r['case'].startswith('A-P9'))
    prows = ''.join('<tr><td class="first">%s</td><td>%s</td><td class="val">%s</td><td>%s</td><td>%s</td></tr>' % (
        e(r['case']), e(r['metric']), e(str(r['value'])), e(str(r['limit'])), badge(r['pass']))
        for r in R if r.get('category') == 'flight dynamics')
    ZH = ''.join('<th>damping %g</th>' % z for z in zs)
    t98html = ('<h3 class="ds-h2" id="sims-t098">Landing fix (T-098, AR-016)</h3>'
               '<p class="use"><b>Result:</b> the landing passes all ten cases only if the pad foam is inside a narrow window. <span class="ds-badge" data-status="UNVERIFIED">UNVERIFIED</span></p><ul class="pts"><li>Crush force <b>37.5&ndash;39 N</b> per pad <i>and</i> damping ratio <b>0.02&ndash;0.05</b>, with the current 20 mm of usable crush and no CAD change.</li><li>The window is about <b>&plusmn;2 %</b>, tighter than real foam is likely to hold, so the foam coupon bench test (TP-3) decides.</li><li>Fallback if the foam misses it: a longer pad (36 mm, 24 mm usable) widens the window to <b>34.5&ndash;39 N</b> (&plusmn;6 %), but is a CAD change not yet made.</li></ul>'
               '<p class="use">Why the window has these edges:</p><ul class="pts"><li>Rib tube: the T-097 runs checked the fin rib at its old 14 &times; 12 mm size; on the drawn 25 &times; 23 mm tube (since D-226) the rib is never the limit.</li><li>Too soft or too lightly damped: bottoms out in the hard lean-and-drift case (stroke past 20 mm; where it hits the stop the jolt can pass 12 g).</li><li>Too firm or too heavily damped: passes 12 g on a hard straight landing.</li><li>The <b>39 N</b> upper edge is not from these tables: it is where the wing&rsquo;s rib cell, sized at 36 N in T-083, would reach its strength limit (found by scaling that result by force; an estimate, not a rerun).</li></ul>'
               '<h4>Which foams pass, 20 mm usable crush (worst of the ten cases)</h4>'
               '<div class="scroll"><table class="ds-table"><thead><tr><th>Crush force per pad</th>' + ZH + '</tr></thead><tbody>' + grows + '</tbody></table></div>'
               '<p class="use"><b>PASS</b>: inside the accepted window. pass*: the touchdown passes, but above the 39 N rib-cell cap. &middot;: not run.</p>'
               '<h4>Crush force sweep at damping 0.05, worst of the ten cases</h4>'
               '<div class="scroll"><table class="ds-table"><thead><tr><th>Crush force per pad</th><th>Stroke, mm (&le; 20)</th><th>Peak load, g (&le; 12)</th><th>End tilt, &deg; (&le; 3)</th><th>Rib strength ratio (&ge; 1.0)</th><th>Result</th></tr></thead><tbody>' + srows + '</tbody></table></div>'
               '<h4>At 37.5 N and damping 0.05: all ten cases</h4>'
               '<div class="scroll"><table class="ds-table"><thead><tr><th>Touchdown case</th><th>Stroke, mm</th><th>Peak load, g</th><th>End tilt, &deg;</th><th>Rib strength ratio</th><th>Result</th></tr></thead><tbody>' + crows + '</tbody></table></div>'
               '<h4>Fallback: 36 mm pad, 24 mm usable crush (CAD change not made)</h4><p class="use">Run with the feet at the current 30 mm-pad position. Review round 11 re-ran it at the 36 mm-pad position: the tightest case tilts 2.97&deg; against the 3&deg; limit, still a pass.</p>'
               '<div class="scroll"><table class="ds-table"><thead><tr><th>Foam</th><th>Stroke, mm (&le; 24)</th><th>Peak load, g (&le; 12)</th><th>End tilt, &deg; (&le; 3)</th><th>Rib strength ratio (&ge; 1.0)</th><th>Result</th></tr></thead><tbody>' + frows + '</tbody></table></div>'
               '<p class="use">Longer pads move the feet outboard and lower the static tip-over angle (target 30.5&deg;). The 36 mm pad keeps it by 0.10&deg; at the pad edge (29.81&deg; at the pad centre); the 40 mm pad of the T-083 analysis misses it. The shoe, fin tube, root fitting and rib cell were not re-checked on the longer pad.</p>'
               '<div class="scroll"><table class="ds-table"><thead><tr><th>Pad</th><th>Static tip-over, edge toward the CG</th><th>Result</th></tr></thead><tbody>' + trows + '</tbody></table></div>'
               '<h4>Elevon pitch use</h4>'
               '<p class="use">The pass line stays at 0.60 of &plusmn;15&deg;.</p><ul class="pts"><li>Since D-255 the adopted configuration (battery at the aft end of its slot, cruise 18 m/s, roll-rate cap 45&deg;/s) gives <b>0.59</b> worst of four, a pass on the line (section <a class="ds-link" href="#sims-t101">Elevon fix</a> below).</li><li>The &plusmn;20&deg; and &plusmn;25&deg; values are for information only.</li><li>A proposal to judge it on the &plusmn;20&deg; servo endpoint was withdrawn in review: it would have cut the reserve kept for roll and gusts from 16&deg; to 8&deg; without a derivation for this aircraft.</li></ul><details class="hist"><summary>History</summary><ul class="pts"><li>In these T-097 runs (C3 controls, 17 m/s, drawn CG) it failed at <b>0.651</b>.</li><li>Earlier figures were 0.69&ndash;0.79 (record).</li></ul></details>'
               '<div class="scroll"><table class="ds-table"><thead><tr><th>Run</th><th>Check</th><th>Value</th><th>Limit</th><th>Result</th></tr></thead><tbody>' + prows + '</tbody></table></div>'
               '<span class="ds-source">' + link('redesign/qp/A/mechanism/out/T098_results.json') + ' &middot; ' + link('redesign/qp/A/mechanism/out/T098_data/sweep_t098.py')
               + ' &middot; ' + link('docs/audits/2026-11-23-T098-landing-ladder.md') + ' &middot; params/CHANGE-LOG.md D-243, D-244, D-245 &middot; qp/A/TEST-PLAN-O4B.md TP-3</span>')
else:
    t98html = ('<h3 class="ds-h2" id="sims-t098">Landing fix (T-098)</h3><p class="use">Pending. A foam-plateau and pad sweep is being run '
               'on the current 25 &times; 23 fin-rib tube to pick a landing-pad setting that passes every case. The rib strength ratios above were '
               'computed on the older 14 &times; 12 rib tube that the landing script still assumed; the CAD has used 25 &times; 23 since D-226.</p>')

LAND_CUR = '<b>Landing, D-267 basis (record; current: 21.45 of 22 mm usable at 1.981 kg with 0.65 m/s of side drift, T-337): 1.918 kg, flying CG 26.87 mm, foam plateau 37.5 N, zeta 0.02.</b> Contact force on each foot over the first 0.6 s. Top: hard level landing, stroke 9.8 mm. Bottom: hard narrow lean with drift, stroke 19.8 mm against the 20 mm limit: both pass (all eight foam corners: T109_data/land_t109.txt).'
landplots = ''.join(fig(s, f, 'Landing simulation time history, %s' % f, LAND_CUR) for s, f in plots if f.startswith('landing_d267'))
landplots += ''.join(fig(s, f, 'Landing simulation time history, %s' % f, '<b>Record (T-097): soft foam (30 N), 1.881 kg, before D-262.</b> Contact force on each foot over the first 0.6 s. Top: the hard level landing (passes). Bottom: the hard narrow lean with drift, where one foot hits the stop at about 170 N (fails).') for s, f in plots if f.startswith('landing_30N'))
sitlplots = ''.join(fig(s, f, 'SITL transition time history, %s' % f, '<b>Transition flight, without Lua.</b> Altitude, airspeed, pitch and mean elevon over the first 60 s: pitch-over, cruise, then back-transition to hover. Red dashed lines: 0.60 &times; 15&deg;. The pitch-use line is judged from the start of the transition to the end of cruise (about 26 s); the flat &minus;13&deg; stretch after that is the back-transition, which has no elevon line.') for s, f in plots if f.startswith('sitl'))

landsum = ('<b>Landing passes only inside a narrow foam window</b> (crush force 37.5&ndash;39 N per pad and damping 0.02&ndash;0.05; T-098, below), which the foam bench test decides; a longer-pad fallback widens it. The first rerun (30 N and 45 N foam) failed %d and %d of 10 cases.' % (10 - n30, 10 - n45)) if t98 else ('<b>Landing does not yet pass:</b> on the soft foam (30 N per pad) %d of 10 touchdown cases pass, and on the stiff foam (45 N) %d of 10.' % (n30, n45))
view = '''%s (generated by redesign/site/make_sims_view.py from qp/A/mechanism/out/T097_results.json; do not edit) -->
<section class="view" id="sims" hidden>
  <div class="page">
<section class="c" id="sims-top">
  <header>
    <h1 class="sh-t">Simulations</h1>
    <p class="sh-meta">Physics simulations &middot; AR-014 / AR-015 &middot; T-097 &middot; %s</p>
    <p class="summary"><b>Latest round: 2026-12-25, 1.981 kg EST, flying CG 27.06 mm, neutral point 45.9 mm EST. 786 flights inside the flight card: 734 keep every line, 52 miss one or more. 26 of the 52 have an airspeed sensor that reads 20 %% low or worse, or is dead. The other 26: 9 in the turn margin by 1.3 %% at most, 3 where the script refused on purpose, 3 landings by hand without GPS, 3 break-offs in the same moment as the switch, 3 false misses of the judge, 2 break-offs after 10 s straight ahead, 2 by 0.05 s of motor time, 1 by 0.65 m of height. Each is named with its cause under "Every miss, one by one". Elevon pitch use 0.573 of 0.60, motors at 85 %% or more for 0.65 of 0.5 s while they steer, roll 1.05 of 1.7 s, highest point 78 of 100 m, farthest point in a normal flight 191 of 215 m. 756 automatic landings: none fell over, with the landing script. Without the script 13 of 40 did in 4 m/s of wind. Landing stroke 21.45 of 22 mm, directional stability (Cn_beta) 0.176. Table with every limit: docs/audits/2026-12-24-decision-fixes.md.</b></p><p class="use"><b>The 3-D replays and plots below are still the D-272 round (1.934 kg, CG 27.76 mm): the D-275 round exported no replay tracks, so none are shown under a D-275 label.</b> The SITL runner loads INS_HNTCH_* since D281_sims; the SITL plant has no structural vibration, so vibration rejection is covered by the gain-margin model and bench test TP-10b 7b.</p><ul class="pts"><li>Design state of what is shown below: each replay, table and plot carries its own label (D-272 current; D-267 and earlier are records). Landing and the tables were not re-run for D-274. The hover and transition cases were re-run with the D-274 A.param: worst elevon pitch use 0.55 against 0.60 (mechanism/out/T133_sitl.md).</li><li>At D-267 (1.918 kg, CG 26.87 mm) elevon pitch use in transition was <b>0.58</b> against 0.60, and the cruise gust case stayed off the stop, after the pack travel and pitch-setting changes of T-109; see <a class="ds-link" href="#sims-np">Neutral-point check</a>.</li><li>Hover wind, landing and directional stability re-run at CG 26.87 mm (D-267): <b>all pass</b>.</li><li>%s</li><li>The landing model alone does not tip the aircraft over (static tip-over angle of that round %.2f&deg;; now 30.74&deg;, needs 30&deg;). The autopilot did: after an automatic landing in wind it leaned the standing aircraft over until it fell. The landing script (D-294) cures that in the simulation; it is not tested on hardware.</li><li>These are calculations, not tests: the foam and pad friction are estimates until the bench tests.</li></ul><details class="hist"><summary>History</summary><ul class="pts"><li>Round before it (AM-077, 2026-11-30, D-264): every simulation re-run at 1.918 kg (estimate), NP 38.2 mm, flying CG 24.16 mm; all passed at that NP (elevon pitch use 0.43 against 0.60, landing stroke 17.53 mm against 20 mm): see <a class="ds-link" href="#sims-am077">the AM-077 section</a>.</li><li>The T-097 runs below are the earlier record (1.881 kg, CG 22.05 mm): transition flight passed every line except elevon pitch use (0.651 of &plusmn;15&deg; against 0.60), fixed by D-255 (<a class="ds-link" href="#sims-t101">Elevon fix and later checks</a>).</li></ul></details>
    <p class="use">Two models: a landing model and the real autopilot software. <span class="ds-badge" data-status="MODELLED">MODELLED</span></p><ul class="pts"><li>Landing: a 6-degree-of-freedom rigid-body model with four crushable foam feet and pad friction 0.40 (<code class="ds-inline">landing_a.py</code>).</li><li>Flight: ArduPlane 4.7.3 SITL, the real autopilot firmware and the project parameter file, flying a model of the aircraft (<code class="ds-inline">a_plant.py</code>).</li><li>No pass line was changed for these runs.</li></ul>
  </header>
%s
  <h3 class="ds-h2" id="sims-landing">Landing (AR-014)</h3>
  <p class="use">Ten touchdowns per foam setting, from a normal 0.5 m/s landing up to a hard 1.2 m/s one, leaning 10&deg; and drifting sideways at 0.5 m/s.</p><ul class="pts"><li>Static tip-over angle %.2f&deg; %s.</li><li>Soft foam, the one failure: the hard narrow lean with drift. The pads crush their full 20 mm, the aircraft hits the stop, and the jolt reaches <b>17.5 g</b>.</li><li>Stiff foam does not bottom out, but the jolt is just over 12 g on a straight hard landing.</li><li>Values in bold miss their limit.%s</li></ul>
  <h4>Soft foam, 30 N per pad</h4>
  %s
  <h4>Stiff foam, 45 N per pad</h4>
  %s
  %s
  <span class="ds-source">%s &middot; %s &middot; %s</span>

  <h3 class="ds-h2" id="sims-sitl">Transition flight (AR-015)</h3>
  <p class="use">Vertical take-off to 50 m, pitch-over into wing-borne flight, 15 s of cruise, back-transition, hover and automatic landing.</p><ul class="pts"><li>Two runs: without and with the Lua motor cap script and battery monitor (the script was dropped in D-256: since the X2216 motors it changed nothing).</li><li>The elevon pitch-use line is 0.60 of &plusmn;15&deg;; the adopted D-255 configuration gives <b>0.59</b> (below).</li><li>The &plusmn;20&deg; and &plusmn;25&deg; shares are shown for information only (D-244, D-245: the 15&deg; basis stands and supersedes the QP-4 board&rsquo;s 20&deg; stop basis).</li></ul><details class="hist"><summary>History</summary><ul class="pts"><li>These runs (C3 controls, 17 m/s) gave 0.651 in the worst T-074 case (record).</li></ul></details>
  <div class="scroll"><table class="ds-table"><thead><tr><th>Check</th><th>Without Lua</th><th>With Lua cap and battery monitor</th><th>Limit</th><th>Result</th></tr></thead><tbody>%s</tbody></table></div>
  %s
  <span class="ds-source">%s &middot; %s</span>

  %s

  <h3 class="ds-h2" id="sims-cg-now">Centre of gravity and neutral point, current (D-280, D-292, D-293)</h3>
  <p class="use">On the drawn 0.95 m wing the CG band is 19 to 30.35 mm aft of the leading edge, the hard aft limit is 30.75 mm and the flying CG is 27.06 mm with the pack 35 mm aft of its forward stop (params-A.json; CL-A-CG-FLY). It may fly from 24.0 mm on (D-293). The neutral point is 45.9 mm (estimate, band 45.2 to 49.7 mm, D-280; it was 47 mm), which gives a static margin of 7.7 %% of chord as flown. Not measured: TP-11 measures it in flight.</p>
  <svg viewBox="0 0 640 130" role="img" aria-label="Current centre of gravity band and neutral-point estimate, mm aft of the wing leading edge" style="width:100%%;max-width:640px;height:auto;display:block;margin:var(--space-3) 0" font-size="11" fill="var(--fg-2)">
    <line x1="20" y1="70" x2="620" y2="70" stroke="var(--line-2)" stroke-width="1.5"/>
    <rect x="80.0" y="58" width="170.0" height="24" fill="var(--accent)" opacity="0.25"/>
    <text x="165.0" y="30" text-anchor="middle" fill="var(--fg)">CG band 19 to 30.35</text>
    <line x1="165.0" y1="34" x2="165.0" y2="56" stroke="var(--fg-3)"/>
    <line x1="256.0" y1="50" x2="256.0" y2="92" stroke="var(--st-fail)" stroke-dasharray="4 3" stroke-width="1.5"/>
    <text x="262.0" y="108" fill="var(--st-fail)">hard limit 30.75</text>
    <line x1="200.7" y1="52" x2="200.7" y2="88" stroke="var(--st-checked)" stroke-width="2.5"/>
    <text x="194.7" y="108" text-anchor="end" fill="var(--st-checked)">flying CG 27.06</text>
    <text x="505.5" y="14" text-anchor="middle" fill="var(--fg-3)">neutral-point estimate</text>
    <g stroke="var(--fg-3)" stroke-width="1.5"><line x1="472.5" y1="56" x2="472.5" y2="84"/><line x1="539.9" y1="56" x2="539.9" y2="84"/></g>
    <line x1="483.0" y1="52" x2="483.0" y2="88" stroke="var(--accent)" stroke-width="3"/>
    <text x="468.5" y="100" text-anchor="end">45.2</text>
    <text x="483.0" y="38" text-anchor="middle" fill="var(--fg)" font-weight="600">45.9 (EST)</text>
    <text x="539.9" y="48" text-anchor="middle">49.7</text>
    <text x="620" y="124" text-anchor="end" fill="var(--fg-3)">mm aft of the wing leading edge</text>
  </svg>

  <h3 class="ds-h2" id="sims-np">Neutral-point check (D-265, D-267, 2026-12-01)</h3>
  <p class="use">The model neutral point (NP) of 38.2 mm came from an uncited rule for the four propellers.</p><ul class="pts"><li>Two cited sources (Ribner, NACA Report 819; Leng et al., AIAA 2019-1331 wind-tunnel data) put the propeller term 3-8 times lower.</li><li>So the NP is about <b>46-51 mm</b> (47 mm used, estimate).</li><li>A more stable aircraft needs more elevon to pitch over.</li><li>Same cases as AM-077, 1.918 kg; only the NP (and, where shown, the CG) changed (table below).</li></ul>
  <p class="use">Figure and table as of 2026-12-01 (record): the band, limit, flying CG and NP shown here were replaced by the current values above.</p>
  <svg viewBox="0 0 640 130" role="img" aria-label="Centre of gravity band and neutral-point estimates, mm aft of the wing leading edge" style="width:100%%;max-width:640px;height:auto;display:block;margin:var(--space-3) 0" font-size="11" fill="var(--fg-2)">
    <line x1="20" y1="70" x2="620" y2="70" stroke="var(--line-2)" stroke-width="1.5"/>
    <rect x="80" y="58" width="185" height="24" fill="var(--accent)" opacity="0.25"/>
    <text x="172" y="30" text-anchor="middle" fill="var(--fg)">CG band 19 to 31.35</text>
    <line x1="172" y1="34" x2="172" y2="56" stroke="var(--fg-3)"/>
    <line x1="271" y1="50" x2="271" y2="92" stroke="var(--st-fail)" stroke-dasharray="4 3" stroke-width="1.5"/>
    <text x="276" y="108" fill="var(--st-fail)">hard limit 31.75</text>
    <line x1="198" y1="52" x2="198" y2="88" stroke="var(--st-checked)" stroke-width="2.5"/>
    <text x="198" y="108" text-anchor="middle" fill="var(--st-checked)">flying CG 26.87</text>
    <text x="500" y="14" text-anchor="middle" fill="var(--fg-3)">neutral-point estimates</text>
    <g stroke="var(--fg-3)" stroke-width="1.5"><line x1="368" y1="56" x2="368" y2="84"/><line x1="455" y1="56" x2="455" y2="84"/><line x1="562" y1="56" x2="562" y2="84"/></g>
    <line x1="500" y1="52" x2="500" y2="88" stroke="var(--accent)" stroke-width="3"/>
    <text x="368" y="48" text-anchor="middle">38.2 (old)</text>
    <text x="455" y="48" text-anchor="middle">44</text>
    <text x="500" y="38" text-anchor="middle" fill="var(--fg)" font-weight="600">47 (EST)</text>
    <text x="562" y="48" text-anchor="middle">51.1</text>
    <text x="620" y="124" text-anchor="end" fill="var(--fg-3)">mm aft of the wing leading edge</text>
  </svg>
  <div class="scroll"><table class="ds-table"><thead><tr><th>NP (mm)</th><th>CG (mm)</th><th>Static margin</th><th>Transition pitch use (&le; 0.60)</th><th>Cruise gust + roll reversal: time at the 20&deg; stop</th></tr></thead><tbody>
  <tr><td class="first">33.7 (old rule, props at the disk)</td><td>24.16</td><td>3.9 %%</td><td>0.33</td><td>-</td></tr>
  <tr><td class="first">38.2 (old model, AM-077)</td><td>24.16</td><td>5.8 %%</td><td>0.43</td><td>0 s</td></tr>
  <tr><td class="first">47 (current estimate), before D-267</td><td>24.16 (old 10 mm aft stop)</td><td>9.3 %%</td><td><b>0.70-0.71 FAIL</b></td><td><b>0.4 s</b></td></tr>
  <tr><td class="first">51.1 (cited, high)</td><td>24.16</td><td>11.0 %%</td><td><b>0.86 FAIL</b></td><td><b>0.9 s</b></td></tr>
  <tr><td class="first">47, longer pack travel (reverted: strap crossed the leading edge)</td><td>26.72</td><td>8.3 %%</td><td>0.62-0.66</td><td>0.1 s</td></tr>
  <tr><td class="first">47, D-267: pack 29 mm aft (strap channels) + pitch settings</td><td>26.87</td><td>8.2 %%</td><td><b>0.54-0.58 PASS</b></td><td><b>0 s</b></td></tr>
  <tr><td class="first">51.1, D-267 settings</td><td>26.87</td><td>9.9 %%</td><td>0.72</td><td>0.45 s</td></tr>
  <tr><td class="first">51.1, + 22 g fin ballast, pitch-over 9&deg;/s</td><td>30.0</td><td>8.6 %%</td><td>0.60 (on the line)</td><td>-</td></tr>
  </tbody></table></div>
  <p class="use">T-109 / D-267 closed it at NP 47.</p><ul class="pts"><li>Longer pack travel with the straps run through channels in the core, a slower pitch-over and a softer pitch demand.</li><li>The NP is measured on the first flights from the trim-elevon gradient (TP-11).</li><li>If it is aft of about 49 mm, transitions are flown in calm air only until ballast and flight logs bring the use under 0.60.</li><li>Source: <a class="ds-link" href="https://github.com/davinciucberkeley-collab/DBF-Combined/blob/redesign/v1/redesign/qp/A/mechanism/out/AM084_data/NP_BRACKET_RESULTS.md" target="_blank" rel="noopener">NP_BRACKET_RESULTS.md</a>, CHANGE-LOG D-265.</li></ul>

  <h3 class="ds-h2" id="sims-am077">Re-run on the audited design (AM-077, D-262 aircraft, 2026-11-30; NP 38.2, superseded by the check above)</h3>
  <p class="use">After the independent design audit (D-262) every flight, landing and stability case was flown again. All pass.</p><ul class="pts"><li>The aircraft is heavier (1.918 kg estimate), its neutral point moved forward to 38.2 mm and the battery wiring changed.</li><li>The elevon has more room (<b>0.43</b> of the 0.60 line, was 0.59): the corrected neutral point and the CG need less elevon trim.</li><li>The landing stroke got tighter: <b>19.91</b> of 20 mm on the softest foam corner, so the foam damping test (TP-3) matters.</li></ul>
  <div class="scroll"><table class="ds-table"><thead><tr><th>Check</th><th>Result</th><th>Limit</th><th>Result</th></tr></thead><tbody>
  <tr><td class="first">Elevon pitch use, transition cases Z5 / T074</td><td>0.41 / 0.43 (was 0.53 / 0.59)</td><td>&le; 0.60 of &plusmn;15&deg;</td><td>PASS</td></tr>
  <tr><td class="first">Cruise: worst 3 m/s gust + &plusmn;30&deg; bank reversal</td><td>16.3&deg; elevon peak (was 16.7&deg;)</td><td>20&deg; stop</td><td>PASS</td></tr>
  <tr><td class="first">Landing, 8 foam / CG corners</td><td>stroke &le; 19.91 mm (17.53 at zeta 0.05), &le; 10.9 g, tilt &le; 2.64&deg;</td><td>20 mm, 12 g, 3&deg;</td><td>PASS (thin at zeta 0.02)</td></tr>
  <tr><td class="first">Hover in 4 m/s turbulent wind, 7 cases</td><td>peak output 0.757&ndash;0.783, 0 s above 0.85</td><td>&le; 0.5 s above 0.85</td><td>PASS</td></tr>
  <tr><td class="first">Belly-on lean, 5 m/s</td><td>28.3&deg;</td><td>45&deg;</td><td>PASS</td></tr>
  <tr><td class="first">Directional stability Cn&beta;</td><td>0.208 /rad; spiral doubles in 2.77 s (held by the autopilot)</td><td>&ge; 0.03</td><td>PASS</td></tr>
  </tbody></table></div>
  <span class="ds-source"><a class="ds-link" href="https://github.com/davinciucberkeley-collab/DBF-Combined/blob/redesign/v1/redesign/qp/A/mechanism/out/AM077_data/AM077_summary.md" target="_blank" rel="noopener">qp/A/mechanism/out/AM077_data/AM077_summary.md</a> &middot; runs AM077_* in qp/A/sitl/runs</span>

  <h3 class="ds-h2" id="sims-t101">Elevon fix and later checks (T-101, D-253 to D-260, 2026-11-24, at 1.881 kg: record)</h3>
  <p class="use">The elevon used too much of its travel in the transition (0.651 against 0.60). <span class="ds-badge" data-status="MODELLED">MODELLED</span></p><ul class="pts"><li>Cutting the cruise trim helped but was not enough on its own (D-253).</li><li>The roll and gust requirement was then derived from flying-qualities standards and the field wind limits (D-254: 45&deg;/s roll in cruise, 30&deg; in 1.3 s in transition, one 3 m/s gust in any direction).</li><li><b>Adopted (D-255):</b> battery at the aft end of its tray slot (CG 23.49 mm), cruise 18 m/s, roll-rate demand cap 45&deg;/s with time constant 0.9.</li><li>One SITL run per case; thin margins, so the first cruise flights (TP-11 / TP-19) decide.</li></ul>
  <div class="scroll"><table class="ds-table"><thead><tr><th>Check</th><th>Result</th><th>Limit</th><th>Result</th></tr></thead><tbody>
  <tr><td class="first">Elevon pitch use, four transition cases (D-255)</td><td>0.53 / 0.54 / 0.59 / 0.56</td><td>&le; 0.60 of &plusmn;15&deg;</td><td>PASS (worst 0.59)</td></tr>
  <tr><td class="first">Cruise: worst 3 m/s gust + &plusmn;30&deg; bank reversal (D-255)</td><td>16.7&deg; elevon peak</td><td>20&deg; stop</td><td>PASS</td></tr>
  <tr><td class="first">Transition: worst gust + &plusmn;15&deg; reversal (D-255)</td><td>13.4&deg;</td><td>20&deg; stop</td><td>PASS</td></tr>
  <tr><td class="first">Landing at the new CG, foam window corners (D-257)</td><td>stroke &le; 19.51 mm, &le; 11.13 g, tilt &le; 2.58&deg;</td><td>20 mm, 12 g, 3&deg;</td><td>PASS</td></tr>
  <tr><td class="first">Hover in 4 m/s turbulent wind, X2216 motors, 7 cases (D-258)</td><td>peak output 0.738&ndash;0.761, 0 s above 0.85</td><td>&le; 0.5 s above 0.85</td><td>PASS</td></tr>
  <tr><td class="first">Belly-on lean, 5 m/s (D-258)</td><td>28.3&deg;</td><td>45&deg;</td><td>PASS</td></tr>
  <tr><td class="first">Directional stability Cn&beta; (D-260)</td><td>0.209 /rad</td><td>&ge; 0.03</td><td>PASS</td></tr>
  <tr><td class="first">Spiral mode, bare airframe (D-260)</td><td>diverges, doubling 2.8 s (EST)</td><td>held by the autopilot in every selectable mode</td><td>RE-DERIVED</td></tr>
  </tbody></table></div>
  <span class="ds-source">params/CHANGE-LOG.md D-253 to D-260 &middot; <a class="ds-link" href="https://github.com/davinciucberkeley-collab/DBF-Combined/tree/redesign/v1/redesign/qp/A/mechanism/out/T101_data" target="_blank" rel="noopener">qp/A/mechanism/out/T101_data/</a> &middot; <a class="ds-link" href="https://github.com/davinciucberkeley-collab/DBF-Combined/blob/redesign/v1/redesign/qp/A/sitl/latdir_a.py" target="_blank" rel="noopener">qp/A/sitl/latdir_a.py</a></span>

  <h3 class="ds-h2" id="sims-fea">Structural analysis (FEA)</h3>
  <p class="use">The 3-D stress analyses (hub, arm and motor cup) are on the <a class="ds-link" href="#structures">Structures</a> page; the hand-calculation margins are in the proof chain. This page holds the motion, flight and landing simulations.</p>

  <h3 class="ds-h2" id="sims-limits">What these simulations leave out</h3>
  <ul class="use">
    <li>Foam crush force, usable stroke and pad friction are estimates until the foam coupon and pad drag bench tests.</li>
    <li>Landing is rigid-body: no wing or fin bending, no motor thrust during touchdown after 0.6 s.</li>
    <li>SITL: one run per case (repeat scatter about 0.01&ndash;0.03); the T-097 runs have no wind or gust (the gust, wind and roll cases are in the Elevon fix section); battery capacity drain is not modelled (the pack is held at its rest voltage, with internal-resistance sag); the flight controller&rsquo;s 75 mm offset (D-240) is not modelled here (it is covered by the vibration analysis).</li>
  </ul>
  <span class="ds-source">Full report: %s &middot; machine-readable results: %s &middot; %s</span>
</section>
  </div>
</section>
%s''' % (
    BEGIN, e(t97.get('generated', '2026-11-23')[:10]), landsum, tip, replays_html, tip, badge(tip >= 30.5),
    (' <b>Note:</b> the rib strength ratios in these two tables were computed on the old 14 &times; 12 rib tube; the drawn tube is 25 &times; 23 (see the landing fix below).' if t98 else ''), landing_table(p30), landing_table(p45), landplots,
    link('redesign/qp/A/mechanism/out/T097_data/landing_cad_1881_p30.txt'), link('redesign/qp/A/mechanism/out/T097_data/landing_cad_1881_p45.txt'), link('docs/analysis-records.md', 'AR-014'),
    sitl, sitlplots, link('redesign/review/QP-3/SITL-FLIGHT.md'), link('docs/analysis-records.md', 'AR-015'),
    t98html,
    link('docs/audits/2026-11-23-T097-sim-rerun.md'), link('redesign/qp/A/mechanism/out/T097_results.json'), link('docs/analysis-records.md'),
    END)

p = os.path.join(HERE, 'app.html')
app = open(p, encoding='utf-8').read()
if BEGIN in app:
    app = re.sub(re.escape(BEGIN) + r'.*?' + re.escape(END), lambda m: view, app, flags=re.S)
else:
    app = app.replace('<!-- proof-embed:begin', view + '\n\n<!-- proof-embed:begin', 1)
nav = '<a href="#sims" title="Landing and transition-flight physics simulations at the current design">Simulations</a>'
if nav not in app:
    app = app.replace('every check">Structures</a>\n', 'every check">Structures</a>\n    ' + nav + '\n', 1)
open(p, 'w', encoding='utf-8', newline='\n').write(app)
print('sims view: %d bytes, plots %d, T-098 %s' % (len(view), len(plots), 'in' if t98 else 'pending'))
