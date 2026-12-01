# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Breath enforcement: open a rest when a wind line would overrun its breath.

A breath-driven instrument (recorder, flute, oboe, the natural brass) cannot
sound indefinitely -- the player's lungs cap the longest gapless span before a
rest (`VoiceCapability.breath_unit`, sourced from the instrument YAML actuator).
This pass walks each such voice's line and, wherever a gapless run would exceed
that span, releases the note at the boundary early to open a breath.

Deterministic (A005): no RNG, so the breath lands in the engraved `.note`,
byte-reproducible. A breath is therefore a COMPOSITION decision (a written rest,
as a Baroque score notates one), not a render-time performance nuance -- contrast
the humanisation pass, which sits past the engraving boundary.

Voices whose instrument does not breathe (keyboards, bowed strings) pass through
untouched, so the keyboard corpus is byte-identical. Onsets never move -- only the
note before a breath is released early -- so per-voice monophony and the two-voice
alignment are preserved.

**A breath adds no checker ERROR** (L030, certify what you deploy; plan_execute.md S7.3.3). A clip can part a note
from its stepwise continuation: sinfonia D/1016 bar 7, where both flutes breathed on the quavers that resolved the
2nd they struck together, and the clash became an `unresolved_struck_second` the weave's own gates had kept out.
Given an *admits* predicate (the driver's, `driver_breath`: the clip's window read by the checker), the breath is
taken on the best-ranked carrier whose release it admits, read against the stream with every earlier voice's
breaths already taken; where none is admitted the run waits for its next carrier, exactly as a run with no carrier
does (R9). This module stays free of the checker: the predicate is the caller's.
"""
from collections import Counter
from collections.abc import Callable
from dataclasses import replace
from fractions import Fraction

from common.constants import SCORE_GRID
from common.domain import Note, Scoring

# Whether releasing a note early is admissible: (the whole stream as it stands, the note, its released copy).
Admits = Callable[[list[Note], Note, Note], bool]

# The gap a breath opens (whole-note units): an eighth-rest catch-breath, but
# never more than half the released note, so a short note keeps a positive
# length and the onset grid is undisturbed. Module-private -- the one place a
# breath's size is decided.
_BREATH_REST: Fraction = Fraction(1, 8)
# The shortest note a breath may be TAKEN from: an eighth (released by a sixteenth) or longer. A sixteenth is never
# halved -- that left a 32nd note and a 32nd rest, the "stumble" Bob heard (trio seed 2 bar 31, 2026-10-02). The breath
# is taken on the run's LONGEST such note (`_breath_at`); a run with none is NOT breathed (his R9, 2026-10-06: never a
# deleted note, never a halved sixteenth) -- the breath waits for the next note of the run that can carry it.
_BREATH_CARRIER: Fraction = Fraction(1, 8)


def apply_breaths(
    notes: list[Note], scoring: Scoring,
    exempt_spans: tuple[tuple[Fraction, Fraction], ...] = (),
    admits: Admits | None = None,
) -> list[Note]:
    """Return `notes` with a breath opened wherever a breathing voice would sound
    longer than its `breath_unit` without a rest. A voice whose instrument
    declares no rest requirement (keyboards, bowed strings) is returned verbatim,
    so a keyboard piece is byte-identical.

    `exempt_spans` are [lo, hi) onset ranges the pass never chops -- a verbatim retrieved cadence
    gesture, which is real Bach with its OWN written phrasing and rests: inserting an engine breath
    into it both mangles the resolution and can halve a stamped 32nd into an off-grid 1/64 (D008);
    and every planned cadence window, where a clipped dissonance loses its stepwise resolution and the
    checker reads it unprepared, an ERROR there (``driver._breath_exempt_spans``, plan_fidelity_spec.md S35).
    Empty for every keyboard/other-genre call, so those stay byte-identical. `admits` (module docstring) vets each
    release against the stream as it stands; None admits every one."""
    caps: dict = scoring.voice_capabilities()
    out: list[Note] = list(notes)
    for voice in sorted({n.voice for n in notes}):
        cap = caps.get(voice)
        if cap is None or not cap.requires_rest:
            continue
        assert cap.breath_unit is not None, (
            f"voice {voice} requires_rest but its capability carries no "
            f"breath_unit; fix the instrument YAML / capability derivation"
        )
        others: list[Note] = [n for n in out if n.voice != voice]
        out = others + _breathe_voice(
            sorted((n for n in out if n.voice == voice), key=lambda n: (n.onset, n.pitch)),
            breath_unit=cap.breath_unit,
            exempt_spans=exempt_spans,
            admits=None if admits is None else (lambda line, old, new, rest=others: admits(rest + line, old, new)),
        )
    out.sort(key=lambda n: (n.onset, n.voice))
    return out


def _in_spans(onset: Fraction, spans: tuple[tuple[Fraction, Fraction], ...]) -> bool:
    """True iff `onset` falls in any [lo, hi) span."""
    return any(lo <= onset < hi for lo, hi in spans)


def _breathe_voice(
    vnotes: list[Note], *, breath_unit: Fraction,
    exempt_spans: tuple[tuple[Fraction, Fraction], ...] = (),
    admits: Callable[[list[Note], Note, Note], bool] | None = None,
) -> list[Note]:
    """Release the boundary note early wherever a gapless run would exceed
    `breath_unit`, opening a breath before the note that would overrun it. A run
    is reset by any natural rest already in the line (that rest IS a breath). A note
    inside an `exempt_spans` range (a retrieved cadence) is never released -- that
    gesture carries its own phrasing. `admits` vets a release on (this voice's line as it stands, the note, its
    release); the best-ranked admitted carrier breathes."""
    result: list[Note] = []
    counts = Counter(n.onset for n in vnotes)
    single_attacks = {onset for onset, count in counts.items() if count == 1}
    start: int = 0                         # index in `result` where the current gapless run begins
    prev_end: Fraction | None = None
    for k, note in enumerate(vnotes):
        if prev_end is not None and note.onset > prev_end:
            start = len(result)            # a natural rest already breathes
        carry: Fraction = sum((n.duration for n in result[start:]), Fraction(0))
        # Adding this note would overrun the breath: open it on the run's latest note able to carry it
        # (`_breath_at`) and restart the run after it. Guarded on a non-empty run so a single note longer
        # than a breath (its own run) is not touched -- it cannot be shortened without moving an onset.
        ranked: list[int] = _breath_at(result, start, exempt_spans, single_attacks) if (
            carry > 0 and carry + note.duration > breath_unit) else []
        line: list[Note] = result + list(vnotes[k:])
        at: int | None = next((i for i in ranked if admits is None
                               or admits(line, result[i], _release_early(result[i]))), None)
        if at is not None:
            result[at] = _release_early(result[at])
            start = at + 1
        result.append(note)
        prev_end = note.onset + note.duration
    return result


def _breath_at(result: list[Note], start: int,
               exempt_spans: tuple[tuple[Fraction, Fraction], ...],
               single_attacks: set[Fraction]) -> list[int]:
    """The notes of the run `result[start:]` a breath may be taken from, best first: its LONGEST notes of
    `_BREATH_CARRIER` or longer, the latest among equals -- a player breathes after the held note, never by clipping a
    quaver in a figure when a longer note lay just before (Bob, 2026-10-02) and never by halving a sixteenth. Empty when
    the run has no such note outside an exempt span (a retrieved cadence keeps its own phrasing): the run is not
    breathed, never a note deleted (his R9, 2026-10-06), and the next carrier the run reaches takes the breath."""
    run = range(len(result) - 1, start - 1, -1)
    free = [i for i in run if result[i].onset in single_attacks and not _in_spans(result[i].onset, exempt_spans)]
    carriers = [i for i in free if result[i].duration >= _BREATH_CARRIER]
    return sorted(carriers, key=lambda i: (result[i].duration, i), reverse=True)


def _release_early(note: Note) -> Note:
    """Release `note` early by a breath, never past half its length (so the note keeps a positive duration and
    its onset is untouched). Only a carrier (`_BREATH_CARRIER` or longer) is released; a run of shorter notes is
    not breathed (R9)."""
    assert note.duration >= _BREATH_CARRIER, f"a breath is never taken from a {note.duration} note (it halves it)"
    breath: Fraction = min(_BREATH_REST, (note.duration // (2 * SCORE_GRID)) * SCORE_GRID)
    return replace(note, duration=note.duration - breath)
