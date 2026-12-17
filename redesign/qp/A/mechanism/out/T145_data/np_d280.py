"""T-145 stage A: D-280 rules applied mechanically to aero_t145.json (D-265 formula: NP = (a_w (AC - 3.3) - 4 a_p 121) / (a_w + 4 a_p), a_w = CLa x S_ref, a_p 0.0027 / 0.0084 per prop). Run: python -I np_d280.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); d = json.load(open(os.path.join(H, 'aero_t145.json')))['vlm']
def band(tag, key='CLa_per_rad', npk='NP_wing_mm'):
    v = d[tag]; aw = v[key] * v['S_ref']; ac = v[npk] - 3.3
    f = lambda ap: (aw * ac - 4 * ap * 121) / (aw + 4 * ap)
    return f(0.0084), f(0.0027)
r_lo, r_hi = band('rect_0.90_S0.22'); print('rect 0.90 band %.2f - %.2f (D-265 stated 46.2 - 51.1)' % (r_lo, r_hi))
frac = (47.0 - 46.2) / (51.1 - 46.2); allow = 46.2 - 44.0; cgs = 31.75 - 44.0 + 0.05 * 245   # cg_hard_aft - (lo_design - 12.25) = 0
off_hi = 31.75 - 31.35
print('fraction %.4f, allowance %.1f, cg_hi offset %.2f' % (frac, allow, off_hi))
for tag in ('drawn_0.95_nocentre_S0.2214', 'drawn_0.95_S0.2262'):
    for res, (key, npk) in {'16': ('CLa_per_rad', 'NP_wing_mm'), '8': ('CLa_res8', 'NP_wing_res8_mm')}.items():
        lo, hi = band(tag, key, npk); pt = lo + frac * (hi - lo); dl = lo - allow; hard = dl - 0.05 * 245; chi = hard - off_hi
        print('%s res%s: band %.2f - %.2f  point %.2f  design lo %.2f  cg_hard_aft %.2f  cg_hi %.2f' % (tag, res, lo, hi, pt, dl, hard, chi))
