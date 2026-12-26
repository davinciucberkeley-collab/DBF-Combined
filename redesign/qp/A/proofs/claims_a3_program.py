"""Concept A proof chain, part 3: cost (G7, budget), schedule, transport, 3-D gates.

Cost re-computes the BOM roll-up (bom_a.py arithmetic) from the BOM-A.csv rows held in params-A.json; the schedule re-runs
schedule_a.py's gate model from the start date in params-A.json (the plan without the coupon tests). The 3-D gate counts are read from the stored collision and assembly outputs (cad/out/*.json): the Blender
collision run and the sweep are not re-run here. Run via run_all.py.
"""
import sys
from datetime import date, timedelta as td
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "proofs"))     # redesign/proofs
import proofkit as pk  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from claimhelp_a import make_stored, pin, read_value  # noqa: E402,F401

kit = pk.Kit(__file__, params=["../params-A.json"], out="claims.a3_program.json")
stored = make_stored(kit)


# ================================================================ cost
@kit.calc("CALC-A-COST", equation="total = goods x (1 + tax) + shipping + FAA + crash reserve; +30 % on the unverified lines for the margin (bom_a.py)",
          inputs={"rows": "P:cost.bom_rows", "tax": "P:cost.tax", "faa": "P:cost.faa_usd", "ship": "P:cost.ship_usd", "bump": "P:cost.bump",
                  "tubes": "P:cost.reserve_tube_ids", "rship": "P:cost.reserve_ship_usd", "budget": "P:req.budget_usd"})
def bom_cost(rows, tax, faa, ship, bump, tubes, rship, budget):
    sh = dict(ship)
    shipping = sum(sh[g] for g in {r[2] for r in rows})
    line = lambda i: next(r[4] for r in rows if r[0] == i)

    def total(b):
        goods = sum(q * u * (1 + (b if unv else 0)) for _, _, _, q, u, unv in rows)
        f = 1 + b
        air = line("R01") * f + sum(n * line(i) for i, n in tubes) + 0.5 * line("R03") * f
        reserve = (line("W01") + line("P01") + line("M01") + air) * (1 + tax) + sum(rship)
        return goods * (1 + tax) + shipping + faa + reserve, reserve
    t0, r0 = total(0.0)
    t30, r30 = total(bump)
    return {"total_usd": t0, "total_30_usd": t30, "margin_usd": budget - t0, "margin_30_usd": budget - t30, "reserve_usd": r0, "shipping_usd": shipping}


kit.claim("CL-A-COST-TOTAL", "BOM total incl. tax, shipping, FAA and crash reserve (by its definition, AM-018)", calc="CALC-A-COST", output="total_usd", unit="USD", limit=("<=", "P:req.budget_usd"),
          verifies=["A-U1"], how="python -I qp/A/bom_a.py (reads BOM-A.csv) gives the same total and margin. AM-013: the only budget gate is the total incl. crash reserve <= $2,000.")
kit.claim("CL-A-COST-MARGIN30", "Margin to $2,000 if the unverified lines run 30 % over (information only, AM-013)", calc="CALC-A-COST", output="margin_30_usd", unit="USD",
          verifies=["A-U1"], how="python -I qp/A/bom_a.py; the board G7 rule (margin >= $100 at +30 %) is information only since AM-013.")
kit.claim("CL-A-COST-BUDGET", "BOM total with the unverified lines +30 % (information only, AM-013)", calc="CALC-A-COST", output="total_30_usd", unit="USD",
          verifies=["A-U1"], how="python -I qp/A/bom_a.py; information only since AM-013; Makers Pass outside the budget (user, memory).")


# ================================================================ schedule
def _run(gates, start, repair, redo, recess, booked, p, crash, closed=()):
    shut = [(date.fromisoformat(a), date.fromisoformat(b)) for a, b in closed]           # closed days do not count in the repair when it waits for the shop
    r0, r1 = (date.fromisoformat(x) for x in recess)

    def rate(d, q):
        return (booked + (1 if r0 <= d <= r1 else 0)) * q

    def advance(d, need, q):
        while need > 0:
            r = rate(d, q)
            if need <= r:
                return d + td(days=round(7 * need / r))
            need -= r
            d += td(days=7)
        return d
    d, end = start, start
    for i, n in enumerate(gates):
        q = p[i] if isinstance(p, (list, tuple)) else p         # share of flyable mornings, per gate (D-300)
        d = advance(d, n, q)
        end = d
        if crash and i == 3:                                   # after F04: repair loop, then F04 repeated
            n = repair
            while n > 0:
                n -= 0 if any(a <= d <= b for a, b in shut) else 1
                d += td(days=1)
            d = advance(d, redo, q)
            end = d
    return end


