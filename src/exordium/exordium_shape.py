"""The render-time shaping of a raw event list, and the playability guard on its
result.

Two passes move a note after humanisation has finished: the consort played-length
pass (P3, `exordium_played_length`) sets each note's sounding length from its
performance record (label, shaping, written rest) and lead/duck role, and THEN the
chord roll (P4) staggers a block chord's onsets, keeping each note's end. The order is
forced: the records are keyed by the humanised onsets, which the roll moves (until
2026-09-29 the roll ran first, so a rolled note's record was missed and it silently
played the default fill). They are the LAST things to touch a note, so the guard belongs
after them, not inside the humanisation layer -- and it is exactly here that the
reported "clipped note" was made: a ducked `fill` of 1.02 overlapped a repeated pitch, so
the writer emitted that key's `note_on` before the previous `note_off` and the sampler's
release silenced the note that had just started.

Both passes are no-ops without dialects / a consort mix, so the bare keyboard corpus
path is byte-identical and the guard simply confirms it. The roll is the voices' shared
dialect's (`exordium_dialect.roll_dialect`); no shipped mix names a target that rolls.

The guard also keeps the keyswitch arm's velocity RESERVED: no played note leaves
here below `MIN_PLAYED_VELOCITY`, because velocity 0 is a release and
`KEYSWITCH_VELOCITY` is the arm's only mark in the file (`midi.midi_played`). This
is the last pass before the writer; the one velocity set later -- a cc target's
pinned `attack_velocity`, a voice's dialect's -- is held to the same floor by `RenderTarget`.
"""
import dataclasses
from fractions import Fraction

from common.constants import KEYSWITCH_VELOCITY, MIN_PLAYED_VELOCITY
from common.note_event import NoteEvent as _Event
from humanisation.performable import assert_no_stolen_note
from humanisation.target import VoiceCurves
from mix.instrument_mix import InstrumentMix
from mix.resolve import MixPlan
from theory.metre import bar_length as _bar_length
from exordium.exordium_dialect import roll_dialect
from exordium.exordium_perf import _apply_chord_roll
from exordium.exordium_played_length import _apply_played_length


@dataclasses.dataclass(frozen=True)
class _Voiced:
    """A `NoteEvent` seen as a voiced note, for the guard. Every path reaching the
    writer sets `channel` FROM the voice, so the channel is the voice under
    another name; the guard reads it as `voice`."""

    pitch: int
    onset: Fraction
    duration: Fraction
    voice: int


def shape_for_render(
    events: list[_Event],
    curves: dict[int, VoiceCurves] | None,
    mix: MixPlan | None,
    dialects: tuple[InstrumentMix, ...] | None,
    tempo_bpm: int,
    metre: tuple[int, int],
) -> list[_Event]:
    """Consort played length (on the humanised onsets its records are keyed by), then the chord roll
    (the voices' shared dialect's, end-preserving), then refuse a
    result no instrument could sound: a voice may never re-attack a pitch it is still sounding
    (`assert_no_stolen_note`). Overlap ACROSS a pitch change is left alone -- that
    is the consort fill's connection, working as designed. Then refuse a played
    note below `MIN_PLAYED_VELOCITY`: a reader would take it for a release or a
    keyswitch arm."""
    events = _apply_played_length(events=events, curves=curves, mix=mix)
    events = _apply_chord_roll(events=events, target=roll_dialect(dialects), tempo_bpm=tempo_bpm)
    assert_no_stolen_note(
        [_Voiced(pitch=e.pitch, onset=e.onset, duration=e.duration,
                 voice=e.channel) for e in events],
        bar_length=_bar_length(metre=metre), metre=metre, stage="render",
    )
    assert all(e.velocity >= MIN_PLAYED_VELOCITY for e in events), (
        f"a played note would be written below velocity {MIN_PLAYED_VELOCITY}: "
        f"{next(e for e in events if e.velocity < MIN_PLAYED_VELOCITY)}. Velocity 0 is a "
        f"release and {KEYSWITCH_VELOCITY} is reserved "
        f"for the keyswitch arm, so a reader would never hear it as a note. Fix whatever "
        f"produced its velocity (the base velocity, a sidecar's base_velocity, the profile's "
        f"velocity_min, the consort duck's velocity_trim); never clamp it here")
    return events
