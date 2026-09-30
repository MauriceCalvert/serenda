"""Per-event octave choice for the exordium span renderer.

Two steps lifted out of render_exordium (M008): choose_octave picks the opening
octave for a voice's first event (the first voice opens at the exposition's one register
decision, #0464; later voices stack below it, one octave per step of part order, a consort line anchoring that
stack into its own band), and dodge_octave prices the collision avoidance against the already-rendered
events, among the octaves that keep the event on its instrument and in its
register order against the voices sharing its body (their side from the body's declared order,
`Formation.partner_side`; #0408).
"""

from fractions import Fraction

from common.constants_formation import SIDE_ABOVE, SIDE_BELOW
from common.domain import ExordiumEvent, Scoring
from common.note_event import NoteEvent as _Event
from exordium.exordium_safe_octave import _find_safe_octave
from exordium.exordium_writer import _anchor_octave_in_band


def choose_octave(
    *,
    rev: ExordiumEvent,
    key: str,
    first_octave: int,
    stack_drop: int,
    voice_octaves: dict[int, int],
    floor: int,
    ceiling: int,
    is_own_body: bool,
) -> int:
    """The opening octave for *rev* before collision avoidance. A voice that
    already has an octave keeps it. The first voice opens at *first_octave*, the
    exposition's one register decision (`exordium_span.seat_exposition`, #0464);
    a later voice stacks below the first seated voice (the part first in part order)
    by one octave per step of part order between them, and *stack_drop* octaves
    further down when that decision drops the stack -- a shared-body keyboard
    hand takes that blind stack unchanged (historic, byte-identical), while a
    consort line uses the stack only as a PREFERENCE and anchors it into its
    own instrument's band, lifting a voice that would otherwise stack below
    its floor (#0079, D010 prevent / A006)."""
    if rev.voice in voice_octaves:
        return voice_octaves[rev.voice]
    if not voice_octaves:
        return first_octave
    # The index distance is the part-order distance: the stack runs down the parts in part order, which every
    # shipped formation's body order agrees with (`imitative_parts.vertical_order`'s interim, item 121).
    first_voice: int = min(voice_octaves)
    stacked: int = (
        voice_octaves[first_voice] - (rev.voice - first_voice) - stack_drop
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
        alteration=rev.alteration,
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
    scoring: Scoring,
) -> int | str:
    """The collision-avoiding octave: if *rev* overlaps any already-rendered
    event of another voice, re-price the octave against those events; else
    keep *octave* unchanged (byte-identical off the overlap path). When no octave
    is a seat, the refusal naming each octave's reason instead (#0464: the
    exposition tries its next register before anything refuses).

    The overlap is also the exposition's REGISTER RELATION, and *scoring* is where
    the caller knows it (#0408): a voice sharing *rev*'s body (`voice_bodies`, the
    L004 topology) and seated above it in that body's declared order (the scoring's
    formation, `Formation.partner_side`; part order at every shipped formation, the
    order `choose_octave` stacks) must stay above it, one seated below must stay below,
    and the line must stay inside its own playable compass (`voice_compass`, the
    bound the checker gates with). A voice on another body is free to cross it:
    register inversion between instruments is idiomatic (L004)."""
    rev_end: Fraction = rev.onset + sum(rev.durations, Fraction(0))
    overlapping_by_voice: dict[int, list[_Event]] = {
        v: [e for e in evs if e.onset < rev_end and rev.onset < e.onset + e.duration]
        for v, evs in voice_events.items() if v != rev.voice
    }
    overlapping: list[_Event] = [e for evs in overlapping_by_voice.values() for e in evs]
    if not overlapping:
        return octave
    formation = scoring.formation
    assert formation is not None, (
        f"dodge_octave: voice {rev.voice}'s scoring carries no formation, so no body order seats the voices "
        f"sharing its body above or below it; score the piece through `scoring_from_formation` (a test: "
        f"`tests.formed_scoring.formed`)")
    bodies: dict[int, str] = scoring.voice_bodies()
    same_body: list[int] = [v for v in overlapping_by_voice if bodies[v] == bodies[rev.voice]]
    above: list[int] = [v for v in same_body if formation.partner_side(runner=rev.voice, partner=v) == SIDE_ABOVE]
    below: list[int] = [v for v in same_body if formation.partner_side(runner=rev.voice, partner=v) == SIDE_BELOW]
    return _find_safe_octave(
        degrees=rev.degrees,
        pitch_levels=rev.pitch_levels,
        alteration=rev.alteration,
        durations=rev.durations,
        other_events=overlapping,
        home_key=key,
        default_octave=octave,
        compass=scoring.voice_compass()[rev.voice],
        events_above=[e for v in above for e in overlapping_by_voice[v]],
        events_below=[e for v in below for e in overlapping_by_voice[v]],
        start=rev.onset,
        floor=floor,
        ceiling=ceiling,
        band_is_hard=is_own_body,
    )
