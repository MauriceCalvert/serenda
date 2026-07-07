"""The metric-slot figure rider (grammar Move 3 / #0120 Cause 3, first slice).

A ``StepFigure`` names how one chord's figure is realised: the ``grain`` (note
value -- augmentation/diminution), how many of the head's notes to play, and
which RIDER renders it. ``CLASSIC`` is the shipped running-16th full-head
chord-ladder walk (``figure.ride_figure``, byte-identical); ``slots=True``
selects THIS rider: the head walks the DIATONIC ladder with interval
magnitude respected (a mined third travels two scale steps where a step
travels one -- the un-collapse of the +-2-rung law), STRONG slots (even note
indices) land chord tones by construction, and a WEAK slot may carry a
non-chord tone only as an isolated passing/neighbour -- reached by step and
left by step onto a chord tone (R015-safe by construction; chained scale
runs need the seventh-chord vocabulary and stay future work). Pure and
deterministic (A005).
"""

from dataclasses import dataclass
from fractions import Fraction

from figuration.fortspinnung.engine_library import RegisterProfile
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.scale import scale_pcs

_GRAINS: tuple[Fraction, ...] = (Fraction(1, 16), Fraction(1, 8))
_RAW_PER_STEP: int = 10   # mined intervals are tenths of a diatonic degree


@dataclass(frozen=True)
class StepFigure:
    """One chord's figure realisation. ``notes`` is the STATEMENT/FRAGMENT switch on
    the slot rider (ride_slots): None = the WHOLE head STATED with its own
    distinctive rhythm (the memorable Vordersatz); an int = a spun FAST FRAGMENT of
    that many notes tiled at the uniform ``grain`` (fortspinnung's quick short cell),
    the hook's rhythm discarded. ``start`` offsets the fragment's contour window into
    the head (walk ``head.intervals_raw[start:start+notes-1]``), so a form can spin a
    characteristic slice of the hook rather than always its head. ``slots=False`` is
    the classic running-16th full-head walk. ``moves`` (raw tenths-of-a-degree) is an
    optional CONTOUR-FAMILY pattern that REPLACES the head's own contour -- e.g.
    (20, 20, 20) is the 846 straight-up arpeggio. ``gain`` widens the slot magnitude."""

    grain: Fraction = Fraction(1, 16)
    notes: int | None = None
    slots: bool = False
    moves: tuple[int, ...] | None = None
    gain: int = 1
    start: int = 0

    def __post_init__(self) -> None:
        assert self.grain in _GRAINS, f"figure grain must be one of {_GRAINS}, got {self.grain}"
        assert self.notes is None or self.notes >= 2, (
            f"a figure needs at least 2 notes, got {self.notes}"
        )
        assert self.slots or (self.grain == Fraction(1, 16) and self.notes is None), (
            "the classic rider is exactly the running-16th full head -- "
            "a truncated or slower figure must set slots=True"
        )
        assert self.moves is None or (self.slots and self.notes == len(self.moves) + 1), (
            f"a contour-family pattern rides the slot model with notes == "
            f"len(moves) + 1; got notes={self.notes}, {len(self.moves or ())} moves"
        )
        assert self.gain >= 1, f"figure gain must be >= 1 (1 = faithful magnitude), got {self.gain}"
        assert self.gain == 1 or self.slots, (
            "gain only shapes the magnitude (slot) rider; the classic rider has no gain"
        )
        assert self.start >= 0, f"figure start must be >= 0, got {self.start}"
        assert self.start == 0 or (self.slots and self.notes is not None), (
            "a start window offsets a bounded slot FRAGMENT -- set slots=True and notes=N"
        )


CLASSIC: StepFigure = StepFigure()


def figure_span(fig: StepFigure, head: HeadGesture) -> Fraction:
    """The whole-note span one chord occupies under ``fig`` -- the harmonic
    rhythm follows the figure (grammar axis 2). A figure that RIDES THE HEAD
    (no ``moves`` contour override -- CLASSIC and slots-without-moves) takes the
    head's OWN per-note rhythm, so a head with a distinctive (non-uniform)
    rhythm -- a longer anchor note among the runs, the memorable Vordersatz
    profile -- reaches the surface. A spun FRAGMENT (``notes`` set) or a fixed
    ``moves`` cell instead tiles the uniform ``grain`` (the fast fortspinnung cell).
    For an all-16th head (the mined vocabulary) ``sum(head.rhythm[:n]) == grain * n``,
    so every shipped form is byte-identical."""
    n = len(head.rhythm) if fig.notes is None else fig.notes
    assert fig.moves is not None or fig.start + n <= len(head.rhythm), (
        f"figure window [{fig.start}:{fig.start + n}] exceeds the {len(head.rhythm)}-note head"
    )
    if fig.moves is not None or fig.notes is not None:
        return fig.grain * n
    return sum(head.rhythm[:n], Fraction(0))


def _dist(iv: int, gain: int) -> int:
    """The number of DIATONIC-LADDER steps one head move of ``iv`` raw tenths
    travels: ``|iv|`` scaled to steps (10 tenths = one step) then multiplied by
    ``gain``, floored at one. ``gain`` 1 is faithful magnitude (a step travels
    a step, a third a third); a larger gain widens every move by the same
    factor, so the step-vs-leap RATIO -- the head's character -- is preserved
    while the whole figure spreads toward the classic rider's tessitura."""
    return 0 if iv == 0 else max(1, round(gain * abs(iv) / _RAW_PER_STEP))


