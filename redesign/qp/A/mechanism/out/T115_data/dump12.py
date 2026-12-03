import sys, json, math; sys.path.insert(0, '.')
import t115_mount12 as T
fcx, fcy = 0.047, -0.075
pads = [(0.027, -0.035), (0.107, -0.035), (0.027, -0.115), (0.107, -0.115)]
o = T.model(pads, (fcx, fcy), 0, hw=5e-3)
fr = T.per_axis(o)
print(T.summarise(o, 'fin12 mount'))
print(fr)
net = 2.3 + (o['m_car_g'] - 2.87) + (4*(o['pad_s_mm']**2*6.35e-3*1.3) - 0.02)
d = dict(pads_xy=pads, FC_CX=fcx, FC_YC=fcy, pad_centroid=(sum(p[0] for p in pads)/4, sum(p[1] for p in pads)/4), pad_s_mm=o['pad_s_mm'], PAD_T_mm=6.35, kx=o['kx'], ky=o['ky'], kz=o['kz'], S=o['S'],
         E30_MPa=T.E30/1e6, G30_MPa=T.G30/1e6, tan_delta=T.ETA, zeta=T.ZETA, carrier_g=o['m_car_g'], m_tot_g=o['m_tot_g'], arm_len_mm=o['arm_len_mm'], sect=o['sect'], web_mm=5.0,
         freq=fr, modes=o['modes'], mount_net_g=net, source='t115_mount12.py (model(), hw 5 mm, E_CF 50 GPa EST)')
json.dump(d, open('fc_layout_fin12.json', 'w'), indent=1, default=float)
print('net mass', net)
