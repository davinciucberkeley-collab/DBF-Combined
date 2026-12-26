"""order_lists_a.py (T-330, D-291): writes the order lists from BOM-A.csv, so prices live in one place.
    python -I redesign/qp/A/order_lists_a.py            writes ORDER-TP1.csv and ORDER-1.csv, prints the totals
ORDER-TP1.csv: what the bench test TP-1 needs (AM-458 D2). ORDER-1.csv: every other BOM line, held until TP-1 has passed (plan: Fri 2027-01-22, SCHEDULE-A.md).
Nobody but Dillon places an order. The totals carry tax and the estimated shipping of bom_a.py; the crash reserve is money kept, not an order."""
import csv, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import bom_a  # noqa: E402
# BOM id: (quantity in the first order, why TP-1 needs it)
TP1 = {
    "P01": (1, "the motor under test"), "P02": (1, "the propellers under test (one MR, one MRP); flight set"), "P04": (1, "speed controller; one channel runs the motor"),
    "W01": (1, "pack for the 14.9 V and fresh-pack sweeps. If it is not back in stock when this list is ordered (Fri 8 Jan at the latest): GNB 4S 2800 100C, $38, paid with this line's $54.99, see the BOM note"),
    "W02": (1, "charges the pack; the stand itself runs it down to 14.9 V at rest"), "V01": (1, "not needed by TP-1: rides along so that the charger order reaches $99 and ships free; fits any aircraft"),
    "V06": (1, "cells for the radio; same order"), "W03": (1, "charging pouch, same parcel as the pack"), "W04": (1, "battery storage"),
    "W05": (1, "joints on the stand"), "W06": (1, "motor screws"), "W07": (20, "the stand uses the flight phase leads (TP-1 step 2)"), "W11": (2, "battery leads"),
    "W13": (1, "signal lead from the watt meter to the speed controller"), "W15": (1, "battery-side plugs"), "W16": (1, "flux for the stand joints (solder is provided at Jacobs)"), "G01": (1, "volts, amps, watts; its signal output drives the speed controller"),
    "G02": (1, "thrust"), "G07": (1, "weighs the pack; the load-cell reference is 100 nickels (TP-1 step 1)"), "G08": (1, "motor-base temperature, stop at 55 C"), "G09": (1, "phase-lead resistance, polarity"), "G03": (1, "the stand"),
    "V03": (1, "drives the speed controller if it refuses the watt meter signal; same parcel; firmware and spin-cap checks can start"), "T9": (1, "reads the load cell"), "W12": (4, "load cell and logger wiring"), "C09": (4, "eye protection at the propeller"), "C10": (1, "battery fire: sand"), "W18": (1, "logger to laptop"),
    "G05": (1, "not needed by TP-1: the wind readings at the field start in January (SCHEDULE-A.md)"), "G11": (1, "stripper, cutter and knife for the stand wiring"),
}
# main-order lines that are not bought on the main order day unless the named condition is met
LATER = {"V08": "RESERVED: buy only if the field is not an FAA-recognized area (AM-459)"}
SHIP = {"RMRC": 10.71, "RDQ": 10.71, "Wiremasters": 10.71}      # EST, bom_a.py; the other groups in this list ship free or are local
COLS = ["order_id", "bom_id", "vendor", "item", "qty", "unit_usd", "line_usd", "flag", "status", "date_checked", "why", "url"]


def write(name, prefix, lines, ship, label):
    goods = sum(q * r["u"] for r, q, _ in lines); tax = goods * bom_a.TAX
    out = [[f"{prefix}-{k:02d}", r["id"], r["ship_group"], r["item"], f"{q:g}", f"{r['u']:.2f}", f"{q * r['u']:.2f}", r["flag"], r["status"], r["date_checked"], why, r["source_url"]]
           for k, (r, q, why) in enumerate(lines, 1)]
    for t, v, w in (("Goods", goods, ""), ("Tax 10.25 %", tax, ""), ("Shipping", ship, "EST"), (label, goods + tax + ship, "EST")):
        out.append(["TOTAL", "", "", t, "", "", f"{v:.2f}", w, "", "", "", ""])
    with open(os.path.join(H, name), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(COLS); w.writerows(out)
    return goods + tax + ship


def main():
    ids = {r["id"] for r in bom_a.rows}
    assert not set(TP1) - ids, set(TP1) - ids
    a = [(r, TP1[r["id"]][0], TP1[r["id"]][1]) for r in bom_a.rows if r["id"] in TP1]
    b = [(r, r["qty"] - (TP1[r["id"]][0] if r["id"] in TP1 else 0), LATER.get(r["id"], "")) for r in bom_a.rows]
    b = [x for x in b if x[1] > 0 and x[0]["u"] > 0]
    s1 = sum(SHIP.get(g, 0) for g in {r["ship_group"] for r, _, _ in a}); s2 = bom_a.ship() - s1
    t1, t2 = write("ORDER-TP1.csv", "TP1", a, s1, "FIRST ORDER TOTAL"), write("ORDER-1.csv", "O1", b, s2, "MAIN ORDER TOTAL (held)")
    spend = bom_a.totals()["spend"] - bom_a.FAA
    assert abs(t1 + t2 - spend) < 0.005, (t1, t2, spend)
    ride = sum(r["u"] for r in bom_a.rows if r["id"] in ("V01", "V06")) * (1 + bom_a.TAX)
    print(f"first order {t1:.2f} ({len(a)} lines; {ride:.2f} of it is the radio and its cells)\nmain order  {t2:.2f} ({len(b)} lines, held)\nFAA {bom_a.FAA:.2f}, crash reserve {bom_a.reserve():.2f}, total {bom_a.totals()['total']:.2f}")


if __name__ == "__main__":
    main()
