"""The checker's MUSICIAN-FACING rendering of a fault (operator ruling 2026-08-15).

The checker detects in its own units -- whole-note `Fraction` onsets, MIDI integers,
pitch classes -- and it used to REPORT in them too:

    piece fault chord_not_stated at 12 voices=(): the V slot in C plans pitch
    classes [2, 7, 11] but [11] never sound in [12, 13)

The operator judges by ear and reads bars and note names, so every unit a fault names
becomes music HERE, in one module, and each rule asks for it instead of formatting its
own (A007). Nothing about DETECTION changes: this is the report, not the verdict.

Neither half is re-implemented -- note spelling is `annotation.vocab`'s (sharp default,
definitions.md S9) and bar/beat is `theory.metre`'s.

A fault names its LOCATION once, in the line stamp, so a rule's detail carries a time
only where that time is not the fault's own onset: the far end of a slot window, the
end of a crossing run. The previous vertical of a parallel is not one of those -- it is
by definition the preceding common offset -- so it is named by its PITCHES alone.
"""

from collections.abc import Iterable
from fractions import Fraction

from annotation.vocab import pc_name, pitch_name
from theory.metre import bar_and_beat

from checker.pair_scope import VoiceNames
from checker.piece_checker_faults import PieceFault

# The whole texture, not a voice: the two harmony rules read every voice at once, so
# their fault names no voice and `voices=()` reported that as an empty tuple.
# How a fault that reads every voice at once (the harmony rules, `voices=()`) names them, by the report's
# voice count (S1.0 C19): "both voices" was HEAD's at every count, wrong for one voice or three.
_WHOLE_TEXTURE: dict[int, str] = {1: "the voice", 2: "both voices"}
_EVERY_VOICE: str = "every voice"


def _beat(beat: Fraction) -> str:
    """A beat number: '3' whole, '4.75' off the grid -- never rounded to a beat the
    bar does not have."""
    return str(int(beat)) if beat.denominator == 1 else f"{float(beat):g}"


def moment(*, bar: int, beat: Fraction) -> str:
    """Name a moment from its bar/beat coordinates: 'bar 13' on a downbeat,
    'bar 13 beat 2.5' off it. The single moment-naming authority -- `at` (from an
    onset) and the tracer's fault stamp both render through this, so a fractional
    beat is never rounded into a beat the bar does not have (finding 0301)."""
    return f"bar {bar}" if beat == 1 else f"bar {bar} beat {_beat(beat)}"


def at(*, onset: Fraction, metre: tuple[int, int]) -> str:
    """A moment: 'bar 13' on a downbeat, 'bar 13 beat 2.5' off it."""
    bar, beat = bar_and_beat(onset=onset, metre=metre)
    return moment(bar=bar, beat=beat)


def window(*, start: Fraction, end: Fraction, metre: tuple[int, int]) -> str:
    """A half-open span as a musician names it: 'bar 13', 'bars 13-15',
    'bar 24 beats 1-2'.

    *end* is EXCLUSIVE, so the span is named by the last beat it reaches, never by
    the beat it stops before -- [23, 47/2) in 4/4 is 'bar 24 beats 1-2', not
    'beats 1-3'."""
    assert end > start, f"window: empty span [{start}, {end})"
    beat_unit: Fraction = Fraction(1, metre[1])
    if end - start <= beat_unit:
        return at(onset=start, metre=metre)
    last: Fraction = end - beat_unit
    first_bar, first_beat = bar_and_beat(onset=start, metre=metre)
    last_bar, last_beat = bar_and_beat(onset=last, metre=metre)
    if first_beat == 1 and last_beat == metre[0]:
        return f"bar {first_bar}" if first_bar == last_bar else f"bars {first_bar}-{last_bar}"
    if first_bar == last_bar:
        return f"bar {first_bar} beats {_beat(first_beat)}-{_beat(last_beat)}"
    return f"{at(onset=start, metre=metre)} to {at(onset=last, metre=metre)}"


def pcs(pitch_classes: Iterable[int]) -> str:
    """Pitch classes as note letters, in pitch-class order: 'D G B'."""
    return " ".join(pc_name(pc) for pc in sorted(pitch_classes))


def midi(*pitches: int) -> str:
    """Concert MIDI as scientific pitch names: 'B5/B3'."""
    return "/".join(pitch_name(p) for p in pitches)


def voices(indices: tuple[int, ...], names: VoiceNames) -> str:
    """The voices a fault names, by *names* (the pair input's, `PairScope.names`: a formation's labels, or the rank
    words): 'bass', 'soprano and bass' (S1.0 C19)."""
    if not indices:
        return _WHOLE_TEXTURE.get(names.count, _EVERY_VOICE)
    return " and ".join(names.of(v) for v in indices)


def line(*, fault: PieceFault, metre: tuple[int, int], names: VoiceNames) -> str:
    """The one console line for a fault: location, rule, voices, detail.

    No `[severity]` tag: report_faults logs errors at ERROR and warnings at WARNING,
    so the log record's own level name carries the tier -- a second `[error]` in the
    text would just duplicate it (operator ruling 2026-08-24). The trace file keeps
    its own tagged format (tracer_faults.format_fault)."""
    return (
        f"{at(onset=fault.onset, metre=metre)}: {fault.kind} "
        f"({voices(fault.voices, names)}) -- {fault.detail}"
    )
