"""Cadence render pipeline -- render_cadence and its private stage helpers.

render_cadence stamps a CadenceSpec into absolute-time Notes for two voices; each
stage (validate, degree/octave substitution, position build, pitch selection, note
assembly, suspension tie, R016 window check) is a pure extract taking explicit keyword
args and returning explicit values -- no closure/mutation crosses a boundary.

Split out of cadence_renderer for M008; render_cadence re-imports back through that
facade so external callers (driver, entry_planner, tests) resolve unchanged.

Spec: docs/Tier4_Specs/cadence_renderer.md.
"""

import logging
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from common.constants import (
    CADENCE_SUSPENSION_TYPES,
    CADENCE_TELL_TRILL,
    CADENCE_TYPES,
    ORNAMENT_TRILL,
    TRILL_WRITTEN_OUT_TEMPLATES,
)
from common.domain import CadenceSpec, HarmonicGrid, Note, Scoring
from theory.grid_harmony import spell_lines
from theory.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)
from theory.metre import bar_length

from cadence.cadence_template import (
    CadenceTemplate,
    load_cadence_template,
    stamp_template_name,
)
from cadence.cadence_voice_geometry import (
    _assert_drawn_third,
    _assert_grid_states_rhythm,
    _cadential_raise,
    _insert_suspension,
    _tie_suspension,
    _to_positions,
    _voice_raw,
)

_logger: logging.Logger = logging.getLogger(__name__)

# Lowest octave index the deceptive-cadence bass may be dropped to when
# keeping degree 6 inside a narrow instrument's compass (#0079). Matches the
# MIDI_OCTAVE_MIN floor the planners' octave search uses.
CADENCE_MIN_OCTAVE: int = 1


def _validate_render_spec(spec: CadenceSpec) -> None:
    """Assert the spec is a two-voice cadence of a known type/suspension."""
    assert spec.cadence_type in CADENCE_TYPES, (
        f"Unknown cadence_type {spec.cadence_type!r}; expected {sorted(CADENCE_TYPES)}"
    )
    if spec.suspension is not None:
        assert spec.suspension in CADENCE_SUSPENSION_TYPES, (
            f"Unknown suspension {spec.suspension!r}; "
            f"expected {sorted(CADENCE_SUSPENSION_TYPES)} or None"
        )
    assert len(spec.octaves) == 2, (
        f"v1 renders two voices; spec.octaves has {len(spec.octaves)} "
        f"entries: {sorted(spec.octaves)}"
    )


