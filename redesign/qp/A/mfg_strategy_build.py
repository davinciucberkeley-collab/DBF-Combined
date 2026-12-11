"""T-122: builds out/mfg_strategy.json from BOM-A.csv (prices/qty/ids) + the per-line judgements below (all from repo docs; "-" = not in repo).
Run: python -I mfg_strategy_build.py   Check: python -I ../../../tools/check_mfg_strategy.py   Writes only out/mfg_strategy.json."""
import csv, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import bom_a                                  # read-only: SHIP, TAX, FAA, BUDGET, reserve()
TAX, SHIP = bom_a.TAX, bom_a.SHIP
rows = list(csv.DictReader(open(os.path.join(H, "BOM-A.csv"), encoding="utf-8")))
RM = "RMRC 5-7 d EST (SCHEDULE-A Basis)"
# id: (class, method, lead, reusable, reason, deps, readiness, order, order_note)
P, M, T3D, C, TG = "purchased", "manufactured-at-Jacobs", "3d-printed", "consumable", "test-gear"
O1, LT, NO = "Order 1", "later", "none"
m = {
"P01": (P, "RMRC (SunnySky X2216 V3)", "RMRC backorder to Nov 2026, lead after restock —", "likely", "motor survives most crashes; bell/shaft bend risk; reserve covers 1", "D-227, AM-019, TP-1, AM-016", "LONG-LEAD", O1, "Order 1 (X2216 first)"),
"P02": (C, "RMRC", RM, "no", "blades break on strike; no BOM spare (D-183)", "TP-1, D-183", "READY", O1, "Order 1"),
"P04": (P, "RMRC", RM, "likely", "inside bay; loss not in reserve", "TP-1 (bidirectional DShot UNVERIFIED), TP-2", "READY", O1, "Order 1"),
"W01": (P, "RDQ (+$10.71 ship EST)", "—", "likely", "dented pack must be retired; reserve covers 1", "D-262 (XT90 90 A), TP-1, TP-2, tray fit", "READY", O1, "Order 1 (after CAD tray fit)"),
"W02": (TG, "RMRC", RM, "yes", "ground gear", "TP-1, TP-2", "READY", O1, "Order 1"),
"W03": (TG, "RMRC", RM, "yes", "ground safety gear", "—", "READY", O1, "Order 1"),
"W04": (TG, "Local (Harbor Freight)", "—", "yes", "ground storage", "—", "READY", O1, "Order 1"),
"W05": (C, "RMRC", RM, "no", "500 pc kit, used up slowly", "—", "READY", O1, "Order 1"),
"W06": (C, "Local", "—", "no", "consumed per use", "—", "READY", O1, "Order 1 (EST price)"),
"W07": (C, "Wiremasters (ETFE)", "—", "no", "phase-lead splices rebuilt per airframe", "AM-071, D-272 (splice allowance)", "READY", O1, "Order 1 (EST price)"),
"W08": (C, "RMRC", RM, "likely", "2 straps, 1 spare", "D-272 (pack moved 8 mm fwd)", "READY", LT, "Order 1b (Dec)"),
"W09": (C, "Amazon", "—", "no", "tray floor pad, cut to size", "D-272", "READY", LT, "Order 1b (Dec)"),
"V01": (P, "RMRC", RM, "yes", "hand-held radio, not in the aircraft", "—", "READY", O1, "Order 1"),
"V02": (P, "RMRC", RM, "likely", "tiny, light, in hood", "—", "READY", O1, "Order 1"),
"V03": (P, "RMRC", RM, "likely", "on silicone 30A pads (D-274); loss not in reserve", "D-259, D-256, D-272, TP-2", "READY", O1, "Order 1"),
"V04": (P, "RMRC", RM, "likely", "in wing/fin; not needed by TP-1/TP-2", "—", "READY", O1, "Order 1 (stock risk)"),
"V05": (P, "RMRC", RM, "likely", "pitot in wing foam, nose strike risk", "TP-11, A-P6 cruise window", "HOLD", LT, "Order 1b (Dec); cruise only"),
"V06": (P, "RMRC (fallback Molicel P28A, 18650batterystore)", "RMRC backorder, date —", "yes", "cells for the ground radio", "AM-071", "LONG-LEAD", O1, "Order 1"),
"V07": (P, "Amazon (D-272; ORDER-1.csv still lists SparkFun $34.95)", "—", "yes", "card in FC slot; data card survives", "D-272, TP-3 (1 kHz log)", "READY", O1, "Order 1 (ORDER-1.csv stale)"),
"M01": (P, "RMRC", RM, "likely", "elevon servo, reserve covers 1", "T-086, TP-15, TP-18", "READY", LT, "Order 1b (Dec)"),
"M02": (C, "RMRC", RM, "no", "rod/clevis bends in a crash", "TP-15, TP-16", "READY", LT, "Order 1b (Dec)"),
"R01": (M, "Local foam; hand-cut set WNG-001 / ShopBot assumed D-203", "0 d local (BOM R01 note)", "no", "wing and fin cores crush", "D-203, D-267, TP-8", "READY", LT, "Order 1b (Dec)"),
"R02": (M, "RMRC tube, cut at Jacobs", RM, "no", "fin tube cracks in strike; offcut 0.225 m too short for a 2nd fin", "T-084, D-272", "READY", LT, "Order 1b (Dec)"),
"R08": (M, "RMRC tube, cut at Jacobs", RM, "no", "spar and doublers crack", "T-115, D-272, TP-5", "READY", LT, "Order 1b (Dec)"),
"R09": (M, "RMRC (qty 0, not bought)", "—", "no", "no longer used (T-115)", "T-115", "HOLD", NO, "not bought"),
"R14": (M, "RMRC rod, cut at Jacobs", RM, "no", "hub pins, 93 mm used", "D-202, TP-4", "NEEDS-VALIDATION", LT, "after 29 Jan"),
"R10": (M, "RMRC tube, cut at Jacobs", RM, "no", "V struts crack", "D-225, TP-7", "NEEDS-VALIDATION", LT, "after 29 Jan"),
"R03": (T3D, "Amazon PETG spool; printed at Jacobs (Prusa; policy —)", "—", "no", "printed cups, mounts, pads shatter", "D-272, TP-7", "READY", O1, "Order 1"),
"R05": (C, "Amazon / local epoxy", "—", "no", "consumed per build", "D-184", "READY", LT, "Order 1b (Dec)"),
"R07": (C, "RMRC", RM, "no", "consumed per build", "—", "READY", LT, "Order 1b (Dec)"),
"G01": (TG, "RMRC", RM, "yes", "bench instrument", "TP-1", "READY", O1, "Order 1"),
"G02": (TG, "Amazon", "—", "yes", "bench instrument; used in TP-1/3/4/9", "TP-1, TP-3, TP-4, TP-9", "READY", O1, "Order 1 (EST price)"),
"G03": (TG, "Local (wood, hardware)", "—", "yes", "stand", "TP-1, TP-2", "READY", O1, "Order 1 (EST price)"),
"G04": (TG, "cut from the R01 foam offcut at Jacobs", "—", "yes", "hanging yaw-test planform", "M3 yaw test", "TEST-PRINT", NO, "from R01 offcut, $0"),
"G05": (TG, "Amazon", "—", "yes", "anemometer", "R-WIND-MEASURE", "READY", LT, "Order 1b (before 15 Jan)"),
"B03": (TG, "Amazon", "—", "yes", "bench cell and probes", "TP-1 (probes), yaw rig", "READY", O1, "Order 1 (EST price)"),
"B04": (TG, "Amazon / Jacobs print", "—", "yes", "yaw-torque fixture", "yaw rig (TEST-PLAN-O4B)", "HOLD", LT, "not needed before 15 Dec"),
"R11": (C, "Local lead sheet", "—", "no", "balance strips re-cut", "D-187, D-267, TP-11", "HOLD", LT, "buy after CG known"),
"R12": (C, "Amazon", "—", "no", "damper fill, 0.6 g", "D-195, TP-15", "HOLD", LT, "buy after TP-15"),
"R13": (C, "Amazon", "—", "no", "damper seals", "D-195, TP-15", "HOLD", LT, "buy after TP-15"),
"T1": (M, "Zoro bar; machined on Tormach (booking —)", "—", "no", "hub CGE-001; Al may bend in strike", "D-226, D-229, TP-4", "NEEDS-VALIDATION", LT, "after 29 Jan (TP-4 coupons)"),
"T2": (M, "Amazon CF sheet, cut at Jacobs", "—", "no", "plates and horns crack", "TP-4, TP-16", "READY", LT, "Order 1b (Dec)"),
"T3": (C, "Wicks glass cloth", "—", "no", "skin layup, per airframe", "TP-8", "READY", LT, "Order 1b (Dec)"),
"T4": (C, "US Composites epoxy", "—", "no", "layup and bonds", "TP-4, TP-8", "READY", LT, "Order 1b (Dec)"),
"T5": (M, "RMRC strip, cut at Jacobs", RM, "no", "cove strip", "—", "READY", LT, "Order 1b (Dec)"),
"T6": (TG, "Amazon", "—", "no", "pad face; face not approved", "TP-9, D-243", "NEEDS-VALIDATION", LT, "Order 1b; TP-9 decides"),
"T7": (TG, "Amazon", "—", "yes", "pad candidate 1, big sheet", "TP-3, D-243", "NEEDS-VALIDATION", LT, "Order 1b; TP-3 decides"),
"T8": (TG, "Amazon", "—", "yes", "pad candidate 2, big roll", "TP-3, D-243", "NEEDS-VALIDATION", LT, "Order 1b; TP-3 decides"),
"T9": (TG, "Amazon", "—", "yes", "logger", "TP-1", "READY", O1, "Order 1"),
"T10": (TG, "Local", "—", "yes", "lever rig", "—", "HOLD", LT, "EST price"),
"R15": (M, "Carbonwebshop tube, cut at Jacobs (+$25 ship EST)", "— (stock and lead time the largest supply uncertainty, T-088)", "no", "fin ribs 2 x 215.5 mm; 1 m gives about 4", "D-226, T-088", "LONG-LEAD", LT, "Order 1b (Dec, early)"),
"T11": (M, "Zoro bar; machined on Tormach (booking —)", "—", "no", "centre node CGE-006", "D-226, TP-4", "NEEDS-VALIDATION", LT, "after 29 Jan (TP-4 coupons)"),
"T12": (C, "US Composites", "—", "no", "flox for fillets", "D-226", "READY", LT, "Order 1b (Dec)"),
"W10": (C, "RMRC", RM, "no", "pigtails cut per use", "AM-071, D-262, TP-2", "READY", O1, "Order 1"),
"W11": (C, "RMRC", RM, "no", "harness wire per airframe", "AM-071, TP-2", "READY", O1, "Order 1"),
"R16": (M, "RMRC tube, cut at Jacobs", RM, "no", "arm tube cracks in strike; 1 m gives 1 arm", "D-272, T-115, TP-10b (price EST)", "NEEDS-VALIDATION", LT, "Order 1b after tap-test plan"),
"S1": (P, "Zoro (price from a search snippet; page 403)", "—", "no", "FC isolation pads, 4 pads", "D-274, TP-10b", "NEEDS-VALIDATION", LT, "Order 1b; price U"),
"S2": (P, "Amazon group (price read on SkyGeek; Amazon / Zoro pages 404 / 403)", "—", "no", "FC pad bond (RTV silicone)", "T-135 N-C1, E3e, TP-10b 7b", "NEEDS-VALIDATION", LT, "Order 1b; price U"),
}
lines = []
for r in rows:
    q, u = float(r["qty"]), float(r["unit_usd"]); c, me, ld, ru, why, dep, rd, od, on = m[r["id"]]
    lines.append(dict(id=r["id"], name=r["item"].split(" (")[0][:80], qty=q, spec=r["item"][:160], unit_cost=u, total_cost=round(q * u, 2),
        supplier_or_method=me, **{"class": c}, lead_time=ld, reusable_after_crash=f"{ru}: {why}", replacement_cost=(0.0 if (ru == "yes") else u),
        design_dependencies=dep, readiness=rd, order=od, order_note=on, price_status=r["status"], ship_group=r["ship_group"], subsystem=r["subsystem"]))
