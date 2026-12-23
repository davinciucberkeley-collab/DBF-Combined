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
        air = line("R01") * f + sum(r[3] * r[4] for r in rows if r[0] in tubes) + 0.5 * line("R03") * f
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
def _run(gates, start, repair, redo, recess, booked, p, crash):
    r0, r1 = (date.fromisoformat(x) for x in recess)

    def rate(d):
        return (booked + (1 if r0 <= d <= r1 else 0)) * p

    def advance(d, need):
        while need > 0:
            r = rate(d)
            if need <= r:
                return d + td(days=round(7 * need / r))
            need -= r
            d += td(days=7)
        return d
    d, end = start, start
    for i, n in enumerate(gates):
        d = advance(d, n)
        end = d
        if crash and i == 3:                                   # after F04: repair loop, then F04 repeated
            d += td(days=repair)
            d = advance(d, redo)
            end = d
    return end


@kit.calc("CALC-A-SCHED", equation="schedule_a.py: gates F01-F06 at booked x p mornings a week, one crash loop after F04; slack = deadline - end of F06; latest-safe F01 start by search",
          inputs={"gates": "P:sched.gates", "start": "P:sched.start", "deadline": "P:sched.deadline", "repair": "P:sched.repair_days", "redo": "P:sched.redo",
                  "recess": "P:sched.recess", "booked": "P:sched.booked", "p": "P:sched.p_fly", "p_sens": "P:sched.p_fly_sens", "req_f01": "P:sched.latest_safe_f01"})
def schedule(gates, start, deadline, repair, redo, recess, booked, p, p_sens, req_f01):
    s, dl = date.fromisoformat(start), date.fromisoformat(deadline)
    end = _run(gates, s, repair, redo, recess, booked, p, True)
    late = s
    while _run(gates, late, repair, redo, recess, booked, p, True) > dl:
        late -= td(days=1)
    while _run(gates, late + td(days=1), repair, redo, recess, booked, p, True) <= dl:
        late += td(days=1)
    end_sens = _run(gates, s, repair, redo, recess, booked, p_sens, True)
    return {"slack_days": (dl - end).days, "f01_slack_days": (late - s).days, "f01_to_req_days": (date.fromisoformat(req_f01) - s).days,
            "slack_sens_days": (dl - end_sens).days}


kit.claim("CL-A-SCHED-SLACK", "Slack between the end of F06 and 2027-04-30 (baseline)", calc="CALC-A-SCHED", output="slack_days", unit="d", limit=(">=", 0),
          verifies=["A-U2"], how="Input is the plan WITHOUT the coupon tests. With 48 h EST of coupon tests (schedule_a.py, T-304) F01 moves to 2 Mar 2027 and the slack is -11 d. Decision open (audit E4-6). Basis: F01 starts Tue 16 Feb 2027, 4 booked mornings a week, p 0.72 EST, one crash loop, F06 ends 28 Apr; Jacobs reopening 19 Jan is ASSUMED.")
kit.claim("CL-A-SCHED-F01", "Latest-safe F01 start minus the planned start (16 Feb, AM-037)", calc="CALC-A-SCHED", output="f01_slack_days", unit="d", limit=(">=", 0),
          verifies=["A-D8"], how="Input is the plan WITHOUT the coupon tests. With 48 h EST of coupon tests (schedule_a.py, T-304) F01 moves to 2 Mar 2027 and the slack is -11 d. Decision open (audit E4-6). Latest safe start 18 Feb against the planned 16 Feb.")
kit.claim("CL-A-SCHED-F01-DATE", "Days from the planned F01 start (16 Feb) to the 2027-02-18 trigger", calc="CALC-A-SCHED", output="f01_to_req_days", unit="d", limit=(">=", 0),
          verifies=["A-D8"], how="Input is the plan WITHOUT the coupon tests. With 48 h EST of coupon tests (schedule_a.py, T-304) F01 moves to 2 Mar 2027 and the slack is -11 d. Decision open (audit E4-6). First tethered hover 16-21 Feb against the 2027-02-18 trigger (BOARD QP-3 R4).")
kit.claim("CL-A-SCHED-SENS", "Slack at p 0.60 (sensitivity, not the baseline)", calc="CALC-A-SCHED", output="slack_sens_days", unit="d",
          how="Input is the plan WITHOUT the coupon tests. With 48 h EST of coupon tests (schedule_a.py, T-304) F01 moves to 2 Mar 2027 and the slack is -11 d. Decision open (audit E4-6).", note="Sensitivity, no limit stated: at p 0.60 the plan ends 13 days after the deadline from the 16 Feb start, with 4 booked mornings and one crash loop.")


# ================================================================ transport
@kit.calc("CALC-A-BOX", equation="max over the three sorted dimensions of packed / limit (1.0 = exactly at the box limit)", assumes=["ASM-A-TRUNK"],
          inputs={"box": "P:box.packed_m", "lim": "P:req.box_limit_m"}, output="ratio")
def box_fit(box, lim):
    return max(a / b for a, b in zip(sorted(box, reverse=True), sorted(lim, reverse=True)))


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