def _substitute_degrees_octaves(
    spec: CadenceSpec,
    template: CadenceTemplate,
    soprano_voice: int,
    bass_voice: int,
    scoring: Scoring | None,
) -> tuple[list[int], list[int], list[int], list[int]]:
    """(soprano_degrees, bass_degrees, sop_octaves, bass_octaves) after the
    IAC/DC substitutions and the deceptive-6 compass fit."""
    # Pitch substitutions on the template (degrees only; octaves stay
    # aligned to the template positions supplied by the planner).
    soprano_degrees: list[int] = list(template.soprano.degrees)
    bass_degrees: list[int] = list(template.bass.degrees)
    # A DOWNBEAT ARRIVAL (templates.yaml `arrivo_*`: a bass of one degree) states its own landing -- the imperfect
    # one its soprano's third, the deceptive one its bass's sixth -- so the substitutions below, written for a
    # V -> I stamp, never touch it.
    substitute: bool = len(set(bass_degrees)) > 1
    if spec.cadence_type == "IAC" and substitute:
        soprano_degrees[-1] = 3  # imperfect: soprano closes on the mediant
    if spec.cadence_type == "DC" and substitute:
        bass_degrees[-1] = 6     # deceptive: bass moves 5 -> 6, not 5 -> 1

    sop_octaves: list[int] = list(spec.octaves[soprano_voice])
    bass_octaves: list[int] = list(spec.octaves[bass_voice])
    assert len(sop_octaves) == len(soprano_degrees), (
        f"spec.octaves[{soprano_voice}] has {len(sop_octaves)} entries for "
        f"{len(soprano_degrees)} soprano template notes"
    )
    assert len(bass_octaves) == len(bass_degrees), (
        f"spec.octaves[{bass_voice}] has {len(bass_octaves)} entries for "
        f"{len(bass_degrees)} bass template notes"
    )
    if spec.cadence_type == "DC" and substitute:
        # 5 -> 6 is a step up in the same octave as the dominant, not a
        # leap to the planned tonic octave. Deterministic from explicit
        # data: reuse the preceding bass note's octave.
        bass_octaves[-1] = bass_octaves[-2]
        # ...but keep degree 6 inside the bass instrument's compass (#0079):
        # reusing the dominant's (often high) octave can drive the deceptive
        # 6 above a narrow consort bass's ceiling. Drop it by whole octaves
        # until it fits -- still a stepwise 5 -> 6 (an octave lower), chosen
        # explicitly here, never adjusted downstream (L025, D008). On the
        # keyboard the bass compass is wide, so this never fires and the
        # cadence is byte-identical.
        if scoring is not None:
            bass_hi: int = scoring.assignments[bass_voice].sounding_high
            _root_pc, _mode = parse_key(key=spec.local_key)
            _scale: tuple[int, ...] = (
                MAJOR_SCALE_ST if _mode == "major" else MINOR_SCALE_ST
            )

            def _deceptive_6_midi(octave: int) -> int:
                return diatonic_pos_to_midi(
                    pos=octave * 7 + (bass_degrees[-1] - 1),
                    root_pc=_root_pc, scale=_scale,
                )

            while (
                bass_octaves[-1] > CADENCE_MIN_OCTAVE
                and _deceptive_6_midi(bass_octaves[-1]) > bass_hi
            ):
                bass_octaves[-1] -= 1
    return soprano_degrees, bass_degrees, sop_octaves, bass_octaves


def _build_positions(
    spec: CadenceSpec,
    template: CadenceTemplate,
    soprano_degrees: list[int],
    bass_degrees: list[int],
    sop_octaves: list[int],
    bass_octaves: list[int],
) -> tuple[list[tuple[int, int, Fraction]], list[tuple[int, int, Fraction]]]:
    """(sop_positions, bass_positions) with the suspension preparation spliced in."""
    sop_positions: list[tuple[int, int, Fraction]] = _to_positions(
        degrees=soprano_degrees,
        octaves=sop_octaves,
        durations=list(template.soprano.durations),
    )
    bass_positions: list[tuple[int, int, Fraction]] = _to_positions(
        degrees=bass_degrees,
        octaves=bass_octaves,
        durations=list(template.bass.durations),
    )

    if spec.suspension is not None:
        sop_positions = _insert_suspension(
            sop_positions=sop_positions,
            bass_positions=bass_positions,
        )
    return sop_positions, bass_positions


