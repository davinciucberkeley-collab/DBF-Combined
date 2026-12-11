"""T-151A: parameter read-back from the dataflash (BIN) of the running SITL: INS_HNTCH_*, INS_HNTC2_*, Q_A_RAT_RLL_FLTD, INS_GYRO_FILTER, SCHED_LOOP_RATE, Q_M_SPIN_MAX.
Usage (SITL venv python, from redesign/qp/A/sitl):  readback_d281.py TAG [TAG...]  -> prints and writes ../mechanism/out/D281_sims/readback_<TAG>.txt
With --hold TAG: also BAT (t, Volt, VoltR), Q_M_SPIN_MAX PARM records (written by spin_cap.lua) and MSG records, for the hold-branch test."""
import sys, glob, os
from pymavlink import mavutil
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__) if '__file__' in globals() else '.', '..', '..', '..', '..', '..', '..', 'redesign', 'qp', 'A', 'mechanism', 'out', 'D281_sims'))
OUT = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/mechanism/out/D281_sims'
hold = '--hold' in sys.argv
tags = [a for a in sys.argv[1:] if a != '--hold']
WANT = ('INS_HNTCH_', 'INS_HNTC2_', 'Q_A_RAT_RLL_FLTD', 'INS_GYRO_FILTER', 'SCHED_LOOP_RATE', 'Q_M_SPIN_MAX', 'Q_M_SPIN_MIN', 'SCR_ENABLE', 'INS_GYRO_RATE')
for tag in tags:
    fs = sorted(glob.glob(f'runs/{tag}/logs/*.BIN'))
    lines = [f'== {tag} {fs}']
    if not fs: print(lines); continue
    m = mavutil.mavlink_connection(fs[-1]); parm = []; bat = []; msg = []; lastb = -9; first = {}
    while True:
        r = m.recv_match(type=['PARM', 'BAT', 'MSG'])
        if r is None: break
        t = getattr(r, 'TimeUS', 0) / 1e6; ty = r.get_type()
        if ty == 'PARM' and r.Name.startswith(WANT):
            if r.Name not in first and not hold: first[r.Name] = r.Value
            parm.append((round(t, 2), r.Name, round(r.Value, 4)))
        elif ty == 'BAT' and t - lastb >= (1.0 if hold else 20): bat.append((round(t, 1), round(r.Volt, 2), round(getattr(r, 'VoltR', float('nan')), 2))); lastb = t
        elif ty == 'MSG': msg.append((round(t, 2), r.Message))
    if hold:
        lines += ['PARM (t_s, name, value):'] + [str(x) for x in parm if x[1] in ('Q_M_SPIN_MAX', 'SCR_ENABLE')]
        lines += ['BAT (t_s, Volt, VoltR) every 1 s:'] + [str(x) for x in bat]
        lines += ['MSG:'] + [str(x) for x in msg]
    else:
        seen = {}
        for t, n, v in parm: seen.setdefault(n, []).append((t, v))
        lines += [f'{n}: {v}' for n, v in sorted(seen.items())]
    txt = '\n'.join(lines); print(txt)
    open(f'{OUT}/readback_{tag}.txt', 'w').write(txt + '\n')
