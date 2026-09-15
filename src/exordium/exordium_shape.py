"""The render-time shaping of a raw event list, and the playability guard on its
result.

Two passes move a note after humanisation has finished: the chord roll (P4)
staggers a block chord's onsets, and the consort played-length pass (P3) sets each
note's sounding length from its articulation label and lead/duck role. They are
the LAST things to touch a note, so the guard belongs after them, not inside the
humanisation layer -- and it is exactly here that the reported "clipped note" was
made: a ducked `fill` of 1.02 overlapped a repeated pitch, so the writer emitted
that key's `note_on` before the previous `note_off` and the sampler's release
silenced the note that had just started.

Both passes are no-ops without a target / consort mix, so the bare keyboard corpus
path is byte-identical and the guard simply confirms it.
"""
import dataclasses
from fractions import Fraction

from common.note_event import NoteEvent as _Event
from humanisation.performable import assert_no_stolen_note
from humanisation.target import RenderTarget, VoiceCurves
from mix.resolve import MixPlan
from theory.metre import bar_length as _bar_length
from exordium.exordium_perf import _apply_chord_roll, _apply_played_length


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
    target: RenderTarget | None,
    curves: dict[int, VoiceCurves] | None,
    mix: MixPlan | None,
    tempo_bpm: int,
    metre: tuple[int, int],
) -> list[_Event]:
    """Chord roll, then consort played length, then refuse a result no instrument
    could sound: a voice may never re-attack a pitch it is still sounding
    (`assert_no_stolen_note`). Overlap ACROSS a pitch change is left alone here;
    a consort fill cannot make one, since fills above 1 are refused at load
    (finding #0382)."""
    events = _apply_chord_roll(events=events, target=target, tempo_bpm=tempo_bpm)
    events = _apply_played_length(events=events, curves=curves, mix=mix)
    assert_no_stolen_note(
        [_Voiced(pitch=e.pitch, onset=e.onset, duration=e.duration,
                 voice=e.channel) for e in events],
        bar_length=_bar_length(metre=metre), metre=metre, stage="render",
    )
    return events