def _select_pitches(
    sop_positions: list[tuple[int, int, Fraction]],
    bass_positions: list[tuple[int, int, Fraction]],
    start_offset: Fraction,
    root_pc: int,
    mode: str,
    harmonic_grid: HarmonicGrid | None,
    third_quality: str | None,
    template: CadenceTemplate,
    bl: Fraction,
) -> tuple[
    list[tuple[Fraction, int, int, Fraction]],
    list[tuple[Fraction, int, int, Fraction]],
    list[int],
    list[int],
]:
    """(sop_raw, bass_raw, sop_pitches, bass_pitches): both voices spelled
    together on a grid, else the pre-grid cadential raises.

    ONE raise authority per path (L017, #0387). On a grid the grid alone spells:
    a minor Picardy close sounds its raised third because the harmonic planner
    builds its resolution bar as a MAJOR tonic slot (`picardy_third`), and nothing
    here adds to it -- a second, post-spelling raise once put that third a semitone
    too high, a fourth above the bass. Without a grid, `_cadential_raise` stands in
    for the grid's two raises (the leading tone, and the Picardy third the spec's
    `third_quality` drew).

    A grid is spelled against only if it states the stamp's own harmonic rhythm
    (`_assert_grid_states_rhythm`, #0393): a slot boundary where the bass does not
    move put a beat-2 leading tone into the pre-dominant slot and left it natural."""
    # Both voices spelled TOGETHER when a grid is given (v1_3_plan
    # item 4): one mode per slot, no false relations inside the stamp.
    sop_raw: list[tuple[Fraction, int, int, Fraction]] = _voice_raw(
        positions=sop_positions, start_offset=start_offset,
        root_pc=root_pc, mode=mode,
    )
    bass_raw: list[tuple[Fraction, int, int, Fraction]] = _voice_raw(
        positions=bass_positions, start_offset=start_offset,
        root_pc=root_pc, mode=mode,
    )
    if harmonic_grid is not None:
        _assert_grid_states_rhythm(
            grid=harmonic_grid, template=template, start_offset=start_offset, bl=bl,
        )
        sop_pitches, bass_pitches = spell_lines(
            lines=[
                ([m for _o, m, _g, _d in sop_raw],
                 [o for o, _m, _g, _d in sop_raw]),
                ([m for _o, m, _g, _d in bass_raw],
                 [o for o, _m, _g, _d in bass_raw]),
            ],
            grid=harmonic_grid,
        )
    else:
        sop_pitches = _cadential_raise(
            positions=sop_positions, midis=[m for _o, m, _g, _d in sop_raw],
            mode=mode, third_quality=third_quality,
        )
        bass_pitches = _cadential_raise(
            positions=bass_positions, midis=[m for _o, m, _g, _d in bass_raw],
            mode=mode, third_quality=third_quality,
        )
    return sop_raw, bass_raw, sop_pitches, bass_pitches


def _assemble_notes(
    spec: CadenceSpec,
    template: CadenceTemplate,
    soprano_voice: int,
    bass_voice: int,
    sop_raw: list[tuple[Fraction, int, int, Fraction]],
    bass_raw: list[tuple[Fraction, int, int, Fraction]],
    sop_pitches: list[int],
    bass_pitches: list[int],
) -> list[Note]:
    """Build the Notes, tagging the cadential-trill SIGN on the soprano's
    penultimate note when the drawn template does not write it out."""
    # The cadential-trill TELL is realised here (operator ruling 2026-07-03:
    # ornaments are composed, never invented by the writers): the trillata
    # template writes the trill OUT in notes; any other drawn template
    # carries it as a SIGN on the soprano's penultimate note -- the one
    # resolving over the dominant into the close.
    sign_trill: bool = (
        CADENCE_TELL_TRILL in spec.tells
        and template.name not in TRILL_WRITTEN_OUT_TEMPLATES
    )
    if sign_trill:
        assert len(sop_raw) >= 2, (
            f"template {template.name!r} has {len(sop_raw)} soprano notes -- "
            f"a cadential trill needs a penultimate note to sit on"
        )
    notes: list[Note] = []
    for raw, pitches, voice in (
        (sop_raw, sop_pitches, soprano_voice),
        (bass_raw, bass_pitches, bass_voice),
    ):
        for k, ((onset, _nat, degree, dur), pitch) in enumerate(zip(raw, pitches)):
            ornament: str | None = (
                ORNAMENT_TRILL
                if sign_trill and voice == soprano_voice and k == len(sop_raw) - 2
                else None
            )
            notes.append(Note(
                pitch=pitch, onset=onset, duration=dur,
                voice=voice, degree=degree, ornament=ornament,
            ))
    return notes


def _assert_window(
    notes: list[Note],
    start_offset: Fraction,
    end_offset: Fraction,
) -> None:
    """R016: the time-window contract, asserted before returning."""
    for n in notes:
        assert start_offset <= n.onset < end_offset, (
            f"R016: cadence note onset {n.onset} outside "
            f"[{start_offset}, {end_offset})"
        )
        assert n.onset + n.duration <= end_offset, (
            f"R016: cadence note {n.onset}+{n.duration} crosses {end_offset}"
        )


