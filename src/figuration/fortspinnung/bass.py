"""The bass as a first-class figure (grammar Move 1 -- the second voice).

S1 shipped a bare HELD ROOT. The Bach prelude grammar arpeggiates BOTH voices
(bach_prelude_grammar.md): the bass is its own figure() over the chord, not a
drone. Modes:
  held     -- one sustained root (the S1 default; byte-identical output).
  broken   -- a coarse broken-chord (eighth-note grid) in the low register: the
              light idle-voice complement of BWV 784/785.
  lockstep -- a 16th broken-chord on the soprano's grid: the BWV 847 texture.

The arpeggiations DESCEND from the bass anchor by default (contrary to the
typically ascending mined head) to limit parallels. This is the FIRST-CUT bass:
a fixed arpeggiation, NOT the voice-led answer -- that (solved against the
soprano, the migrating-role dialogue) is Step 3. Non-negotiable #1 in the
grammar doc: this stage is deliberately the simple both-voices-arpeggiate
texture, not yet the carrier-swap dialogue.
"""

from fractions import Fraction

from figuration.fortspinnung.engine import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.figure import chord_tone_ladder

_EIGHTH: Fraction = Fraction(1, 8)
_SIXTEENTH: Fraction = Fraction(1, 16)
_MODES: frozenset[str] = frozenset({"held", "broken", "lockstep"})


def _tile(span: Fraction, unit: Fraction) -> list[Fraction]:
    """Fill *span* with notes of duration *unit*, the last note taking the
    remainder (so an odd span like 5/16 tiles as 1/8, 1/8, 1/16)."""
    out: list[Fraction] = []
    remaining: Fraction = span
    while remaining > 0:
        d = min(unit, remaining)
        out.append(d)
        remaining -= d
    return out


def _broken_pitches(
    pcs: frozenset[int], reg: RegisterProfile, count: int, direction: int,
) -> list[int]:
    """*count* chord tones stepping ``direction`` rungs along the low-register
    chord-tone ladder from the nearest rung to the bass anchor -- a broken
    chord (adjacent ladder rungs are successive chord tones)."""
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
    mode: str,
    pcs: frozenset[int],
    root_pc: int,
    reg: RegisterProfile,
    onset: Fraction,
    span: Fraction,
    direction: int = -1,
) -> list[PeriodEvent]:
    """The bass events under one chord over ``[onset, onset+span)``. ``held``
    reproduces the S1 sustained root exactly; ``broken``/``lockstep`` arpeggiate
    the chord in the low register."""
    assert mode in _MODES, f"bass mode must be one of {sorted(_MODES)}, got {mode!r}"
    if mode == "held":
        return [PeriodEvent(onset, span, root_pc + reg.bass_base, 1)]
    unit: Fraction = _SIXTEENTH if mode == "lockstep" else _EIGHTH
    durations: list[Fraction] = _tile(span, unit)
    pitches: list[int] = _broken_pitches(pcs, reg, len(durations), direction)
    events: list[PeriodEvent] = []
    t: Fraction = onset
    for m, d in zip(pitches, durations):
        events.append(PeriodEvent(t, d, m, 1))
        t += d
    return events
