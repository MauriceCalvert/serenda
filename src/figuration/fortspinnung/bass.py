"""The bass as a first-class figure with an INTENSITY knob (grammar Move 1 +
the density axis).

S1 shipped a bare HELD ROOT. The Bach prelude grammar arpeggiates both voices
(bach_prelude_grammar.md), and a voice's *intensity* -- how finely it subdivides
its span -- is the density axis. It is the primitive the carrier-swap dialogue
(Step 3) rides on: the LEAD runs, the FOLLOWER dials down, and the swap trades
intensities so the ear always knows who leads (operator, 2026-07-02).

Intensity is an ORDERED scale (notes per chord, least to most active):
  held     0  -- one sustained root, full span (the S1 default; byte-identical;
                 the lowest, most stable rung).
  sparse   2  -- a light descending broken dyad -- clears the field for the lead.
  broken   3  -- the descending broken-chord shipped 2026-07-02 ("great, intense").
  running  *  -- fills the 16th grid (lead intensity; for when the bass leads).

The arpeggiation DESCENDS from the bass anchor (contrary to the typically
ascending mined head), which measures clean (0 parallel perfect 5th/8ve motions
vs the soprano). This is still a FIXED arpeggiation, not the voice-led answer
(Step 3); the intensity knob is what makes the future lead/follower switch
audible. (A 16th both-hands "lockstep" texture was auditioned and ruled "no
good"; the intensity scale supersedes it.)
"""

from fractions import Fraction

from figuration.fortspinnung.engine import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.figure import chord_tone_ladder

_SIXTEENTH: Fraction = Fraction(1, 16)
# Note counts per chord for the fixed intensities; ``running`` fills the grid.
_FIXED_COUNT: dict[str, int] = {"sparse": 2, "broken": 3}
INTENSITIES: tuple[str, ...] = ("held", "sparse", "broken", "running")


def _sixteenths(span: Fraction) -> int:
    """The whole number of 16ths in *span* (the bass shares the 16th grid)."""
    k = span / _SIXTEENTH
    assert k.denominator == 1, f"span {span} is not a whole number of 16ths"
    return int(k)


def _distribute(span: Fraction, count: int) -> list[Fraction]:
    """*count* durations tiling *span* on the 16th grid, the extra 16ths landing
    on the earliest notes (a natural agogic weight at each chord's attack). E.g.
    5 sixteenths into 3 -> [2/16, 2/16, 1/16]; into 2 -> [3/16, 2/16]."""
    k = _sixteenths(span)
    assert 1 <= count <= k, f"bass note count {count} must be in 1..{k} for span {span}"
    base, extra = divmod(k, count)
    return [Fraction(base + (1 if i < extra else 0), 16) for i in range(count)]


def _broken_pitches(
    pcs: frozenset[int], reg: RegisterProfile, count: int, direction: int,
) -> list[int]:
    """*count* chord tones stepping ``direction`` rungs along the low-register
    chord-tone ladder from the nearest rung to the bass anchor -- a broken chord
    (adjacent ladder rungs are successive chord tones)."""
    ladder = chord_tone_ladder(pcs, reg.bass_anchor, reg.ladder_half)
    assert ladder, f"empty bass ladder for pcs {sorted(pcs)} at anchor {reg.bass_anchor}"
    idx: int = min(range(len(ladder)), key=lambda k: abs(ladder[k] - reg.bass_anchor))
    out: list[int] = [ladder[idx]]
    for _ in range(1, count):
        idx = max(0, min(len(ladder) - 1, idx + direction))
        out.append(ladder[idx])
    return out


def render_bass(
    *,
    intensity: str,
    pcs: frozenset[int],
    root_pc: int,
    reg: RegisterProfile,
    onset: Fraction,
    span: Fraction,
    direction: int = -1,
) -> list[PeriodEvent]:
    """The bass events under one chord over ``[onset, onset+span)`` at the given
    ``intensity``. ``held`` reproduces the S1 sustained root exactly; the
    arpeggiated intensities descend a broken chord at rising note density."""
    assert intensity in INTENSITIES, (
        f"bass intensity must be one of {list(INTENSITIES)}, got {intensity!r}"
    )
    if intensity == "held":
        return [PeriodEvent(onset, span, root_pc + reg.bass_base, 1)]
    count: int = _sixteenths(span) if intensity == "running" else _FIXED_COUNT[intensity]
    durations: list[Fraction] = _distribute(span, count)
    pitches: list[int] = _broken_pitches(pcs, reg, count, direction)
    events: list[PeriodEvent] = []
    t: Fraction = onset
    for m, d in zip(pitches, durations):
        events.append(PeriodEvent(t, d, m, 1))
        t += d
    return events