def render_cadence(
    spec: CadenceSpec,
    metre: tuple[int, int],
    templates_path: Path,
    harmonic_grid: HarmonicGrid | None = None,
    scoring: Scoring | None = None,
) -> list[Note]:
    """Render a CadenceSpec into absolute-time Notes.

    The cadence occupies bars [spec.bar - spec.bars + 1 .. spec.bar]
    (1-based, resolution bar last). R016 is asserted: every emitted
    note lies inside that window.

    The template stamps the structural soprano + bass ONLY. The three-voice
    interior fill (`layer_interior_voice`, #0081) was EXCISED 2026-06-28 with the
    rest of the 3-voice machinery, so a cadence seats exactly the outer pair
    today; extending the renderer to N voices (a middle that fills the triad /
    carries the suspension) is docs/Tier3_Design/nvoice_readiness.md R4.5.

    A RETRIEVED final (operator ruling 2026-08-21) is NOT rendered here: the
    facade (cadence_renderer.render_cadence) dispatches it to
    cadence_gesture_render before this template path is reached. This function
    only ever sees a template stamp.
    """
    _validate_render_spec(spec=spec)

    template: CadenceTemplate = load_cadence_template(
        templates_path=templates_path,
        name=stamp_template_name(spec=spec),
        metre=metre,
    )
    assert template.bars == spec.bars, (
        f"CadenceSpec.bars={spec.bars} but template {template.name!r} "
        f"spans {template.bars} bar(s) -- planner and template disagree"
    )

    # The close's two lines in the ORDER the planner keys them: `cadence_planner_octaves._octaves_for` writes the
    # formation's first part, then its foundation (CadenceSpec.octaves' order contract), read in insertion order as
    # entry_renderer reads EntrySpec.octaves -- never re-ranked by index; the renderer cannot read the formation
    # (the imitative seam gate renders with scoring=None). nvoice_parts.md S10.6 item 155.
    order: tuple[int, ...] = tuple(spec.octaves)
    soprano_voice: int = order[0]
    bass_voice: int = order[1]

    soprano_degrees, bass_degrees, sop_octaves, bass_octaves = (
        _substitute_degrees_octaves(
            spec=spec, template=template,
            soprano_voice=soprano_voice, bass_voice=bass_voice, scoring=scoring,
        )
    )

    sop_positions, bass_positions = _build_positions(
        spec=spec, template=template,
        soprano_degrees=soprano_degrees, bass_degrees=bass_degrees,
        sop_octaves=sop_octaves, bass_octaves=bass_octaves,
    )

    bl: Fraction = bar_length(metre=metre)
    start_offset: Fraction = bl * (spec.bar - spec.bars)
    end_offset: Fraction = bl * spec.bar
    root_pc, mode = parse_key(key=spec.local_key)

    sop_raw, bass_raw, sop_pitches, bass_pitches = _select_pitches(
        sop_positions=sop_positions, bass_positions=bass_positions,
        start_offset=start_offset, root_pc=root_pc, mode=mode,
        harmonic_grid=harmonic_grid, third_quality=spec.third_quality,
        template=template, bl=bl,
    )
    _assert_drawn_third(
        spec=spec, sop_raw=sop_raw, sop_pitches=sop_pitches, root_pc=root_pc,
    )

    notes: list[Note] = _assemble_notes(
        spec=spec, template=template,
        soprano_voice=soprano_voice, bass_voice=bass_voice,
        sop_raw=sop_raw, bass_raw=bass_raw,
        sop_pitches=sop_pitches, bass_pitches=bass_pitches,
    )
    # A drawn suspension's preparation is HELD into its dissonance (#0361): the shared tie on
    # the spelled soprano line, before the R016 check -- the entry/episode/exordium order.
    notes = _tie_suspension(
        spec=spec, notes=notes, soprano_voice=soprano_voice, metre=metre,
    )

    _assert_window(notes=notes, start_offset=start_offset, end_offset=end_offset)

    notes.sort(key=lambda n: (n.onset, n.voice))
    _logger.debug(
        "rendered %s cadence in %s at bar %d: %d notes",
        spec.cadence_type, spec.local_key, spec.bar, len(notes),
    )
    # The cadence is spelled in its own local key -- stamp it so the speller reads the
    # frame off the note, never re-deriving it from the grid (finding 0179).
    return [replace(n, local_key=spec.local_key) for n in notes]
