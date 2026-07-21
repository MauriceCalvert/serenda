"""Exordium section renderer -- the imitative model's exposition.

Renders the resolved exordium recipe into Notes, R016-bounded to the
exposition window. Lifted out of the driver (it was driver-local only by
history) so the imitative composition_model strategy can import it without
a driver import cycle. The exposition is imitative-specific: the subject /
answer / counter-subject are stated through the recipe here, then the
development entries and episodes are rendered downstream.

render_exordium orchestrates four cohesive steps split into siblings for
M008: per-voice register bands (exordium_section_register), per-event octave
choice (exordium_section_octave), per-event note materialisation
(exordium_section_events) and the final joint-spell/tie assembly
(exordium_section_assembly). The split is a pure size refactor -- the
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
from exordium.exordium_section_assembly import assemble_notes
from exordium.exordium_section_events import event_notes
from exordium.exordium_section_octave import choose_octave, dodge_octave
from exordium.exordium_section_register import band, shares_body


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
    pickers (collision/crossing-aware); degrees are preserved from the
    resolved recipe events so the .note carries them. Chromatic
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
    shares: dict[int, bool] = shares_body(scoring=scoring)
    recipe = load_recipe(name=brief.exordium)
    resolved: list[ExordiumEvent] = resolve_recipe(
        recipe=recipe, pair=pair, brief=brief,
    )
    key: str = pair.home_key
    # Per-voice PHYSICAL leap ceiling of the carrying actuator (#0150): the
    # SAME source the piece checker's physical_leap fault reads
    # (VoiceCapability.max_leap <- instrument physical_max_leap), so the seam
    # clamp below prevents exactly what the guard detects (D010, L017 -- one
    # source of the ceiling, never a hardcoded literal).
    voice_max_leaps: dict[int, int | None] = {
        v: cap.max_leap for v, cap in scoring.voice_capabilities().items()
    }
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
        # The entry seam (#0150): a voice's last sounded note under the prior
        # event abutting its first under this one is a physical melodic move.
        # Pass the preceding pitch and the actuator ceiling so the collision
        # dodge cannot lift this event's opening past a playable leap.
        prior_events: list = voice_events.get(rev.voice, [])
        seam_prev_pitch: int | None = (
            prior_events[-1].pitch if prior_events else None
        )
        octave = dodge_octave(
            rev=rev,
            key=key,
            octave=octave,
            voice_events=voice_events,
            floor=voice_floor,
            ceiling=voice_ceiling,
            is_own_body=is_own_body,
            seam_prev_pitch=seam_prev_pitch,
            seam_max_leap=voice_max_leaps.get(rev.voice),
        )
        voice_octaves[rev.voice] = octave

        raw, events = event_notes(
            rev=rev,
            octave=octave,
            key=key,
            anacrusis=brief.anacrusis,
            exposition_end=exposition_end,
        )
        raw_by_voice.setdefault(rev.voice, []).extend(raw)
        voice_events.setdefault(rev.voice, []).extend(events)

    notes: list[Note] = assemble_notes(
        raw_by_voice=raw_by_voice,
        harmonic_grid=harmonic_grid,
        metre=brief.metre,
    )
    # The exposition is spelled in the home key (subject in the tonic, tonal answer heard
    # as its dominant) -- stamp it so the speller reads the frame off the note, never
    # re-deriving it from the grid (finding 0179).
    return [replace(n, local_key=key) for n in notes]