L = {l["id"]: l for l in lines}
def sc(mem, note):
    mem = {i: round(v, 2) for i, v in mem.items()}; g = sum(mem.values())
    grp = {L[i]["ship_group"] for i, v in mem.items() if v > 0}; sh = sum(SHIP[x] for x in grp)
    return dict(note=note, total=round(g, 2), members=mem, tax=round(g * TAX, 2), shipping_est=round(sh, 2), with_tax_ship=round(g * (1 + TAX) + sh, 2))
full = {l["id"]: l["total_cost"] for l in lines}
AF = ["R01", "R02", "R08", "R09", "R10", "R14", "R15", "R16", "R03", "R05", "R07", "R11", "R12", "R13", "T1", "T2", "T3", "T4", "T5", "T11", "T12"]
GROUND = ["W02", "W03", "W04", "G01", "G02", "G03", "G04", "G05", "B03", "B04", "T6", "T7", "T8", "T9", "T10"]
mvp = {i: full[i] for i in AF + ["P01", "P02", "P04", "W05", "W06", "W07", "W08", "W09", "W10", "W11", "V01", "V02", "V03", "V06", "V07", "M01", "M02", "S1", "S2"]}
mvp["W01"] = L["W01"]["unit_cost"]
second = {i: full[i] for i in AF + ["P02", "W07", "W09", "W10", "W11", "M02", "S1", "S2"]}
ev = {  # replacement per crash event: whole stock unit bought again unless noted
 "event_props": {"P02": 9.40},
 "event_arm_tube_one": {"R16": 14.50},
 "event_arm_tubes_both": {"R16": 29.00},
 "event_motor_cups_4": {"R03": round(4 * 11.57 * 12.99 / 1000, 2)},   # 4 cups x 11.57 g (D-272) x $12.99/kg: stock share only, print policy not in repo
 "event_fin_one": {"R02": 27.46},                                      # tube bought whole; XPS fin core from R01 offcut ($0 incremental, EST)
 "event_wing_core_skin_spar": {"R01": 45.00, "T3": 6.46, "T4": 20.20, "R08": 12.26},
 "event_landing_pads_4": {"R03": 0.0},                                 # GER-001 Onyx (X7) + GER-002 foam from T7/T8 offcut: stock $0, Onyx charge not in repo
}
notes = {"event_props": "one 4-pack, no BOM spare", "event_arm_tube_one": "one R16 tube (1 m gives 1 arm)", "event_arm_tubes_both": "both arms",
 "event_motor_cups_4": "4 printed cups, PETG stock share only (print policy not in repo)", "event_fin_one": "fin tube R02 bought whole; fin foam from R01 offcut $0 EST",
 "event_wing_core_skin_spar": "whole R01 foam + 1 yd glass + 635 epoxy kit + one 12x10 tube (upper bound: leftovers not in repo)", "event_landing_pads_4": "pads from offcut/spool stock $0 incremental; Onyx charge not in repo"}
