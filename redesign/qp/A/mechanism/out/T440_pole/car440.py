"""T-440: numbers for the probe on a pole on a car (CALC, EST inputs named).  python -B -I car440.py
Sources: height above the roof against error, driving straight ahead: Hanlon and Risk 2020, Atmos. Meas. Tech. 13, 191 (doi 10.5194/amt-13-191-2020), section 3.1 and table 2, a pick-up truck of 2.819 m2 frontal area: 2 % at 2.59 m, 1 % at 4.36 m
above the truck; Houston et al. 2016 as quoted there and in EGUsphere 2026-2441: over 4 % at 1.8 m above the roof of a van. Between and beyond: straight line in log-log, EST."""
import math
rho = 1.20; E_ST = 200e9
n = math.log(2/1)/math.log(4.36/2.59); err = lambda h: 2.0*(2.59/h)**n
print("exponent %.2f; error above the roof, EST beyond 2.59 to 4.36 m: " % n + ", ".join("%.1f m %.1f %%" % (h, err(h)) for h in (1.0, 1.5, 1.8, 2.0, 2.3, 2.6, 3.0, 4.36)))
print("ahead of the bumper, source with its mirror image in the road, frontal area 2.2 m2 EST: " + ", ".join("%.0f m %.0f %%" % (d, -100*2.2/(2*math.pi*d*d)) for d in (2, 3, 4, 5)))
print("wind changes by 0.5 m/s between the run out and the run back: half of it stays in the mean of the two; share for one pair / four pairs (independent, EST): " + ", ".join("%.1f m/s %.2f / %.2f %%" % (v, 25/v, 12.5/v) for v in (12, 15, 18.5, 20)))
hole = lambda x, z, A=.01: 100*A/(4*math.pi*(x*x+z*z))*x/math.hypot(x, z)     # slow-down on the line of flight x m ahead of and z m above a blunt body of frontal area A (point source, no mirror image), % of the speed
print("box of 0.01 m2 behind the static holes: %.1f %% at 0.135 m straight behind (T-442 F6); %.1f %% if it hangs on the pole 0.30 m lower and 0.285 m behind; pole of 23.4 mm 0.285 m behind them: %.1f %%" % (hole(.135, 0), hole(.285, .30), 100*(.0117/.285)**2))
print("arm that holds the probe, front face 0.135 m behind the holes: 38 x 89 mm stud %.1f %%, strip of 20 x 20 mm %.1f %% (T-443 S2)" % (hole(.135, 0, .038*.089), hole(.135, 0, .02*.02)))
wp = 1.35**2 + .3**2 + 1.5**2 + .7**2
print("towards the stall at 18.5 m/s, one pair: wind 1.35, GPS 0.05 m/s 0.3, straightness of the sensor 1.5 (3 %% of pressure, TP-24 b), box, pole and thin arm 0.7: root of squares %.1f %%, all added %.1f %%" % (math.sqrt(wp), 1.35+.3+1.5+.7))
print("air density: shown speed / speed in standard air after a calibration against the GPS, if it is not corrected: " + ", ".join("%d deg C %+.1f %%" % (T, 100*(math.sqrt(1.225/(101325/287.05/(273.15+T)))-1)) for T in (5, 10, 15, 25)))
print("\n| Speed | mph | gather speed at 2 m/s2 | hold 8 s | brake at 3 m/s2 | 50 m left over | straight needed |\n|---|---|---|---|---|---|---|")
for v in (12, 15, 18.5, 20): a, h, b = v*v/4, 8*v, v*v/6; print("| %.1f m/s | %.0f | %.0f m | %.0f m | %.0f m | 50 m | **%.0f m** |" % (v, v*2.237, a, h, b, a+h+b+50))
# pole: EMT 3/4 in, OD 23.4 mm, wall 1.24 mm (nominal trade size 3/4, EST: measure)
D, t = .0234, .00124; I = math.pi/64*(D**4-(D-2*t)**4); L = 2.6
for v in (15, 20): q = .5*rho*v*v; w = q*D*1.2; top = q*.01*1.2; M = w*L*L/2 + top*L; print("pole %.1f m free, %.0f m/s: drag %.0f N, moment at the roof %.0f N m, stress %.0f MPa, tip bends %.0f mm" % (L, v, w*L+top, M, M*D/2/I/1e6, 1e3*(w*L**4/8+top*L**3/3)/E_ST/I))
goods = [("steel conduit 3/4 in x 10 ft", 10.59), ("2 tie-down straps, 10 ft", 5.98), ("stud 2 x 4 in x 8 ft, crossbar and base", 3.26), ("4 pipe clamps with screws, EST", 4.00)]; T = 1.1025
print("\nThe set as described: goods $%.2f, with 10.25 %% tax $%.2f. Only the conduit new: $%.2f. Straps and stud, pole from the wood allowance G03: $%.2f. Third servo gone frees $%.2f, with the $0.46 left $%.2f. Remote ID line $%.2f" % (sum(p for _, p in goods), T*sum(p for _, p in goods), T*10.59, T*9.24, T*13.99, T*13.99+.46, T*36.99))
