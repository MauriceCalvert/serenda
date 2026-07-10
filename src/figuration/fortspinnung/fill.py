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
an octave-shift cannot fix). So each candidate is vetoed by the checker's OWN D013
authority (``find_pair_parallels``, the single source L017) against the soprano,
the bass and the other fill voice -- the EXACT across-rest common-offset test, not
a seam sample: a fill voice that drops a chord then re-enters is compared against
its last SOUNDING note (the checker tests across rests), which a fixed
``onset - eps`` sample gets wrong when the gap spans a whole chord (#0122 leak in G).

Where its patterned chord tone parallels, a voice tries the OTHER triad members
before giving up (a fuller inner realizer), and only omits -- rests that chord,
the textbook incomplete chord -- when no chord tone clears. Full triads where the
counterpoint allows, an honest gap where it does not, silence nowhere. SPECIFIC to
the 1-4-5-1 Vordersatz (asserted). Deterministic (A005)."""

from fractions import Fraction

from checker.piece_checker import find_pair_parallels
from common.domain import Note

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
# The tenor seat: a fifth above the bass centre, below the soprano.
_TENOR_LIFT: int = 6


def _seat_near(pc: int, anchor: int) -> int:
    """The midi note of pitch class ``pc`` nearest ``anchor`` (ties to the lower)."""
    base: int = anchor - (anchor % 12) + pc
    return min((base - 12, base, base + 12), key=lambda m: (abs(m - anchor), m))


def _triad_degrees(root_degree: int) -> tuple[int, int, int]:
    """The three triad scale-degrees (1-based) rooted on ``root_degree``: the root,
    its third and its fifth (mod 7). A chord I (root 1) -> (1, 3, 5); IV -> (4, 6,
    1); V -> (5, 7, 2)."""
    return (root_degree,
            ((root_degree - 1 + 2) % 7) + 1,
            ((root_degree - 1 + 4) % 7) + 1)


def _fill_degrees(root_degree: int, pattern_degree: int) -> tuple[int, ...]:
    """The candidate chord tones for a fill voice on this chord: its PATTERNED
    degree first (the contrary-motion design), then the other triad members -- a
    fuller realizer that keeps the voice sounding on another chord tone before it
    resorts to omission."""
    triad = _triad_degrees(root_degree)
    assert pattern_degree in triad, (
        f"fill pattern degree {pattern_degree} is not a triad tone of the chord "
        f"rooted on degree {root_degree} ({list(triad)}) -- the fill must sound "
        f"a chord tone (never invents a non-harmonic inner voice)"
    )
    return (pattern_degree,) + tuple(d for d in triad if d != pattern_degree)


def _notes(events: list[PeriodEvent]) -> list[Note]:
    """The checker's Notes for a single-voice PeriodEvent stream (degree unused by
    the D013 detector)."""
    return [Note(pitch=e.midi, onset=e.onset, duration=e.duration, voice=e.voice,
                 degree=0) for e in events]


def _choose_fill_midi(
    *, ps: PlanStep, pattern_degree: int, anchor: int, onset: Fraction,
    span: Fraction, voice: int, emitted_v: list[PeriodEvent],
    others: list[list[Note]], placed: set[int],
) -> int | None:
    """The fill tone this voice sounds under one chord, or None (it rests): the
    patterned chord tone first, then the other triad members (a fuller realizer),
    each seated in the tenor and vetoed by ``find_pair_parallels`` (across rests)
    against every stream in ``others``. Never doubles a sibling's pitch (``placed``);
    the first candidate that clears wins, else None."""
    for deg in _fill_degrees(ps.step.degree, pattern_degree):
        midi: int = _seat_near(degree_pc(ps.key_pc, ps.mode, deg), anchor)
        if midi in placed:
            continue
        seq: list[Note] = _notes(emitted_v + [PeriodEvent(onset, span, midi, voice)])
        if all(not find_pair_parallels(o, seq) for o in others):
            return midi
    return None


def vordersatz_fill(
    *, level: str, vordersatz: tuple[PlanStep, ...], onsets: tuple[Fraction, ...],
    spans: tuple[Fraction, ...], reg: RegisterProfile,
    voice0: list[PeriodEvent], voice1: list[PeriodEvent],
) -> list[PeriodEvent]:
    """The inner fill voices over the Vordersatz at ``level`` (none/third/triad).
    Each non-solo chord's fill tone is seated in the tenor (nearest the anchor a
    fifth above the bass centre, below the soprano) and vetoed -- by the checker's
    own ``find_pair_parallels`` across rests -- against the soprano, bass and the
    other fill voice: a tone that would complete a parallel perfect steps to
    another triad member, or omits (rests that chord) if none clears.
    ``voice0``/``voice1`` are the rendered soprano/bass streams. ``none`` returns
    no events (the bare statement)."""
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
    anchor: int = reg.bass_anchor + _TENOR_LIFT
    fixed: dict[int, list[Note]] = {0: _notes(voice0), 1: _notes(voice1)}
    emitted: dict[int, list[PeriodEvent]] = {v: [] for v, _degs in lines}
    events: list[PeriodEvent] = []
    for chord, (ps, onset, span) in enumerate(non_solo):
        placed: set[int] = set()   # sibling midis this chord -- never doubled in unison
        for v, degs in lines:
            others: list[list[Note]] = [fixed[0], fixed[1]] + [
                _notes(emitted[ov]) for ov in emitted if ov != v]
            midi: int | None = _choose_fill_midi(
                ps=ps, pattern_degree=degs[chord], anchor=anchor, onset=onset,
                span=span, voice=v, emitted_v=emitted[v], others=others, placed=placed)
            if midi is not None:
                event = PeriodEvent(onset, span, midi, v)
                events.append(event)
                emitted[v].append(event)
                placed.add(midi)
    return events
