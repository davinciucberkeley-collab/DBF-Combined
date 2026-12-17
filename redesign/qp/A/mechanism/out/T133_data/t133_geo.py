"""T-133 1c: four-pad inclined mount geometry -> six mount frequencies (t115_inc12.model_inc, rigid FC + carrier beam FE; EST material moduli).
geo(xs, ys, phi, s, t, E): pads at x in xs, y in ys (m, CAD), FC CG (0.047, -0.075), pad s x s x t, modulus E (G = E/3)."""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'T115_data')))
import t115_mount12 as M12, t115_inc12 as I
_pk = M12.pad_k; E_SOR = M12.E30
FC = (0.047, -0.075)


def geo(xs=(0.027, 0.107), ys=(-0.035, -0.115), phi=35.26, s=4.0e-3, t=6.35e-3, E=E_SOR):
    M12.E30 = E; M12.G30 = E/3.0
    I.pad_k = lambda s_, t_=t, a=None: _pk(s_, t_, a)
    o = I.model_inc([(x, y) for x in xs for y in ys], FC, phi_deg=phi, pad_s=s); pa = I.per_axis_inc(o)
    M12.E30 = E_SOR; M12.G30 = E_SOR/3.0
    return {k: pa[k] for k in ('x', 'y', 'z', 'rx', 'ry', 'rz')}, o['m_car_g']


def size_for(f_t, **kw):
    lo, hi = 1.0e-3, 12e-3
    for _ in range(40):
        m = 0.5*(lo+hi); f = geo(s=m, **kw)[0]['x']
        lo, hi = (m, hi) if f < f_t else (lo, m)
    return m


if __name__ == '__main__':
    print('drawn sorbothane', geo())
    for E in (0.73e6, 1.14e6):
        for dx in (0.080, 0.100, 0.120):
            for phi in (35.26, 20.0, 50.0):
                xs = (0.067-dx/2, 0.067+dx/2); s = size_for(31.0, xs=xs, phi=phi, E=E); f, mc = geo(xs=xs, phi=phi, s=s, E=E)
                print('E %.2f MPa dx %.0f mm phi %.1f pad %.2f mm:' % (E/1e6, dx*1e3, phi, s*1e3), {k: round(v, 1) for k, v in f.items()}, 'carrier g %.2f' % mc)
