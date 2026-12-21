import sys, yaml, importlib.util
sys.dont_write_bytecode = True
claims = yaml.safe_load(open(sys.argv[1]))["nodes"]
spec = importlib.util.spec_from_file_location("ca", sys.argv[2]); ca = importlib.util.module_from_spec(spec); spec.loader.exec_module(ca)
N = {n["id"]: n for n in claims}
def mass(gate):
    i = N["CALC-A-MASS-PRED"]["input_values"]
    return ca.mass_pred(i["basic"], i["gf"], i["over"], gate)
def endur(m):
    iv = dict(N["CALC-A-ENDURANCE"]["input_values"]); iv["m"] = m
    return ca.endurance(**iv)
def stall(m):
    iv = dict(N["CALC-A-STALL-PRED"]["input_values"]); iv["m"] = m
    return ca.stall(**iv)
for gate in (1.47, 1.963, 2.163):
    m = mass(gate); e = endur(m); s = stall(m)
    print(f"gate {gate}: m_pred {m:.7f}  cruise_s {e['cruise_s']:.4f} (hover_w {e['hover_w']:.3f} cruise_w {e['cruise_w']:.3f})  stall_pred {s['k_vs_ms']:.5f}")
iv = dict(N["CALC-A-STALL"]["input_values"]); 
for g in (1.47, 1.963): iv["m"]=g; print("CL-A-STALL at gate", g, ca.stall(**iv)["k_vs_ms"])
print("CRUISE-NEED", N["CL-A-CRUISE-NEED"]["value"])
# margins at 1.9625 kg
for m in (1.9625317759999998, 1.9783077759999999):
    print("m", m, "stall margin %.3f%%" % ((18/stall(m)['k_vs_ms']-1)*100), "cruise margin s %.3f" % (endur(m)['cruise_s']-N["CL-A-CRUISE-NEED"]["value"]), "%%: %.3f" % ((endur(m)['cruise_s']/N["CL-A-CRUISE-NEED"]["value"]-1)*100))
# breakeven mass for stall<=18 and cruise>=need
lo, hi = 1.9, 2.3
for f, name in ((lambda m: stall(m)['k_vs_ms'] <= 18, "stall<=18"), (lambda m: endur(m)['cruise_s'] >= N["CL-A-CRUISE-NEED"]["value"], "cruise>=need")):
    a, b = 1.9, 2.3
    for _ in range(60):
        c = (a+b)/2
        if f(c): a = c
        else: b = c
    print("max mass", name, round(a, 5))