def _chord_ward(lad: list[int], pcs: frozenset[int], k: int, d: int) -> int:
    """The chord-tone rung nearest ``k`` in direction ``d`` (at the ladder end,
    or for d=0: the nearest either way, ties to the lower rung)."""
    if d != 0:
        span = range(k, len(lad)) if d > 0 else range(k, -1, -1)
        hit = next((q for q in span if lad[q] % 12 in pcs), None)
        if hit is not None:
            return hit
    return min((q for q, m in enumerate(lad) if m % 12 in pcs),
               key=lambda q: (abs(lad[q] - lad[k]), q))


def _passing_ok(lad: list[int], pcs: frozenset[int], moves: tuple[int, ...],
                j: int, dist: int, tgt: int, gain: int) -> bool:
    """Whether note ``j`` may carry a non-chord tone: a WEAK slot (odd index)
    reached by ONE step whose next move is ONE step landing on a chord tone
    -- the isolated passing/neighbour of R015; never the final note. Both steps
    are measured at ``gain``, so a widened figure (gain > 1, whose moves are no
    longer single steps) simply admits no passing tones -- strong slots then
    carry every note, which stays R015-clean."""
    if j % 2 == 0 or dist != 1 or j >= len(moves):
        return False
    nxt = moves[j]
    d2 = (nxt > 0) - (nxt < 0)
    if d2 == 0 or _dist(nxt, gain) != 1:
        return False
    out = max(0, min(len(lad) - 1, tgt + d2))
    return lad[out] % 12 in pcs


def ride_slots(
    head: HeadGesture, *, key_pc: int, mode: str, pcs: frozenset[int],
    anchor: int, reg: RegisterProfile, fig: StepFigure,
    follow_from: int | None = None, bass_pc: int | None = None,
) -> tuple[list[int], list[Fraction]]:
    """The figure's ``fig.notes`` notes on the DIATONIC ladder at
    ``fig.grain``: magnitude-respecting moves (``|raw| / 10`` scale steps times
    ``fig.gain``, floor one -- a gain > 1 widens every move by the same factor,
    keeping the step-vs-leap ratio while spreading toward the classic rider's
    tessitura), strong slots and the final note forced onto chord tones in the
    move's own direction, weak slots admitting isolated stepwise
    passing/neighbour tones. The moves are the head's own, or the figure's
    contour-family pattern (``fig.moves``) when set. The seat is the chord tone
    nearest the anchor -- or, on a ``follow`` step (``follow_from`` set = the exact
    diatonic step below the previous seat, scale.step_below), the chord tone
    nearest THAT, so a spun fragment TRANSPOSES one true degree down per chord: the
    rosalia/sequence, matching figure.ride_figure's own follow seat."""
    assert fig.slots, "ride_slots renders slot figures; CLASSIC rides figure.ride_figure"
    scale = frozenset(scale_pcs(key_pc, mode))
    assert pcs <= scale, f"chord {sorted(pcs)} is not diatonic in {key_pc}/{mode}"
    lad = [m for m in range(anchor - reg.ladder_half, anchor + reg.ladder_half + 1)
           if m % 12 in scale]
    assert any(m % 12 in pcs for m in lad), (
        f"no chord tone of {sorted(pcs)} within the ladder at anchor {anchor}"
    )
    n = len(head.rhythm) if fig.notes is None else fig.notes
    assert fig.moves is not None or fig.start + n <= len(head.rhythm), (
        f"figure window [{fig.start}:{fig.start + n}] exceeds the {len(head.rhythm)}-note head"
    )
    target: int = anchor if follow_from is None else follow_from
    # The seat: the chord tone nearest the target that is IMPERFECT against the bass
    # (interval class NOT a unison/octave or a 5th) when the bass is known -- so the
    # boundary vertical at every chord change is imperfect and two consecutive chords
    # can never form a parallel perfect (the imperfect-endpoint invariant, prevention
    # not repair). Falls back to the nearest chord tone if no imperfect one is in reach.
    seats: list[int] = [k for k, m in enumerate(lad) if m % 12 in pcs]
    if bass_pc is not None:
        imperfect = [k for k in seats if (lad[k] - bass_pc) % 12 not in (0, 7)]
        seats = imperfect or seats
    idx: int = min(seats, key=lambda k: (abs(lad[k] - target), k))
    mids: list[int] = [lad[idx]]
    # The contour: a fixed ``moves`` cell, else the head's own contour -- windowed
    # by ``start`` for a spun fragment (walk the slice head.intervals_raw[start:start+n-1]).
    moves: tuple[int, ...] = (
        fig.moves if fig.moves is not None
        else head.intervals_raw[fig.start: fig.start + n - 1]
    )
    for j, iv in enumerate(moves, start=1):
        d = (iv > 0) - (iv < 0)
        dist = _dist(iv, fig.gain)
        tgt = max(0, min(len(lad) - 1, idx + d * dist))
        if lad[tgt] % 12 not in pcs and not _passing_ok(lad, pcs, moves, j, dist, tgt, fig.gain):
            tgt = _chord_ward(lad, pcs, tgt, d)
        idx = tgt
        mids.append(lad[idx])
    # Durations: a fixed ``moves`` cell OR a spun FRAGMENT (``notes`` set) tiles the
    # uniform grain -- the fast fortspinnung cell, the hook's rhythm discarded; a full
    # head STATEMENT (``notes`` None) keeps the head's OWN distinctive rhythm (an
    # all-16th head is unchanged, head.rhythm[:n] == [grain]*n). Matches figure_span.
    fragment: bool = fig.moves is not None or fig.notes is not None
    durs = [fig.grain] * n if fragment else list(head.rhythm[:n])
    return mids, durs
