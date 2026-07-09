"""The pseudo inner 'fill' voices over the Vordersatz -- a KNOB (operator
2026-07-08, "2.5 voices"; "should be a knob, it changes the feel quite a lot").

The two-voice fore-statement sounds its harmony as two bare lines; a struck triad
is impossible in two voices (a voice is monophonic, D008). Relaxing the 2-voice
CEILING -- not the per-voice rule -- lets sparse INNER voices give the statement
harmonic body. The amount is the ``vordersatz_fill`` form knob:

  none   -- the bare two-voice statement.
  third  -- one inner voice on the chord's THIRD (the colour); parallel thirds
            with the 1-4-5-1 bass, clean.
  triad  -- two inner voices completing the triad (third + fifth), voice-led in
            CONTRARY motion (P descends 3-1-7-5, Q ascends 5-6-2-3) so they never
            parallel each other or the bass.

The fills are real, if simple, voices: monophonic, one sustained note per
statement chord, SILENT through the spin. Voice-leading is the whole problem: the
SOPRANO is a free line (the subject), so an inner voice can parallel it (an octave
an octave-shift cannot fix). So each inner note is VETOED against the soprano and
bass at the seam (is_parallel_perfect_pair, the walking-bass veto) and OMITTED if
it would complete a parallel perfect -- the voice rests that chord (the textbook
incomplete chord). Full triads where the counterpoint allows, an honest gap where
it does not. SPECIFIC to the 1-4-5-1 Vordersatz (asserted). Deterministic (A005)."""

from fractions import Fraction

from checker.piece_checker import is_parallel_perfect_pair

from figuration.fortspinnung.engine_library import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.plan import PlanStep
from figuration.fortspinnung.scale import degree_pc

# The two inner fill voices; voices 0 (soprano) and 1 (bass) are the pair.
FILL_VOICES: tuple[int, int] = (2, 3)
# The Vordersatz progression these realizations are voiced for (scale degrees).
_VORDERSATZ_DEGREES: tuple[int, ...] = (1, 4, 5, 1)
# Each fill level as (voice, per-chord scale-degree) inner lines. ``triad``'s two
# voices are contrary (P down, Q up); ``third`` is the single colour tone.
_FILL_LEVELS: dict[str, tuple[tuple[int, tuple[int, ...]], ...]] = {
    "none": (),
    "third": ((FILL_VOICES[0], (3, 6, 7, 3)),),
    "triad": ((FILL_VOICES[0], (3, 1, 7, 5)), (FILL_VOICES[1], (5, 6, 2, 3))),
}
FILL_LEVELS: tuple[str, ...] = tuple(_FILL_LEVELS)   # the knob's legal values


def _seat_near(pc: int, anchor: int) -> int:
    """The midi note of pitch class ``pc`` nearest ``anchor`` (ties to the lower)."""
    base: int = anchor - (anchor % 12) + pc
    return min((base - 12, base, base + 12), key=lambda m: (abs(m - anchor), m))


def _sounding_at(events: list[PeriodEvent], t: Fraction) -> int | None:
    """The midi of the single-voice ``events`` note sounding at offset ``t``, or
    None (a rest)."""
    for e in events:
        if e.onset <= t < e.onset + e.duration:
            return e.midi
    return None


def vordersatz_fill(
    *, level: str, vordersatz: tuple[PlanStep, ...], onsets: tuple[Fraction, ...],
    spans: tuple[Fraction, ...], reg: RegisterProfile,
    voice0: list[PeriodEvent], voice1: list[PeriodEvent],
) -> list[PeriodEvent]:
    """The inner fill voices over the Vordersatz at ``level`` (none/third/triad).
    Each non-solo chord's fill tone(s) are seated in the tenor (nearest the anchor
    a fifth above the bass centre, below the soprano) and VETOED against the
    soprano, bass and the other fill voice at the seam -- a note that would
    complete a parallel perfect is omitted. ``voice0``/``voice1`` are the rendered
    soprano/bass streams. ``none`` returns no events (the bare statement)."""
    assert level in _FILL_LEVELS, (
        f"vordersatz_fill level must be one of {list(FILL_LEVELS)}, got {level!r}"
    )
    lines: tuple[tuple[int, tuple[int, ...]], ...] = _FILL_LEVELS[level]
    if not lines:
        return []
    assert len(vordersatz) == len(onsets) == len(spans), (
        f"vordersatz_fill needs one onset and span per step: {len(vordersatz)} "
        f"steps, {len(onsets)} onsets, {len(spans)} spans"
    )
    non_solo: list[tuple[PlanStep, Fraction, Fraction]] = [
        (ps, o, s) for ps, o, s in zip(vordersatz, onsets, spans) if not ps.solo
    ]
    degrees: tuple[int, ...] = tuple(ps.step.degree for ps, _o, _s in non_solo)
    assert degrees == _VORDERSATZ_DEGREES, (
        f"the fill realizes the {list(_VORDERSATZ_DEGREES)} (I-IV-V-I) Vordersatz; "
        f"got degrees {list(degrees)} -- a different vordersatz engine needs its "
        f"own inner-voice realization (never silently mis-voiced)"
    )
    anchor: int = reg.bass_anchor + 6   # the tenor: a fifth above the bass centre
    eps: Fraction = Fraction(1, 64)      # sample the seam just before the fill moves
    events: list[PeriodEvent] = []
    prev: dict[int, int | None] = {v: None for v, _d in lines}   # last EMITTED midi
    for chord, (ps, onset, span) in enumerate(non_solo):
        sop = (_sounding_at(voice0, onset - eps), _sounding_at(voice0, onset))
        bass = (_sounding_at(voice1, onset - eps), _sounding_at(voice1, onset))
        placed: dict[int, int] = {}
        for v, degs in lines:
            midi: int = _seat_near(degree_pc(ps.key_pc, ps.mode, degs[chord]), anchor)
            seams: list[tuple[int | None, int | None]] = []
            if prev[v] is not None:
                seams.extend(s for s in (sop, bass) if s[0] is not None and s[1] is not None)
                seams.extend((prev[ov], om) for ov, om in placed.items() if prev[ov] is not None)
            if prev[v] is not None and any(
                    is_parallel_perfect_pair(sp, prev[v], sc, midi) for sp, sc in seams):
                continue    # omit -> rest; keep prev = last sounding note (checker tests across rests)
            events.append(PeriodEvent(onset, span, midi, v))
            placed[v] = midi
            prev[v] = midi
    return events
