"""End of a turn of the simulated pilot (used by run_fwd.py turn_to). The pilot turns until the ground track points at the end of the next leg (`lead` deg before it), CRUISE then holds the track.
T-413 (2026-12-24): a wide turn (sensor reads low, so the aircraft is faster) can have the end of the leg inside the turn circle. The track then never points at it: in T410s_sn10_low_w the pilot
circled 30 s, levelled off at any heading and flew straight out over the fence. Now the turn also ends when the angle still to go has stopped falling, 5 deg above its lowest value, after 120 deg of turn."""
def wrap(a): return (a + 180) % 360 - 180
class TurnEnd:
    def __init__(self, crs, side=1, lead=15.0, stop=5.0): self.side, self.lead, self.stop, self.last, self.acc, self.low, self.n = side, lead, stop, crs, 0.0, 999.0, 0
    def step(self, crs, bearing):
        e = self.side * wrap(bearing - crs); self.acc += wrap(crs - self.last); self.last = crs; self.n += 1; turned = self.side * self.acc
        if turned >= 120 and e > 0: self.low = min(self.low, e)
        return self.n > 20 and (0 <= e <= self.lead or (turned >= 120 and (-90 <= e <= self.lead or (e > 0 and e >= self.low + self.stop))))
