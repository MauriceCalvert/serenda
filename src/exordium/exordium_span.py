"""Exordium span renderer -- the imitative model's exposition.

Renders the resolved exordium recipe into Notes, R016-bounded to the
exposition window. Lifted out of the driver (it was driver-local only by
history) so the imitative composition_model strategy can import it without
a driver import cycle. The exposition is imitative-specific: the subject /
answer / counter-subject are stated through the recipe here, then the
development entries and episodes are rendered downstream.

render_exordium orchestrates four cohesive steps split into siblings for
M008: per-voice register bands (exordium_span_register), per-event octave
choice (exordium_span_octave), per-event note materialisation
(exordium_span_events) and the final joint-spell/tie assembly
(exordium_span_assembly). The split is a pure size refactor -- the
control flow, evaluation order and every moved expression are unchanged, so
the rendered music stays byte-identical.
"""

from dataclasses import replace
from fractions import Fraction

from common.domain import (
    ExordiumEvent,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    ResolvedBrief,
    Scoring,
)
from exordium.exordium_recipe import load_recipe, resolve_recipe
from exordium.exordium_span_assembly import assemble_notes
from exordium.exordium_span_events import event_notes
from exordium.exordium_span_octave import choose_octave, dodge_octave
from exordium.exordium_span_register import band, shares_body


def exordium_raw(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    exposition_end: Fraction,
    scoring: Scoring,
) -> dict[int, list[tuple[Fraction, Fraction, int, int]]]:
    """What the exposition SOUNDS before the grid spells it: the per-voice raw (onset, duration,
    degree, midi) notes of the resolved recipe, each event seated at its chosen octave and carrying
    its material's own accidentals, R016-bounded to [0, exposition_end). The one statement of it --
    `render_exordium` spells these, and the harmonic planner reads them to give each chromatic its
    chord (#0462). Octave choice reads no harmony, so this needs no grid."""
    shares: dict[int, bool] = shares_body(scoring=scoring)
    recipe = load_recipe(name=brief.exordium)
    resolved: list[ExordiumEvent] = resolve_recipe(
        recipe=recipe, pair=pair, brief=brief,
    )
    key: str = pair.home_key
    raw_by_voice: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {}
    voice_octaves: dict[int, int] = {}
    voice_events: dict[int, list] = {}

    for rev in resolved:
        if rev.material == "silent":
            continue
        voice_floor, voice_ceiling = band(
            scoring=scoring, shares=shares, voice=rev.voice,
        )
        is_own_body: bool = not shares[rev.voice]
        octave: int = choose_octave(
            rev=rev,
            key=key,
            default_octave=brief.opening_octave,
            voice_octaves=voice_octaves,
            floor=voice_floor,
            ceiling=voice_ceiling,
            is_own_body=is_own_body,
        )
        octave = dodge_octave(
            rev=rev,
            key=key,
            octave=octave,
            voice_events=voice_events,
            floor=voice_floor,
            ceiling=voice_ceiling,
            is_own_body=is_own_body,
            scoring=scoring,
        )
        voice_octaves[rev.voice] = octave

        raw, events = event_notes(
            rev=rev,
            octave=octave,
            key=key,
            exposition_end=exposition_end,
        )
        raw_by_voice.setdefault(rev.voice, []).extend(raw)
        voice_events.setdefault(rev.voice, []).extend(events)

    return raw_by_voice


def render_exordium(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    exposition_end: Fraction,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
) -> list[Note]:
    """Render the exordium recipe into Notes, R016-bounded to the
    exposition window [0, exposition_end).

    Octave choice reuses the exordium machinery's deterministic
    pickers: an event that overlaps another voice is re-seated at the
    cheapest collision-avoiding octave that keeps it on its instrument and
    in its register order against the voices sharing its body -- the
    counter-subject over the answer, never on or under it (#0408). Degrees
    are preserved from the resolved recipe events so the .note carries
    them. Chromatic
    spelling runs over ALL voices together at the end (spell_lines,
    v1_3_plan item 4): the exposition's voices agree on one mode per
    slot -- the bar-4 false relation of the v1.2 Am pieces (#0014)
    cannot recur.

    Each voice's octave is seated inside the compass of the instrument
    actually scored to it (#0079, A006): the first voice picks within its
    own band, the others anchor the keyboard's octave-per-voice stack into
    THEIR band, and the collision dodge prices floor/ceiling against THAT
    instrument. On the single-body keyboard the per-voice bands reproduce
    the historic placement (byte-identical); on a consort each recorder
    line is lifted to its own instrument's floor instead of stacking below
    it (D010 prevent at the point the octave is chosen, never a downstream
    transpose; D011 voice-agnostic -- the band is the only register input)."""
    raw_by_voice: dict[int, list[tuple[Fraction, Fraction, int, int]]] = exordium_raw(
        pair=pair, brief=brief, exposition_end=exposition_end, scoring=scoring,
    )
    key: str = pair.home_key
    notes: list[Note] = assemble_notes(
        raw_by_voice=raw_by_voice,
        harmonic_grid=harmonic_grid,
        metre=brief.metre,
    )
    # The exposition is spelled in the home key (subject in the tonic, tonal answer heard
    # as its dominant) -- stamp it so the speller reads the frame off the note, never
    # re-deriving it from the grid (finding 0179).
    return [replace(n, local_key=key) for n in notes]
