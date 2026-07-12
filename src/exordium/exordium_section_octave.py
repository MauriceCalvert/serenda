"""Per-event octave choice for the exordium section renderer.

Two steps lifted verbatim out of render_exordium (M008): choose_octave picks
the opening octave for a voice's first event (first voice picks in its band;
later voices stack one octave below, a consort line anchoring that stack into
its own band), and dodge_octave prices the collision avoidance against the
already-rendered events. Byte-identical: the octave arithmetic and the
exordium_writer pickers are unchanged, their inputs are simply passed in.
"""

from fractions import Fraction

from common.domain import ExordiumEvent
from common.note_event import NoteEvent as _Event
from exordium.exordium_writer import (
    _anchor_octave_in_band,
    _find_safe_octave,
    _pick_voice_octave,
)


def choose_octave(
    *,
    rev: ExordiumEvent,
    key: str,
    default_octave: int,
    voice_octaves: dict[int, int],
    floor: int,
    ceiling: int,
    is_own_body: bool,
) -> int:
    """The opening octave for *rev* before collision avoidance. A voice that
    already has an octave keeps it. The first voice picks within its own band;
    a later voice stacks one octave below the first -- a shared-body keyboard
    hand takes that blind stack unchanged (historic, byte-identical), while a
    consort line uses the stack only as a PREFERENCE and anchors it into its
    own instrument's band, lifting a voice that would otherwise stack below
    its floor (#0079, D010 prevent / A006)."""
    if rev.voice in voice_octaves:
        return voice_octaves[rev.voice]
    if not voice_octaves:
        return _pick_voice_octave(
            degrees=rev.degrees,
            pitch_levels=rev.pitch_levels,
            home_key=key,
            opening_degree=rev.degrees[0],
            default_octave=default_octave,
            floor=floor,
            ceiling=ceiling,
        )
    first_voice: int = min(voice_octaves)
    stacked: int = (
        voice_octaves[first_voice] - (rev.voice - first_voice)
    )
    if not is_own_body:
        return stacked
    return _anchor_octave_in_band(
        degrees=rev.degrees,
        pitch_levels=rev.pitch_levels,
        home_key=key,
        preferred_octave=stacked,
        floor=floor,
        ceiling=ceiling,
    )


def dodge_octave(
    *,
    rev: ExordiumEvent,
    key: str,
    octave: int,
    voice_events: dict[int, list[_Event]],
    floor: int,
    ceiling: int,
    is_own_body: bool,
    seam_prev_pitch: int | None = None,
    seam_max_leap: int | None = None,
) -> int:
    """The collision-avoiding octave: if *rev* overlaps any already-rendered
    event of another voice, re-price the octave against those events; else
    keep *octave* unchanged (byte-identical off the overlap path).

    *seam_prev_pitch* / *seam_max_leap* (#0150): the voice's preceding sounded
    pitch and the carrying actuator's physical leap ceiling. When both are
    given, the collision dodge may not choose an octave whose first note leaps
    past the ceiling from that preceding note -- the exposition seam stays
    playable (L003, D010 prevent)."""
    other_events: list[_Event] = []
    for v, evs in voice_events.items():
        if v != rev.voice:
            other_events.extend(evs)
    rev_end: Fraction = rev.onset + sum(rev.durations, Fraction(0))
    overlapping: list[_Event] = [
        e for e in other_events
        if e.onset < rev_end and rev.onset < e.onset + e.duration
    ]
    if not overlapping:
        return octave
    return _find_safe_octave(
        degrees=rev.degrees,
        pitch_levels=rev.pitch_levels,
        durations=rev.durations,
        other_events=overlapping,
        home_key=key,
        default_octave=octave,
        start=rev.onset,
        floor=floor,
        ceiling=ceiling,
        band_is_hard=is_own_body,
        seam_prev_pitch=seam_prev_pitch,
        seam_max_leap=seam_max_leap,
    )
