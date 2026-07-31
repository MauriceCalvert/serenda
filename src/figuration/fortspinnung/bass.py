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
ascending mined head). It is NOT clean by construction, though: the descent and
the running figure both ride the chord's tones, so a bare descent octave/fifth-
doubles the soprano and parallels it (finding #0141 -- the old "measures clean"
claim was false once the shipped map rode these intensities under a moving lead).
It is therefore VOICE-LED against the lead -- each rung (seat AND steps) vetoed by
the D013 predicate the walking bass already obeys, deferring a paralleling rung to
the next legal chord tone (_broken_pitches) -- a select-among-legal change that
keeps the descending-broken CHARACTER the operator auditioned ("great, intense").
The intensity knob is what makes the future lead/follower switch audible. (A 16th
both-hands "lockstep" texture was auditioned and ruled "no good"; the intensity
scale supersedes it.)
"""

from fractions import Fraction

from figuration.fortspinnung.answer import lead_sampler
from figuration.fortspinnung.bass_veto import interior_clear, seat_clear
from figuration.fortspinnung.engine_library import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.figure import chord_tone_ladder, seat_on_pc
from figuration.fortspinnung.grain import SIXTEENTH
from figuration.fortspinnung.voicing import Spread

_BAR_WHOLE: Fraction = Fraction(1)   # a 4/4 bar -- the pedal-oscillation grain
# Note counts per chord for the fixed intensities; ``running`` fills the grid.
_FIXED_COUNT: dict[str, int] = {"sparse": 2, "broken": 3}
INTENSITIES: tuple[str, ...] = ("held", "sparse", "broken", "running")


def pedal_octave(
    this_pc: int, prev_pc: int | None, onset: Fraction, span: Fraction,
    octave: int, octave_since: Fraction, reg: RegisterProfile,
) -> tuple[int, Fraction]:
    """The held-bass octave for this chord and the onset its current octave began.

    A harpsichord drone must not sound ONE pitch for a whole bar (operator ruling
    2026-07-02: "mus'nt play the same pitch for time >= 1 bar; when it has played
    nearly a whole bar it must move BEFORE time == 1 bar"). So while the bass
    repeats a pitch class, the octave FLIPS on the chord that would otherwise
    carry the current octave to a full bar of continuous sound -- the prior
    octave therefore always ends strictly under a bar. The rock's DIRECTION is
    geometric: the running figure's ladder is centred at arch_anchor >=
    soprano_anchor (the arch only ever raises it), so the figure never sounds
    below soprano_anchor - ladder_half; the pedal rocks UP exactly when its
    upper octave stays strictly below that floor (keeping the pedal in singing
    register -- operator 2026-07-03: a subcontra dip is "silly"), and DOWN
    otherwise (the +12 would cross the figure, L004; the low dip is the 846
    exemplar's own register -- its dominant pedal is the LOW G). A new pitch
    class resets to the base octave; a non-repeating held bass resets every
    chord, so the shift is 0 throughout (the S1 golden is byte-identical). The
    flip is a duration rule, not a bar-line rule -- a pitch that begins mid-bar
    still moves before its OWN elapsed bar, never sitting across a boundary for
    more than a bar."""
    if prev_pc is None or this_pc != prev_pc:
        return 0, onset
    if onset + span - octave_since >= _BAR_WHOLE:
        figure_floor: int = reg.soprano_anchor - reg.ladder_half
        lift: int = 12 if this_pc + reg.bass_base + 12 < figure_floor else -12
        return lift - octave, onset
    return octave, octave_since


def _seat_index(
    ladder: list[int], anchor: int, pin_pc: int | None, pin_from: int | None,
) -> int:
    """The ladder index the broken figure starts from: nearest the anchor, or
    -- when the engine pins the bass -- the pinned pitch class nearest the
    anchor (at a sequence seam) or nearest ``pin_from`` (inside a sequence: the
    exact diatonic step below the previous seat, ``scale.step_below``), so a
    stepwise engine's line stays continuous instead of wrapping at an octave
    boundary."""
    if pin_pc is None:
        return min(range(len(ladder)), key=lambda k: abs(ladder[k] - anchor))
    return seat_on_pc(ladder, pin_pc, anchor if pin_from is None else pin_from)


def sixteenths_in(span: Fraction) -> int:
    """The whole number of 16ths in *span* (the bass shares the 16th grid)."""
    k = span / SIXTEENTH
    assert k.denominator == 1, f"span {span} is not a whole number of 16ths"
    return int(k)


def distribute(span: Fraction, count: int) -> list[Fraction]:
    """*count* durations tiling *span* on the 16th grid, the extra 16ths landing
    on the earliest notes (a natural agogic weight at each chord's attack). E.g.
    5 sixteenths into 3 -> [2/16, 2/16, 1/16]; into 2 -> [3/16, 2/16]. Public:
    the accompaniment engines (bass_engines.py) share this grid."""
    k = sixteenths_in(span)
    assert 1 <= count <= k, f"bass note count {count} must be in 1..{k} for span {span}"
    base, extra = divmod(k, count)
    return [Fraction(base + (1 if i < extra else 0), 16) for i in range(count)]


def _broken_pitches(
    pcs: frozenset[int], reg: RegisterProfile, count: int, direction: int,
    pin_pc: int | None, pin_from: int | None, root_pc: int, *,
    onset: Fraction, durations: list[Fraction],
    lead_mids: list[int] | None, lead_durs: list[Fraction] | None,
    prev_bass: int | None, prev_lead: int | None,
) -> list[int]:
    """*count* chord tones stepping ``direction`` rungs along the low-register
    chord-tone ladder from the seat -- a broken chord (adjacent ladder rungs are
    successive chord tones). The seat is the rung nearest the bass anchor, or,
    when the engine pins the bass (``pin_pc``), that pitch class seated by
    ``_seat_index`` -- so a stepwise engine's bass line stays audible at every
    density and continuous across chords (``pin_from``).

    When the LEAD is supplied (``lead_mids``/``lead_durs`` -- the running figure
    over this chord), every rung is VOICE-LED against it: the seat clears the chord
    seam (``prev_lead``/``prev_bass``) and each interior rung clears the running
    figure, by the D013 predicate the walking bass already obeys (the arpeggio and
    the figure both ride the chord's tones, so a naive descent parallels the
    soprano). ``lead_mids`` None reproduces the bare descent exactly."""
    ladder = chord_tone_ladder(pcs, reg.bass_anchor, reg.ladder_half)
    assert ladder, f"empty bass ladder for pcs {sorted(pcs)} at anchor {reg.bass_anchor}"
    target: int = reg.bass_anchor if pin_from is None else pin_from
    idx: int = _seat_index(ladder, reg.bass_anchor, pin_pc, pin_from)
    lead_at = (lead_sampler(lead_mids, lead_durs, onset)
               if lead_mids is not None and lead_durs is not None else None)
    if lead_at is not None:
        idx = seat_clear(ladder, idx, pin_pc, root_pc, target,
                         prev_lead, prev_bass, lead_at(onset))
    out: list[int] = [ladder[idx]]
    t: Fraction = onset + durations[0]
    for k in range(1, count):
        pref: int = max(0, min(len(ladder) - 1, idx + direction))
        if lead_at is None:
            idx = pref
        else:
            idx = interior_clear(ladder, idx, pref, direction,
                                 lead_at(max(onset, t - SIXTEENTH)), out[-1], lead_at(t))
        out.append(ladder[idx])
        t += durations[k]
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
    pin_pc: int | None = None,
    pin_from: int | None = None,
    held_octave: int = 0,
    spread: Spread | None = None,
    lead_mids: list[int] | None = None,
    lead_durs: list[Fraction] | None = None,
    prev_bass: int | None = None,
    prev_lead: int | None = None,
) -> list[PeriodEvent]:
    """The bass events under one chord over ``[onset, onset+span)`` at the given
    ``intensity``. ``held`` reproduces the S1 sustained root exactly; the
    arpeggiated intensities descend a broken chord at rising note density.
    ``pin_pc`` (an engine's pinned bass) overrides the held pitch class and
    seats the broken figure -- inversions, stepwise lines and pedals;
    ``pin_from`` (the exact diatonic step below the previous chord's bass seat,
    inside a sequence) keeps the pinned broken line continuous. The held
    register window stays fixed (the S1 rule): its line is read as roots, not as
    a melodic descent. ``held_octave`` shifts the HELD note by that many
    semitones (0 or +-12; up when the upper octave stays under the running
    figure's floor, else down -- see pedal_octave above): the caller
    alternates it per bar when the held pitch would otherwise drone unchanged
    for a whole bar -- a harpsichord pedal cannot sustain, so it re-sounds as a
    two-octave oscillation (operator ruling 2026-07-02: "a drone cannot remain
    the same pitch over a whole bar").

    ``spread`` (the voicing spine, grammar Step 0) deepens the HELD floor into
    the 846 sustained dyad: the bass ``p0`` (oscillated as above) plus the
    structural inner tone ``p1`` -- the latent walking line. When the
    oscillation lifts ``p0`` to or above ``p1``, the inner tone is omitted for
    that chord (the pedal must never leap over its own inner line). Other
    intensities ignore the spread; None (default) is byte-identical.

    ``lead_mids``/``lead_durs`` (the running figure over this chord) and
    ``prev_bass``/``prev_lead`` (the previous chord's closing vertical) voice-lead
    the ARPEGGIATED intensities against the lead, so the broken bass never
    parallels the figure (see _broken_pitches). All None (default) is
    byte-identical -- the bare descent."""
    assert intensity in INTENSITIES, (
        f"bass intensity must be one of {list(INTENSITIES)}, got {intensity!r}"
    )
    if intensity == "held":
        pc: int = root_pc if pin_pc is None else pin_pc
        if spread is None:
            return [PeriodEvent(onset, span, pc + reg.bass_base + held_octave, 1)]
        assert spread.p0 % 12 == pc, (
            f"spread bass pc {spread.p0 % 12} disagrees with the chord's "
            f"pinned/root pc {pc} -- the caller voiced a different chord"
        )
        low: int = spread.p0 + held_octave
        dyad = [PeriodEvent(onset, span, low, 1)]
        if spread.p1 > low:
            dyad.append(PeriodEvent(onset, span, spread.p1, 1))
        return dyad
    count: int = sixteenths_in(span) if intensity == "running" else _FIXED_COUNT[intensity]
    durations: list[Fraction] = distribute(span, count)
    pitches: list[int] = _broken_pitches(
        pcs, reg, count, direction, pin_pc, pin_from, root_pc,
        onset=onset, durations=durations,
        lead_mids=lead_mids, lead_durs=lead_durs,
        prev_bass=prev_bass, prev_lead=prev_lead)
    events: list[PeriodEvent] = []
    t: Fraction = onset
    for m, d in zip(pitches, durations):
        events.append(PeriodEvent(t, d, m, 1))
        t += d
    return events
