"""T-440: how much the wing itself changes the speed at the static holes of the pitot tube (CALC, 2-D panel method, no friction).  python -B -I wing440.py
A linear-vortex panel method on the drawn section (Selig S5010, redesign/subsystems/wing/s5010.dat), Kutta condition at the trailing edge. A pitot tube reads total minus static pressure = the LOCAL speed at its static holes,
because the total pressure is the same everywhere outside the boundary layer. Two-dimensional: on the real wing, 55 mm from the tip, the effect is smaller, so this is an upper figure. Checks printed: lift coefficient, speed far ahead."""
import math, os, re
H = os.path.dirname(os.path.abspath(__file__)); DAT = os.path.join(H, "..", "..", "..", "..", "..", "subsystems", "wing", "s5010.dat")
def solve(A, b):
    n = len(b); M = [r[:] + [b[i]] for i, r in enumerate(A)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(M[k][i])); M[i], M[p] = M[p], M[i]
        for k in range(i + 1, n):
            f = M[k][i] / M[i][i]
            if f: M[k] = [x - f * y for x, y in zip(M[k], M[i])]
    x = [0.0] * n
    for i in range(n - 1, -1, -1): x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return x
P = []
for l in open(DAT):
    try: a, b = [float(x) for x in l.split()[:2]]; P.append((a, b))
    except ValueError: pass
P = [p for p in P if -0.1 <= p[1] <= 0.2 and p[0] <= 1.0001]
def seg(i): return P[i], P[i + 1]
def uv(p, a, b):
    """velocity at p of a source (first pair) and a vortex (second pair) of unit strength on the panel a-b"""
    L = math.hypot(b[0]-a[0], b[1]-a[1]); c, s = (b[0]-a[0])/L, (b[1]-a[1])/L; x = (p[0]-a[0])*c + (p[1]-a[1])*s; y = -(p[0]-a[0])*s + (p[1]-a[1])*c
    r1, r2 = x*x + y*y, (x-L)**2 + y*y; t = math.atan2(y*L, y*y + x*(x-L)); us = math.log(r1/r2)/(4*math.pi); vs = t/(2*math.pi)
    return (us*c - vs*s, us*s + vs*c), (vs*c + us*s, vs*s - us*c)
N = len(P) - 1; MID = [((P[i][0]+P[i+1][0])/2, (P[i][1]+P[i+1][1])/2) for i in range(N)]
T = [((P[i+1][0]-P[i][0])/math.dist(P[i], P[i+1]), (P[i+1][1]-P[i][1])/math.dist(P[i], P[i+1])) for i in range(N)]; NRM = [(-t[1], t[0]) for t in T]
def flow(alpha):
    U = (math.cos(alpha), math.sin(alpha)); A, B = [], []; C = [[uv(MID[i], *seg(j)) for j in range(N)] for i in range(N)]
    for i in range(N):      # Hess-Smith: sources q_j, one vortex strength g; the panel's own source gives 1/2 outward
        row = []; g = 0
        for j in range(N):
            s, w = C[i][j]
            if i == j: s = tuple(0.5*k for k in OUT(i)); w = tuple(0.5*k*SGN for k in T[i])
            row.append(s[0]*NRM[i][0] + s[1]*NRM[i][1]); g += w[0]*NRM[i][0] + w[1]*NRM[i][1]
        A.append(row + [g]); B.append(-(U[0]*NRM[i][0] + U[1]*NRM[i][1]))
    row = [0.0]*(N+1); rhs = 0
    for k in (0, N-1):
        for j in range(N):
            s, w = C[k][j]
            if k == j: s = tuple(0.5*q for q in OUT(k)); w = tuple(0.5*q*SGN for q in T[k])
            row[j] += s[0]*T[k][0] + s[1]*T[k][1]; row[N] += w[0]*T[k][0] + w[1]*T[k][1]
        rhs -= U[0]*T[k][0] + U[1]*T[k][1]
    X = solve(A + [row], B + [rhs]); q, g = X[:N], X[N]
    def at(p):
        u, v = U
        for j in range(N):
            s, w = uv(p, *seg(j)); u += q[j]*s[0] + g*w[0]; v += q[j]*s[1] + g*w[1]
        return u, v
    return at, abs(2*g*sum(math.dist(P[i], P[i+1]) for i in range(N)))
AREA = sum(P[i][0]*P[(i+1) % len(P)][1] - P[(i+1) % len(P)][0]*P[i][1] for i in range(len(P)))/2; SIDE = 1 if AREA > 0 else -1      # outward normal: right of the walking direction when anticlockwise
def OUT(i): return (T[i][1]*SIDE, -T[i][0]*SIDE)
SGN = -1 if SIDE > 0 else 1
if __name__ == "__main__":
    src = open(os.path.join(H, "..", "..", "..", "cad", "amodel", "common.py"), encoding="utf-8").read(); c = float(re.search(r"^C = ([0-9.]+)", src, re.M).group(1))
    print("chord %.4f m, %d panels, thickness %.4f of the chord. Speed at the static holes against the speed far ahead; the holes are 105 mm ahead of the leading edge as drawn (x -0.105 in probe390.py, EST: 25 mm behind the tip)" % (c, N, max(p[1] for p in P) - min(p[1] for p in P)))
    print("| angle of attack | lift coefficient | far ahead (check, 1.0) | 105 mm | 90 mm | 120 mm | flow angle at 105 mm |\n|" + "---|"*7)
    for deg in (0, 2, 3, 4, 6, 8):
        at, cl = flow(math.radians(deg)); w = {d: at((-d/1e3/c, 0.0)) for d in (105, 90, 120)}; pc = lambda d: "%+.1f %%" % (100*(math.hypot(*w[d]) - 1))
        print("| %d deg | %.2f | %.4f | %s | %s | %s | %+.1f deg |" % (deg, cl, math.hypot(*at((-50, 0))), pc(105), pc(90), pc(120), math.degrees(math.atan2(w[105][1], w[105][0]))))
