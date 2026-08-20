# canon

The **strict canon**: voice 2 IS voice 1 shifted by a fixed distance and a fixed interval,
for the whole piece. Everywhere else in the engine both voices are composed; here only the
DUX is, and the comes is minted from it by the lock — which is why a canon cannot be a knob
on the imitative Form, whose answer is freely developed (finding #0136).

**The lock**

- `canon_lock.py` — loads and GATES the genre YAML `canon:` block (the type itself is
  `common/domain_canon.py`, so the brief can carry it). Two co-design conditions, refused
  loudly rather than relaxed (L021): the interval must be a whole number of octaves, and the
  distance must equal the harmonic ground's period.
- `canon_band.py` — the dux's register band, exactly |interval| wide, so the derived voice can
  never cross its model (L004 by construction). `notional_band` is the octave-invariant band a
  rehearsal reasons in before the scoring is known.

**The line**

- `canon_cells.py` — the generated subject re-barred into per-bar (duration, degree) cells,
  rotated one place per canonic cycle so the two voices interleave.
- `canon_seat.py` — the diatonic seats a dux note may take: the motive's target sequenced onto
  the slot's chord, and its narrow neighbourhood.
- `canon_gate.py` — the at-source counterpoint gate, read off the piece checker's own
  authorities (D010: guards detect, generators prevent).
- `canon_line.py` — writes the dux left to right and mints the comes in the same breath, then
  appends the free two-voice cadential coda that lands the canon home.
- `canon_spans.py` — the ground tiled in whole cycles, a final V->I coda span, its grid, and its
  invariant subset (no cadence stamp; whole cycles for the body, then the coda).
- `canon_draw.py` — feasibility at the DRAW: rehearse the whole canon per drawn subject, keep
  the first that admits one, refuse loudly after the budget.

**The invariant**

- `canon_invariant.py` — the falsifiable statement: the comes is a BIJECTION onto the dux
  shifted by the lock. `render_body` asserts it on every compose, and
  `tests/canon_invariant_test.py` ships the fixtures it must reject (a comes off by a
  semitone, by a beat, by a duration, one dropped, one added).