o1 = {l["id"]: l["total_cost"] for l in lines if l["order"] == "Order 1"}
later = {l["id"]: l["total_cost"] for l in lines if l["order"] == "later"}
S = {"full_aircraft": sc(full, "every BOM line, qty as BOM"), "mvp_tethered_hover": sc(mvp, "airframe + propulsion + minimal power/avionics, 1 pack, no GPS/pitot (EST: not needed for tethered hover), no ground gear"),
 "shared_ground_gear": sc({i: full[i] for i in GROUND}, "charger, bags, meters, stand, test rigs, pad candidates"),
 "second_airframe_increment": sc(second, "airframe + new props, splice wire, harness, linkage, FC pads; motors/ESC/FC/GPS/RX/servos/packs/radio/charger reused; whole-stock upper bound"),
 "order_1_bom_prices": sc(o1, "lines tagged Order 1 at BOM-A.csv prices (ORDER-1.csv lists V07 SparkFun $34.95, BOM now Amazon $21.30)"),
 "later_lines": sc(later, "lines not in Order 1 (Order 1b Dec and after 29 Jan, SCHEDULE-A)")}
for k, v in ev.items(): S[k] = sc(v, notes[k])
res = bom_a.reserve(); t = bom_a.totals()
js = dict(source="BOM-A.csv via bom_a.py; judgements per line from repo docs", tax_rate=TAX, faa=bom_a.FAA, budget=bom_a.BUDGET, goods_total=round(sum(full.values()), 2),
  overheads=[dict(id="TAX", **{"class": "shipping-tax"}, total_cost=round(t["tax"], 2)), dict(id="SHIP", **{"class": "shipping-tax"}, total_cost=round(t["ship"], 2)),
             dict(id="FAA", **{"class": "shipping-tax"}, total_cost=bom_a.FAA), dict(id="RESERVE", **{"class": "shipping-tax"}, total_cost=round(res, 2))],
  spend=round(t["spend"], 2), reserve=round(res, 2), lines=lines, scenarios=S)
json.dump(js, open(os.path.join(H, "out", "mfg_strategy.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for k, v in S.items(): print(f"{k:28s} goods {v['total']:9.2f} +tax {v['tax']:7.2f} +ship {v['shipping_est']:6.2f} = {v['with_tax_ship']:9.2f}")
print("spend", js["spend"], "reserve", js["reserve"], "goods", js["goods_total"])