@kit.calc("CALC-A-SCHED", equation="schedule_a.py: gates F01-F06 at booked x p mornings a week, p per gate from the wind limit of the flight card, one crash loop after F04; slack = deadline - end of F06; latest-safe F01 start by search",
          inputs={"gates": "P:sched.gates", "start": "P:sched.start", "deadline": "P:sched.deadline", "repair": "P:sched.repair_days", "redo": "P:sched.redo",
                  "recess": "P:sched.recess", "booked": "P:sched.booked", "p": "P:sched.p_fly", "p_sens": "P:sched.p_fly_sens", "req_f01": "P:sched.latest_safe_f01", "closed": "P:sched.closed"})
def schedule(gates, start, deadline, repair, redo, recess, booked, p, p_sens, req_f01, closed):
    s, dl = date.fromisoformat(start), date.fromisoformat(deadline)
    end = _run(gates, s, repair, redo, recess, booked, p, True)
    late = s
    while _run(gates, late, repair, redo, recess, booked, p, True) > dl:
        late -= td(days=1)
    while _run(gates, late + td(days=1), repair, redo, recess, booked, p, True) <= dl:
        late += td(days=1)
    end_sens = _run(gates, s, repair, redo, recess, booked, p_sens, True)
    return {"slack_days": (dl - end).days, "f01_slack_days": (late - s).days, "f01_to_req_days": (date.fromisoformat(req_f01) - s).days,
            "slack_sens_days": (dl - end_sens).days, "slack_wait_days": (dl - _run(gates, s, repair, redo, recess, booked, p, True, closed)).days}


kit.claim("CL-A-SCHED-SLACK", "Slack between the end of F06 and 2027-04-30 (baseline)", calc="CALC-A-SCHED", output="slack_days", unit="d", limit=(">=", 0),
          verifies=["A-U2"], how="Plan: 40 team hours a week (AM-458 D16), 48 h EST of coupon tests included, main order after TP-1 on 22 Jan, one repair set made before Jacobs closes on 20 Mar. If the main order waits for 29 Jan the plan ends 4 days late; everything ordered at once gives +11 d (schedule_a.py). Basis: F01 starts Wed 17 Feb 2027, 5 booked mornings a week, 66 % of them under the hover wind limit of 2.5 m/s (F01, F02) and 58 % under the limit for flights with a transition (F03 to F06), EST, one crash loop, F06 ends 27 Apr. With 4 mornings a week it ends 11 May, 11 days late. Five mornings take 51 to 55 team hours a week in the flight weeks, more than the 40 of AM-458 D16 (T-411, docs: SCHEDULE-A.md). Jacobs reopening 19 Jan is ASSUMED.")
kit.claim("CL-A-SCHED-F01", "Latest-safe F01 start minus the planned start (17 Feb, AM-037)", calc="CALC-A-SCHED", output="f01_slack_days", unit="d", limit=(">=", 0),
          verifies=["A-D8"], how="Plan: 40 team hours a week (AM-458 D16), 48 h EST of coupon tests included, main order after TP-1 on 22 Jan, one repair set made before Jacobs closes on 20 Mar. If the main order waits for 29 Jan the plan ends 4 days late; everything ordered at once gives +11 d (schedule_a.py). Latest safe start 20 Feb against the planned 17 Feb.")
kit.claim("CL-A-SCHED-F01-DATE", "Days from the planned F01 start (17 Feb) to the 2027-02-18 trigger", calc="CALC-A-SCHED", output="f01_to_req_days", unit="d", limit=(">=", 0),
          verifies=["A-D8"], how="Plan: 40 team hours a week (AM-458 D16), 48 h EST of coupon tests included, main order after TP-1 on 22 Jan, one repair set made before Jacobs closes on 20 Mar. If the main order waits for 29 Jan the plan ends 4 days late; everything ordered at once gives +11 d (schedule_a.py). First tethered hover 17-22 Feb against the 2027-02-18 trigger (BOARD QP-3 R4).")
