"""T-142 stage 4: read Q_M_SPIN_MAX (PARM records, param writes by spin_cap.lua), battery voltage (BAT), scripting messages (MSG) from the dataflash of the Lua runs.
Run with the SITL venv python from redesign/qp/A/sitl."""
import sys, glob
from pymavlink import mavutil
for tag in sys.argv[1:]:
    fs = sorted(glob.glob(f'runs/{tag}/logs/*.BIN'))
    print('==', tag, fs)
    if not fs: continue
    m = mavutil.mavlink_connection(fs[-1]); parm = []; bat = []; msg = []; scr = 0; lastbat = -9
    arm = None
    while True:
        r = m.recv_match(type=['PARM', 'BAT', 'MSG', 'SCR'])
        if r is None: break
        t = getattr(r, 'TimeUS', 0) / 1e6; ty = r.get_type()
        if ty == 'PARM' and r.Name in ('Q_M_SPIN_MAX', 'SCR_ENABLE', 'Q_M_SPIN_MIN'): parm.append((round(t, 1), r.Name, round(r.Value, 4)))
        elif ty == 'BAT' and t - lastbat >= 5: bat.append((round(t, 1), round(r.Volt, 2), round(getattr(r, 'VoltR', float('nan')), 2))); lastbat = t
        elif ty == 'MSG': msg.append((round(t, 1), r.Message))
        elif ty == 'SCR': scr += 1
    print('PARM', parm)
    print('BAT (t, V, Vrest)', bat[:40])
    print('MSG', [x for x in msg if any(k in x[1].lower() for k in ('spin', 'cap', 'script', 'lua', 'scr', 'arm'))][:20])
    print('SCR records', scr)
