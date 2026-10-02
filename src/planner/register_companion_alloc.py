"""A joint secondary node's ALLOCATION and HOLDABILITY rows (stage KB3.8a.2, `output/nvoice_parts/kb3/
design_kb38a_rev.md` revision c; `prelude_voices.md` S4.5 A3, A4; S4.8), split from `register_companion_rows` (M008).

  a4  holdability (S2.12's a4 with the body's ruled reach, `nvoice_parts_build.md` S5): where the runner, the
      principal and the secondary are one body's parts, every chord the window SOUNDS at once -- each runner note n
      of the lane with the member m and the principal's sounding seat -- is one the body's hands can hold
      (`playability.playability_body_reach.body_can_hold` at `body_reach(instrument, hand_span)`, the body's
      `hand_span`). The runner's notes are successive, so the test is per note, never the lane as one chord.
  a3  allocation (S4.8): the secondary's pitch class differs from the principal's sounding one, unless it doubles the
      REGISTER BASS's pc (the foundation part's: the principal's sounding seat, the runner's lane LOW -- its
      lowest planned note, not its root anchor -- or the member itself) AND no distinct-pc member passes the node's
      other rows at that principal seat (computed once per principal seat). No raised pc reaches a node (the members exclude them); "exactly one quality owner" waits for
      S2.9's re-keying, which has no owner to name yet.

Pure; no RNG; the reach is built once per span (it reads a file).
"""
from collections.abc import Callable, Mapping

from common.domain import FigurationSpec, Scoring
from common.domain_model_parts import PITCH_CLASSES
from playability.playability_body_reach import body_can_hold, body_reach
from playability.playability_reach_model import InstrumentReach
from register.span_frame import texture_of
from register.support_seat import planned_runner_lane, planned_runner_notes

Hook = Callable[[Mapping[int, int]], tuple[str, ...]]
Sounding = Callable[[int], int]


def span_reach(*, spec: FigurationSpec, scoring: Scoring) -> InstrumentReach | None:
    """The one body's reach when the span's runner, principal and secondaries are all its parts; None otherwise
    (parts on several bodies hold nothing together, so a4 binds nothing)."""
    assert scoring.formation is not None, "a4: the bodies are the formation's; the scoring has none"
    texture = texture_of(spec=spec)
    parts = [texture.runner, texture.principal, *sorted(texture.sounding_secondaries)]
    bodies = {scoring.assignments[p].body for p in parts}
    if len(bodies) > 1:
        return None
    instrument = scoring.assignments[parts[0]]
    return body_reach(instrument=instrument.stem, hand_span=scoring.formation.body(instrument.body).hand_span)


def holdability_row(*, spec: FigurationSpec, part: int, bar: int, w: int, reach: InstrumentReach | None,
                    sounding: Sounding) -> Hook:
    """The a4 row of window *w* of *bar* (module docstring); a pass-through with no shared body."""
    if reach is None:
        return lambda seats: ()
    notes = sorted(set(planned_runner_notes(spec=spec, bar=bar, w=w)))
    principal = texture_of(spec=spec).principal
    row = f"a4 v{part} bar {bar} w{w}"

    def failed(seats: Mapping[int, int]) -> tuple[str, ...]:
        m, s = seats[part], sounding(seats[principal])
        return (row,) if not all(body_can_hold((n, m, s), reach) for n in notes) else ()
    return failed


def allocated(*, others: Hook, spec: FigurationSpec, part: int, bar: int, w: int, members: tuple[int, ...],
              scoring: Scoring, sounding: Sounding) -> Hook:
    """*others* with the a3 row added (module docstring)."""
    assert scoring.formation is not None, "a3: the register bass is the formation's foundation; the scoring has none"
    texture = texture_of(spec=spec)
    principal, bass = texture.principal, scoring.formation.foundation()
    root_pc = planned_runner_lane(spec=spec, bar=bar, w=w)[0] % PITCH_CLASSES if bass == texture.runner else None
    row = f"a3 v{part} bar {bar} w{w}"
    distinct_passes: dict[int, bool] = {}

    def failed(seats: Mapping[int, int]) -> tuple[str, ...]:
        rows = others(seats)
        m, p = seats[part], seats[principal]
        pc = sounding(p) % PITCH_CLASSES
        if m % PITCH_CLASSES != pc:
            return rows
        bass_pc = {principal: pc, part: m % PITCH_CLASSES}.get(bass, root_pc)
        if p not in distinct_passes:
            distinct_passes[p] = any(not others({principal: p, part: c}) for c in members if c % PITCH_CLASSES != pc)
        return rows if pc == bass_pc and not distinct_passes[p] else rows + (row,)
    return failed