kit.claim("CL-A-SCHED-SENS", "Slack if only 45 % of the mornings are calm enough for a transition (sensitivity, not the baseline)", calc="CALC-A-SCHED", output="slack_sens_days", unit="d",
          how="Plan: 40 team hours a week (AM-458 D16), 48 h EST of coupon tests included, main order after TP-1 on 22 Jan, one repair set made before Jacobs closes on 20 Mar. If the main order waits for 29 Jan the plan ends 4 days late; everything ordered at once gives +11 d (schedule_a.py).", note="Sensitivity, no limit stated: 45 % is the share of Oakland mornings at 1.5 m/s or less. The plan then ends 9 days after the deadline; a sixth booked morning a week brings it back to 1 day before.")

kit.claim("CL-A-SCHED-REPAIR-WAITS", "Slack if the crash repair waits for Jacobs to open again on 29 March (information)", calc="CALC-A-SCHED", output="slack_wait_days", unit="d",
          how="Cut and print one repair set (arms, cups, ribs, feet) before Sat 20 Mar and agree on a room for gluing. Without that the plan ends 5 days late; 6 booked mornings a week or ordering everything at once bring it back in (schedule_a.py).", note="Information, no limit: it shows what the plan depends on. Review T-342 B3.")


# ================================================================ transport
@kit.calc("CALC-A-BOX", equation="max over the three sorted dimensions of packed / limit (1.0 = exactly at the box limit)", assumes=["ASM-A-TRUNK"],
          inputs={"box": "P:box.packed_m", "lim": "P:req.box_limit_m"}, output="ratio")
def box_fit(box, lim):
    return max(a / b for a, b in zip(sorted(box, reverse=True), sorted(lim, reverse=True)))


@kit.calc("CALC-A-SEDAN", equation="per sedan: max(span / inside width, span / (0.95 x lid opening width), length / floor length, height / inside height, height / (0.95 x lid opening height)), aircraft flat with the span across the car; worst of the three mid-size cars, and how many of all seven fit",
          inputs={"box": "P:box.packed_m", "cars": "P:box.sedan", "cut": "P:box.sedan_opening_factor", "n_mid": "P:box.sedan_mid"})
def sedan_fit(box, cars, cut, n_mid):
    span, length, height = (v / 0.0254 for v in sorted(box, reverse=True))
    q = [max(span / w, span / (cut * ow), length / fl, height / h, height / (cut * oh)) for _, w, fl, h, ow, oh in cars]
    return {"ratio": max(q[:n_mid]), "worst_all": max(q), "n_fit": sum(x <= 1.0 for x in q)}


kit.claim("CL-A-SEDAN-FIT", "Packed aircraft against the trunks of three mid-size sedans (Camry, Accord, Altima), worst dimension (1.0 = just fits)", calc="CALC-A-SEDAN", output="ratio", unit="-", limit=("<=", 1.0),
          verifies=["A-U3"], how="Try a 0.95 x 0.50 x 0.39 m cardboard box in the car that will be used.", note="Trunk sizes come from a secondary site and are mostly estimates; its own 5 % allowance is taken off the lid openings. Of the compact cars only the Civic fits; Sentra, Elantra and Corolla do not (CL-A-SEDAN-COUNT).")
kit.claim("CL-A-SEDAN-COUNT", "How many of seven common sedans take the packed aircraft, with the 5 % allowance (information)", calc="CALC-A-SEDAN", output="n_fit", unit="-",
          how="Try the cardboard box in the car that will be used.", note="Information, no limit: Camry, Accord, Altima and Civic fit. The Sentra is 0.9 % and the Elantra 2.1 % over at the lid opening with the allowance; the Corolla is 0.4 in too narrow inside.")
