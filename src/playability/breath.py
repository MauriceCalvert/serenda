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
"""
from dataclasses import replace
from fractions import Fraction

from common.domain import Note, Scoring

# The gap a breath opens (whole-note units): an eighth-rest catch-breath, but
# never more than half the released note, so a short note keeps a positive
# length and the onset grid is undisturbed. Module-private -- the one place a
# breath's size is decided.
_BREATH_REST: Fraction = Fraction(1, 8)


def apply_breaths(
    notes: list[Note], scoring: Scoring,
    exempt_spans: tuple[tuple[Fraction, Fraction], ...] = (),
) -> list[Note]:
    """Return `notes` with a breath opened wherever a breathing voice would sound
    longer than its `breath_unit` without a rest. A voice whose instrument
    declares no rest requirement (keyboards, bowed strings) is returned verbatim,
    so a keyboard piece is byte-identical.

    `exempt_spans` are [lo, hi) onset ranges the pass never chops -- a verbatim retrieved cadence
    gesture, which is real Bach with its OWN written phrasing and rests: inserting an engine breath
    into it both mangles the resolution and can halve a stamped 32nd into an off-grid 1/64 (D008).
    Empty for every keyboard/other-genre call, so those stay byte-identical."""
    caps: dict = scoring.voice_capabilities()
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    out: list[Note] = []
    for voice, vnotes in by_voice.items():
        cap = caps.get(voice)
        if cap is None or not cap.requires_rest:
            out.extend(vnotes)
            continue
        assert cap.breath_unit is not None, (
            f"voice {voice} requires_rest but its capability carries no "
            f"breath_unit; fix the instrument YAML / capability derivation"
        )
        out.extend(_breathe_voice(
            sorted(vnotes, key=lambda n: (n.onset, n.pitch)),
            breath_unit=cap.breath_unit,
            exempt_spans=exempt_spans,
        ))
    out.sort(key=lambda n: (n.onset, n.voice))
    return out


def _in_spans(onset: Fraction, spans: tuple[tuple[Fraction, Fraction], ...]) -> bool:
    """True iff `onset` falls in any [lo, hi) span."""
    return any(lo <= onset < hi for lo, hi in spans)


def _breathe_voice(
    vnotes: list[Note], *, breath_unit: Fraction,
    exempt_spans: tuple[tuple[Fraction, Fraction], ...] = (),
) -> list[Note]:
    """Release the boundary note early wherever a gapless run would exceed
    `breath_unit`, opening a breath before the note that would overrun it. A run
    is reset by any natural rest already in the line (that rest IS a breath). A note
    inside an `exempt_spans` range (a retrieved cadence) is never released -- that
    gesture carries its own phrasing."""
    result: list[Note] = []
    carry: Fraction = Fraction(0)          # sound accrued in the current gapless run
    prev_end: Fraction | None = None
    for note in vnotes:
        gap_before: bool = prev_end is not None and note.onset > prev_end
        if gap_before:
            carry = Fraction(0)            # a natural rest already breathes
        # Adding this note would overrun the breath: release the previous note
        # early to open the breath, and start a fresh run at this note. Guarded on
        # carry > 0 so a single note longer than a breath (its own run) is not
        # touched -- it cannot be shortened into a breath without moving an onset.
        if (carry > 0 and carry + note.duration > breath_unit
                and not _in_spans(result[-1].onset, exempt_spans)):
            result[-1] = _release_early(result[-1])
            carry = Fraction(0)
        result.append(note)
        carry += note.duration
        prev_end = note.onset + note.duration
    return result


def _release_early(note: Note) -> Note:
    """Release `note` early by a breath, never past half its length (so the note
    keeps a positive duration and its onset is untouched)."""
    breath: Fraction = min(_BREATH_REST, note.duration / 2)
    return replace(note, duration=note.duration - breath)
