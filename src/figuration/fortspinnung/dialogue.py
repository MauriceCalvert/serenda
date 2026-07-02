"""The carrier-swap dialogue -- the running figure MIGRATES between the two
voices so the ear hears them trade the lead (grammar Move 1 rung 3;
bach_prelude_grammar.md + the operator readability ruling 2026-07-02).

Each chord, one register LEADS (runs the mined-head figure) and the other
FOLLOWS at a light intensity. The follower is ``held`` (clearest) or ``sparse``
(ok at high intensity) -- NEVER ``broken``: a busy follower loses which voice is
the lead. A held/sparse follower against a running lead moves OBLIQUELY, so this
first cut is counterpoint-safe by construction. Rung 4 -- a voice-led IMITATIVE
answer solved (not copied) via the soft-cost solver -- is the next step; here the
follower is a fixed light arpeggiation.

Voice 0 is always the high-register part, voice 1 the low; the running figure is
in whichever the schedule assigns to lead.
"""

from fractions import Fraction

from figuration.fortspinnung.engine import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.figure import chord_tone_ladder, ride_figure
from figuration.fortspinnung.heads import HeadGesture

_SIXTEENTH: Fraction = Fraction(1, 16)
FOLLOWER_INTENSITIES: tuple[str, ...] = ("held", "sparse")


def lead_is_high(chord_index: int, chords_per_lead: int) -> bool:
    """Whether the HIGH (soprano) register leads chord ``chord_index``. The lead
    alternates every ``chords_per_lead`` chords, starting high (statement, then
    the low voice answers). ``chords_per_lead`` is sized so each lead stretch
    lasts at least a whole bar (operator readability ruling 2026-07-02:
    "legibility needs at least a whole bar of lead")."""
    assert chords_per_lead >= 1, f"chords_per_lead must be >= 1, got {chords_per_lead}"
    return (chord_index // chords_per_lead) % 2 == 0


def _lead(
    head: HeadGesture, pcs: frozenset[int], anchor: int, reg: RegisterProfile,
    onset: Fraction, voice: int,
) -> list[PeriodEvent]:
    """The running mined-head figure seated at ``anchor`` (the lead)."""
    mids, durs = ride_figure(head, pcs, anchor, reg)
    out: list[PeriodEvent] = []
    t: Fraction = onset
    for m, d in zip(mids, durs):
        out.append(PeriodEvent(t, d, m, voice))
        t += d
    return out


def _follower(
    intensity: str, pcs: frozenset[int], reg: RegisterProfile, anchor: int,
    onset: Fraction, span: Fraction, voice: int,
) -> list[PeriodEvent]:
    """The light complementary voice at ``anchor``: one sustained chord tone
    (``held``) or a descending broken dyad (``sparse``)."""
    ladder = chord_tone_ladder(pcs, anchor, reg.ladder_half)
    assert ladder, f"empty follower ladder for pcs {sorted(pcs)} at anchor {anchor}"
    idx: int = min(range(len(ladder)), key=lambda k: abs(ladder[k] - anchor))
    if intensity == "held":
        return [PeriodEvent(onset, span, ladder[idx], voice)]
    k: int = int(span / _SIXTEENTH)
    base, extra = divmod(k, 2)
    durs = [Fraction(base + (1 if j < extra else 0), 16) for j in range(2)]
    out: list[PeriodEvent] = []
    t: Fraction = onset
    for j, d in enumerate(durs):
        out.append(PeriodEvent(t, d, ladder[idx], voice))
        t += d
        idx = max(0, idx - 1)
    return out


def render_dialogue_chord(
    *,
    head: HeadGesture,
    pcs: frozenset[int],
    reg: RegisterProfile,
    onset: Fraction,
    span: Fraction,
    high_anchor: int,
    is_high_lead: bool,
    follower: str,
) -> list[PeriodEvent]:
    """Both voices for one chord: the lead runs the figure in its register, the
    follower plays ``follower`` intensity in the other."""
    assert follower in FOLLOWER_INTENSITIES, (
        f"follower intensity must be one of {list(FOLLOWER_INTENSITIES)} "
        f"(broken/running lose the lead), got {follower!r}"
    )
    if is_high_lead:
        return (_lead(head, pcs, high_anchor, reg, onset, 0)
                + _follower(follower, pcs, reg, reg.bass_anchor, onset, span, 1))
    return (_follower(follower, pcs, reg, high_anchor, onset, span, 0)
            + _lead(head, pcs, reg.bass_anchor, reg, onset, 1))