kit.claim("CL-A-BOX-FIT", "Packed box against the 1.2 x 0.5 x 0.4 m car-trunk box", calc="CALC-A-BOX", output="ratio", unit="-", limit=("<=", 1.0),
          verifies=["A-U3"], assumes=["ASM-A-TRUNK"], how="Measure the team's car trunk opening and floor (subsystems/transport/CAR-FIT.md procedure) and the packed aircraft with props on.",
          note="limit 1.0 = the C3(a) box limit; the width 0.50 m sits exactly on the 0.50 m limit (ratio 1.00).")


# ================================================================ 3-D gates (stored outputs of collide_a.py and a_assembly.py)
CAD_PARTS = ["WNG-006-R", "WNG-006-L", "WNG-008-RU", "WNG-008-RL", "WNG-008-LU", "WNG-008-LL"]
stored("CL-A-COLL-COUNT", "Part overlaps deeper than the tolerance (neutral, +-20, +-21 deg)", "P:cad3d.n_over_tol", "-", limit=("<=", 0), verifies=["A-U4"], parts=CAD_PARTS,
       how="python -I qp/A/cad/collide_a.py (Blender, 78 parts, 175 bodies, 0.05 mm); A_ELEV_POSE=20|22 for the other poses.",
       equation="count of hits with depth > tolerance in cad/out/report_d212r3_pose20.json and report_d212r3_pose21.json; read, not re-run")
stored("CL-A-COLL-DEPTH", "Deepest part overlap at any reachable pose", "P:cad3d.max_depth_mm", "mm", limit=("<=", "P:req.coll_tol_mm"), verifies=["A-U4"], parts=["WNG-007-R", "WNG-007-L", "WNG-008-RU", "WNG-008-LU", "HWC-001", "HWC-003"],
       how="collide_a.py report after D-212 rev 3 (report_d212r3_pose21.json, review r3 m-9): ten static hits, all under the 0.05 mm gate, the deepest one M2 nut on its screw shank (0.034 mm, HWC-003 on HWC-001); the +-21 deg poses show none (the 0.042 mm balance-tab contact of the pre-D-212 report_pose21.json is gone). The +-20 deg poses (the commanded endpoints, BUILD D5b) are read from report_d212r3_pose20.json (rev 3, rerun 2026-11-19, 0 hits, static identical); +-22 deg is past the stop and is not a reachable pose.",
       equation="largest depth_mm over the reachable poses in report_d212r3_pose21.json and report_d212r3_pose20.json; read, not re-run")
stored("CL-A-WIRE-ENDS", "Wire ends not seated in a part", "P:cad3d.wire_ends_open", "-", limit=("<=", 0), verifies=["A-U4"], how="collide_a.py wire_ends check (strands per wire_inventory.json).",
       equation="len(wire_ends) in cad/out/report.json; read, not re-run")
stored("CL-A-WIRE-FOLDS", "Wire folds (kinks)", "P:cad3d.wire_kinks", "-", limit=("<=", 0), verifies=["A-U4"], how="collide_a.py kinks check.", equation="len(kinks) in cad/out/report.json; read, not re-run")
stored("CL-A-ASSY-STEPS", "Plan steps (all 77 of a_assembly_plan.py, main + bench + spar-plug runs) that pass the assembly sweep", "P:cad3d.assy_steps_ok", "-", limit=(">=", "P:cad3d.assy_steps"), verifies=["A-U4"],
       how="python -I qp/A/cad/a_assembly.py: 0 blocked, 0 unsupported, no wire laid before its ends. Definition (T-123c, audit m2): every plan step, including the steps that place no part, counted from cad/out/ASSEMBLY.md; the limit is the step count the build guide states (77), so a step dropped from the sweep fails the claim. Was 60 against 60 (T-099 gates record: 66 steps).",
       equation="rows of cad/out/ASSEMBLY.md with path ok, no blocking pair, nothing unsupported, against the plan step count stated in BUILD-GUIDE-A.md; read, not re-run")
stored("CL-A-ASSY-PARTS", "Parts placed by the build sequence", "P:cad3d.assy_parts_placed", "-", limit=(">=", "P:cad3d.parts"), verifies=["A-U4"],
       how="a_assembly.py: 129 of 129 parts placed (T-099 gates record 2026-11-23), none missing from the sequence.", equation="parts across the steps of cad/out/assembly.json; read, not re-run")

if __name__ == "__main__":
    kit.write()
