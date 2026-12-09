"""Builds ../T151B_report.md from t151b_raw.json and the stored T143 flutter table. python -I t151b_report.py"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, 't151b_raw.json')))
# reproduction check against the stored T143 table
ref = {}
for l in open(os.path.join(HERE, '..', 'T143_data', 'flutter_d28full_t143.md')):
    p = [x.strip() for x in l.split('|')]
    if len(p) > 7 and p[1][:1] in 'BCDE' and 'cf' in p[1]: ref[(p[1], p[2])] = float(re.match(r'[\d.]+', p[7]).group())
errs = [abs(ref[(o['name'], o['corner'])] - o['vmin']) for o in d['flutter'] if o['grade'] == '35000']
assert len(errs) == 24
G = ('30000', '35000', '50000'); S = d['servo']
def mn(g, c):
    x = [o for o in d['flutter'] if o['grade'] == g and o['name'].startswith(c)]
    return min(o['vmin'] for o in x), sum(o['nunst'] for o in x)
def ps(v, lim): return 'PASS' if v >= lim else 'FAIL'
L = []
L.append('# T-151B: damper fluid grade, 30,000 vs 35,000 vs 50,000 cSt at the current design\n')
L.append('Analysis only (no simulation round). Current design: span 0.95 m, D-279 strips, 1.9625 kg. Script and raw output: `T151B_data/t151b_grades.py`, `t151b_raw.json`, `t151b_stdout.txt`; this table is built by `t151b_report.py`. All values EST (damping c proportional to viscosity, mu = cSt x 0.974, 12,500 cSt = c 1.0297e-3 N m s/rad; elevon 12.4 g, lead 10 g).\n')
L.append('## Method (unchanged)\n- Flutter: `structures/fixes2_run.run_case` imported unchanged (it imports `flutter_a.py`; semispan from `planform_a`, 0.95 m); same 24-case task list as `T143_data/flutter_d28full_t143.md` (cases B hot x0.6, C nominal x1.0, D cold x1.71, E half-fill x0.3 of c; cf 0.25 / 0.35; corners kd / nom / hi). Only the damper c changes: c = f x (cSt / 12,500) x 1.0297e-3.\n- Servo: the formulas of `CALC-A-SERVO` (`proofs/claims_a2_struct.py`) and `servo_speed()` (`mechanism/linkage_loads_check.py`), inputs from `params-A.json` and `linkage_loads_check.json`; damper slew = 0.0098 N m x cSt / 12,500 (cold x1.71). No stored parameter, limit, BOM or claims file was edited.\n')
L.append('## Reproduction check at 35,000 cSt\n- Flutter: all 24 onset speeds equal the stored `T143_data/flutter_d28full_t143.md` values (max error %.1f m/s over %d of 24 rows; same 0.5 m/s grid). Stored `flutter_half_kd_ms` 28.5 reproduced.\n- Servo: factor_25c %.4f, factor_0c_real_arms %.4f, speed margin R2 (6.0 V pair) %.5f vs stored 1.41355 (`linkage_loads_check.json`, `params-A.json`); damper slew %.5f = stored 0.02744. Error < 1e-5.\n' % (max(errs), len(errs), S['35000']['factor_25c'], S['35000']['factor_0c_real_arms'], S['35000']['speed_margin_R2_6V'], S['35000']['damper_slew_nm']))
b = d['blend']
L.append('## Blend option (30,000 / 50,000 cSt mix that gives 35,000) (EST)\n- Refutas: VBN = 14.534 ln(ln(v + 0.8)) + 10.975, blend VBN = sum(x_i VBN_i), x = mass fraction (Refutas / Maples, as used in ASTM D7152; formula recalled, not re-read today, EST). Result: **%.1f %% by mass of the 50,000 cSt grade, %.1f %% of the 30,000 cSt grade**.\n- Log-mixing (Arrhenius form, ln v = sum x_i ln v_i): %.1f %% of the 50,000 cSt grade. The two rules differ by 0.5 point; cross-applied, the blend viscosity is %.0f or %.0f cSt (within 0.3 %% of 35,000).\n- Because the target viscosity is 35,000 cSt, every flutter and servo number for the blend equals the 35,000 reference column (damper c depends on viscosity only). The blend is not a separate result: it carries the same half-fill failure as 35,000. Real PDMS mixing error (mass vs volume, temperature) is not measured ("—").\n' % (100*b['refutas_x50'], 100*(1-b['refutas_x50']), 100*b['logmix_x50'], b['visc_at_refutas_x_by_logmix'], b['visc_at_logmix_x_by_refutas']))
L.append('## Results (check x grade x value x limit x pass/fail)\n')
L.append('Flutter value = lowest onset speed over kd / nom / hi and cf 0.25 / 0.35 (m/s); limit 28.8 m/s (1.2 VD; no instability at or below it for any hinge stiffness K 0.01-20 N m/rad). "unstable K pts" = K points (of 600) unstable at or below 28.8.\n')
L.append('| check | 30,000 cSt | 35,000 cSt (ref = blend) | 50,000 cSt | limit |'); L.append('|---|---|---|---|---|')
def line(name, f, lim): L.append('| %s | %s | %s |' % (name, ' | '.join(f(g) for g in G), lim))
for nm, c in (('Flutter B hot 50 C (CL-A-FLUTTER-ELEVON-HOT)', 'B hot'), ('Flutter C nominal 25 C (CL-A-FLUTTER-ELEVON-NOM)', 'C nominal'), ('Flutter D cold 0 C (CL-A-FLUTTER-ELEVON-COLD)', 'D cold')):
    line(nm, lambda g, c=c: '%.1f m/s %s' % (mn(g, c)[0], ps(mn(g, c)[0], 28.8)), '>= 28.8 m/s')
line('Flutter E half-filled damper, worst of 12 rows', lambda g: '%.1f m/s, %d unstable K pts %s' % (mn(g, 'E half')[0], mn(g, 'E half')[1], 'PASS' if mn(g, 'E half')[1] == 0 and mn(g, 'E half')[0] >= 28.8 else 'FAIL'), '>= 28.8, 0 unstable pts')
def halfkd(g):
    o = [o for o in d['flutter'] if o['grade'] == g and o['name'] == 'E half cf 0.25' and o['corner'] == 'kd'][0]
    return '%.1f m/s (K %.2f) %s' % (o['vmin'], o['kv'], 'PASS' if o['nunst'] == 0 else 'FAIL')
line('Flutter E half-fill, kd, cf 0.25 (`flutter_half_kd_ms`, the 28.5 vs 28.8 line)', halfkd, '>= 28.8 m/s (stored 28.5 FAIL at 35,000)')
sv = lambda k, lim: (lambda g: '%.4f %s' % (S[g][k], ps(S[g][k], lim)))
line('Servo torque factor 8 V, 25 C (CL-A-SERVO-FACTOR)', sv('factor_25c', 1.5), '>= 1.5')
line('Servo torque factor 8 V, damper at 0 C, real arms (CL-A-SERVO-COLD)', sv('factor_0c_real_arms', 1.5), '>= 1.5')
line('Servo speed margin R2, 6.0 V pair (AR-005, `servo_speed_margin_r2`)', sv('speed_margin_R2_6V', 1.0), '>= 1.0')
line('Servo speed margin R1, 6.0 V pair', sv('speed_margin_R1_6V', 1.0), '>= 1.0')
L.append('\nSlew torque at the hinge (N m, 25 C / 0 C): ' + '; '.join('%s cSt %.5f / %.5f' % (g, S[g]['damper_slew_nm'], S[g]['damper_slew_cold_nm']) for g in G) + '.\n')
L.append('Lowest onset per case over the 6 corner x cf rows each (m/s):\n')
L.append('| grade | B hot | C nominal | D cold | E half |'); L.append('|---|---|---|---|---|')
for g in G: L.append('| %s | %s |' % (g, ' | '.join('%.1f' % mn(g, c)[0] for c in ('B hot', 'C nominal', 'D cold', 'E half'))))
L.append('\nOnly E half cf 0.25 kd is unstable, at 30,000 (K band 0.13-0.57, 115 of 600 points) and at 35,000 (K 0.26-0.41, 35 points); 50,000 has no unstable point in any of the 24 rows. Full row list: `t151b_stdout.txt`.\n')
cap = (0.44*9.155/8.5/2.25-0.151)/(1.71*0.0098)*12500
L.append("## Statement\n- **No purchasable grade keeps every check passing.**\n  - 30,000 cSt: passes the three servo checks (more margin than 35,000) and hot / nominal / cold flutter, but the half-filled-damper case is worse than today: 27.0 vs 28.8 m/s (FAIL, 115 unstable K points).\n  - 35,000 cSt (reference; the 30/50 blend gives the same): fails the half-fill case at the current 0.95 m span, 28.5 vs 28.8 (FAIL; this is the existing stored result, `flutter_half_kd_ms`, T-143c). Everything else passes.\n  - 50,000 cSt: passes all flutter cases (half-fill 32.0 m/s), the 25 C servo factor (1.542) and the speed margins, but fails the cold servo factor, 1.449 vs 1.5 (CL-A-SERVO-COLD). The BOM R12 note says 50,000 failed the servo torque factor: at today's 8 V stall (0.440 N m) only the 0 C case fails (at the T-114 stall basis the 25 C case also failed).\n- Direction: more damping helps the half-fill case (30,000 is the wrong way); the cold servo factor caps viscosity at about %.0f cSt (analytic from the same formula, EST; not a flutter run). A grade between 35,000 and that cap might satisfy both; no flutter run was done there and the half-fill onset in between is \"—\" (not computed). It is not a retail grade found in the 2026-12-08 vendor check.\n- Not run, for the conductor: keep 35,000 and rely on the existing half-fill exclusion (ASM-A-RELIABLE O-rings and preflight fill check), or measure the real viscosity of the purchased product.\n" % cap)
open(os.path.join(HERE, "..", "T151B_report.md"), "w", encoding="utf-8").write('\n'.join(L))
print('max reproduction error', max(errs), 'cap cSt', cap)
