# Duration convention: whole-note units.

"""The SPAN SCHEDULE (spec section 7, design sections 4.2 and 8) -- the planner draw the Stage-2
engine deferred and never returned to, and the engine's ONE source of span-to-span contrast.

Without it the solver appends cells until the body is full, ordering candidates by a cost that
reads a single integer (the generator's last pitch-level) over a constraint field that repeats with
the canon distance. That is a memoryless walk over a periodic field -- a finite-state machine, so it
enters a limit cycle and the dux repeats itself verbatim (design section 11.7, finding #0349). The
schedule breaks the cycle at the root: each span carries a drawn cell FAMILY, so the same last
pitch-level at a different span orders its candidates differently and the machine's state includes
where in the piece it stands.

The ONE RNG use of the engine (A005): the families and the span lengths. Seeded from the brief, so
the draw's solve and the render's solve tile identically. Pure of I/O.
"""

from fractions import Fraction

from common.constants import CANON_SPAN_GRID
from rng import RngSource

from canon.canon_schedule import SpanSlot


def _grid_lengths(*, bar_length: Fraction) -> tuple[Fraction, ...]:
    """The span-length grid in whole-note units, longest first (a longer span is preferred, so a
    body is articulated in bars rather than minced into half-bars)."""
    return tuple(sorted((f * bar_length for f in CANON_SPAN_GRID), reverse=True))


def _draw_length(*, room: Fraction, lengths: tuple[Fraction, ...], rng: RngSource) -> Fraction:
    """A span length that fits `room` exactly or leaves another whole grid step behind it, so the
    tiling never strands a remainder shorter than the smallest grid step. All of `room` when it is
    already shorter than the smallest step (the last span of a key station)."""
    fits = [x for x in lengths if x <= room and (room - x == 0 or room - x >= lengths[-1])]
    return rng.choice(fits) if fits else room


def span_schedule(
    *, keys: tuple[SpanSlot, ...], opening_end: Fraction, body_end: Fraction,
    bar_length: Fraction, families: tuple[str, ...], rng: RngSource,
    opening_sequences: tuple[Fraction, ...] = (),
) -> tuple[SpanSlot, ...]:
    """Tile `[opening_end, body_end)` with material spans on the whole-bar / half-bar grid, each
    inside ONE key station of `keys` (so a span never straddles a modulation) and each carrying a
    family drawn from `families` (multiplicity = weight). Asserts the tiling."""
    assert families, "a span schedule needs a non-empty family distribution"
    assert opening_end < body_end, (
        f"the opening ({opening_end}) must end before the body ({body_end}); a canon whose "
        f"subject fills the whole body has no continuation to schedule"
    )
    lengths = _grid_lengths(bar_length=bar_length)
    out: list[SpanSlot] = []
    cursor: Fraction = opening_end
    next_sequence: Fraction = opening_end
    for station in keys:
        while cursor < min(station.end, body_end):
            room: Fraction = min(station.end, body_end) - cursor
            sequence = max((length for length in opening_sequences if length <= room),
                           default=Fraction(0)) if cursor >= next_sequence else Fraction(0)
            step = sequence or _draw_length(room=room, lengths=lengths, rng=rng)
            family = "seq" if sequence else rng.choice(families)
            out.append(SpanSlot(start=cursor, end=cursor + step, key=station.key, family=family))
            cursor += step
            if sequence:
                next_sequence = cursor + opening_end  # lawcheck: L028 wait one subject duration between sequences
    assert out and out[0].start == opening_end and out[-1].end == body_end, (
        f"the span schedule must tile [{opening_end}, {body_end}); got "
        f"{out[0].start if out else None}..{out[-1].end if out else None}"
    )
    return tuple(out)


def span_at(*, schedule: tuple[SpanSlot, ...], onset: Fraction) -> SpanSlot:
    """The span a generator-time onset falls in. A span is a REGION the solver fills with one or
    more cells, not a slot holding exactly one: measured, an exact one-cell-per-span tiling is
    feasible only when the vocabulary's DURATIONS are dense (the real 19-note audition subject
    solves a whole body in 21 nodes with no backtracking, an 8-note all-quarter subject cannot fill
    a half-bar span with anything but a two-note cell and thrashes). Requiring the equality buys no
    music -- the family preference that breaks the limit cycle works the same over a region -- and
    costs feasibility, so the region reading is the one built (design section 11.7)."""
    for s in schedule:
        if s.start <= onset < s.end:
            return s
    return schedule[-1]
