import sys, json; sys.path.insert(0, '.')
import t115_inc12 as T
fc = (0.047, -0.075); pads = [(0.027, -0.035), (0.107, -0.035), (0.027, -0.115), (0.107, -0.115)]
kw = dict(w_arm=12e-3, hw=6e-3, web_stop=3e-3)
o = T.model_inc(pads, fc, phi_deg=35.26, pad_s=4.0e-3, **kw)
fr = T.per_axis_inc(o)
net = 2.3 + (o['m_car_g'] - 2.87) + (4 * (4.0 ** 2 * 6.35e-3 * 1.3) - 0.02)
d = dict(pads_xy=pads, FC_CX=fc[0], FC_YC=fc[1], pad_centroid=(0.067, -0.075), phi_deg=35.26, pad_s_mm=4.0, PAD_T_mm=6.35, ks=o['ks'], kc=o['kc'], S=o['S'], carrier=dict(cap_w_mm=12, web_mm=6, web_stop_mm=3, t_mm=0.5),
         carrier_g=o['m_car_g'], wedge_g=o['m_wedge_g'], m_tot_g=o['m_tot_g'], freq=fr, modes=o['modes'][:10], mount_net_g=net, tan_delta=0.8, zeta=0.4, h_spring_mm=o['h_mm'], run_mm=o['run_mm'],
         source='t115_inc12.py model_inc (E_CF 50 GPa EST)')
json.dump(d, open('fc_layout_fin13.json', 'w'), indent=1, default=float)
print(fr, net, o['m_car_g'])
