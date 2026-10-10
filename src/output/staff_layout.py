"""The shared staff-layout resolver (notation_output.md S3).

A strict one-direction fold (D008, no back-patching): chord_group (A0) ->
staff_assign (A1) + chord_staff (one staff per chord) -> stem_assign (A2) ->
beam_assign (A3) -> cross_staff (A4) -> accidental_state + courtesy (A5).
Each pass reads the prior passes'
output and never revises it; grouping is a SHARED authority (beam_units) so
A2's group-uniform stems and A3's roles cannot disagree. Pure and
deterministic (A005/A008): one LayoutTag per input note, positional.
"""

from common.constants import (NOTATION_POLICY_GRAND_STAFF, NOTATION_POLICY_ONE_PER_VOICE,
                              NOTATION_POLICY_SINGLE_STAFF)
from common.domain import Scoring
from output.accidental_state import assign_accidentals
from output.bar_geometry import BarGeometry
from output.beam_assign import assign_beams
from output.beam_units import build_groups
from output.chord_group import group_chords
from output.chord_staff import align_chord_staves
from output.courtesy import assign_courtesy
from output.cross_staff import flag_cross_staff
from output.layout_types import LayoutConfig, LayoutTag, ResolvedLayout
from output.score_types import NotatedNote, ScoreHeader
from output.staff_assign import assign_staves
from output.stem_assign import assign_stems


def config_for(scoring: Scoring) -> LayoutConfig:
    """The policy branch (S3.2, D008): decided by the formation's BODIES, not
    voice count -- all parts on one body = grand staff (a 3-voice keyboard fugue
    is still grand staff); distinct bodies = one staff per voice, no brace. A
    part's body is the formation's (`PartSpec.body`, which the scoring carries on
    each part's Instrument from K1, `Scoring.voice_bodies`), so two flutes are two
    bodies (nvoice_parts.md S8.1, S9.1 S89).

    `BodySpec.staves` stays UNREAD (nvoice_parts.md S10.6 item 90): reading it would
    put obbligato_1's keyboard on one grand staff and move the CS set's
    flute_harpsichord engraving."""
    bodies: set[str] = set(scoring.voice_bodies().values())
    policy: str = NOTATION_POLICY_GRAND_STAFF if len(bodies) == 1 else NOTATION_POLICY_ONE_PER_VOICE
    return LayoutConfig(policy=policy)


def body_runs(scoring: Scoring, voices: list[int]) -> list[tuple[str | None, list[int]]]:
    """*voices* split into consecutive runs that ride ONE body of the formation, top to bottom (#0401).

    `one_per_voice` gives every voice its own staff, which is right for a consort of distinct
    instruments and wrong for a KEYBOARD among them: `flute_harpsichord` is a flute over a
    harpsichord whose two hands are one instrument, and it engraved as three unbraced staves. The
    run's body id is None where it is a single voice, so a solo instrument is never braced to
    itself; a run of two or more is one body and the writers brace it.

    A brace spans a contiguous run of staves, so a body's parts must be adjacent: the formation
    loader refuses a body whose parts are not contiguous in part order (`common.formation_rules`,
    nvoice_parts.md S2.2), once, at load time, so the duplicate of that check which stood here is
    gone (`mix.consort_stereo`'s goes with the render's K9b). The body is the formation's
    `PartSpec.body`, as the scoring carries it (`Scoring.voice_bodies`)."""
    bodies: dict[int, str] = scoring.voice_bodies()
    runs: list[tuple[str | None, list[int]]] = []
    for voice in voices:
        body: str = bodies[voice]
        if runs and runs[-1][0] == body:
            runs[-1][1].append(voice)
            continue
        runs.append((body, [voice]))
    return [(body if len(vs) > 1 else None, vs) for body, vs in runs]


def vacant_bars(
    notes: tuple[NotatedNote, ...],
    tags: tuple[LayoutTag, ...],
    geometry: BarGeometry,
) -> dict[int, set[int]]:
    """staff -> bars carrying NO item of any voice (both voices migrated
    away): the writers print a whole-bar rest there -- true two-voice
    engraving never leaves a staff blank. A shared projection of the tags
    (one source for both backends, A007).

    Only staves actually PRESENT in the tags are considered: a grand staff
    always fills both, but a single_staff score occupies staff 1 alone -- it
    has no phantom second staff to leave blank."""
    present: set[int] = {t.staff_index for t in tags}
    occupied: dict[int, set[int]] = {s: set() for s in present}
    for n, t in zip(notes, tags):
        occupied[t.staff_index].add(n.bar)
    all_bars: set[int] = set(range(geometry.first_bar, geometry.total_bars + 1))
    return {s: all_bars - occupied[s] for s in present}


def sounding_shared_cells(
    notes: tuple[NotatedNote, ...], staff_index: list[int],
) -> set[tuple[int, int]]:
    """(staff, bar) cells where 2+ distinct voices SOUND (non-rest notes) -- the
    invertible-counterpoint texture that needs \\voiceOne/\\voiceTwo and forced
    stem opposition. A cell where only ONE voice sounds (the other merely rests)
    is NOT shared: a single_staff solo line there reads as one auto-stemmed
    voice, not a forced-up \\voiceOne."""
    voices_at: dict[tuple[int, int], set[int]] = {}
    for i, n in enumerate(notes):
        if n.is_rest:
            continue
        voices_at.setdefault((staff_index[i], n.bar), set()).add(n.voice)
    return {cell for cell, vs in voices_at.items() if len(vs) >= 2}


def hidden_rest_indices(
    notes: tuple[NotatedNote, ...], staff_index: list[int],
) -> frozenset[int]:
    """Rest indices whose voice is TACET across its whole (staff, bar) cell -- a
    companion voice's filler silence, never a rest inside an active line.
    single_staff renders these invisible so a solo staff shows no phantom rests;
    a genuine rest in an active voice (one that sounds elsewhere in the cell)
    is NOT hidden."""
    sounding: set[tuple[int, int, int]] = {
        (staff_index[i], n.bar, n.voice)
        for i, n in enumerate(notes) if not n.is_rest
    }
    return frozenset(
        i for i, n in enumerate(notes)
        if n.is_rest and (staff_index[i], n.bar, n.voice) not in sounding
    )


def resolve_layout(
    *,
    notes: tuple[NotatedNote, ...],
    header: ScoreHeader,
    config: LayoutConfig,
    planned_homes: dict[int, int] | None,
) -> ResolvedLayout:
    geometry = BarGeometry(
        metre=header.metre, total_bars=header.total_bars,
        anacrusis=header.anacrusis,
    )
    chord_head, chord_member, member_of = group_chords(notes)
    staves = assign_staves(
        notes=notes, scoring=header.scoring, policy=config.policy,
        split=config.split_point, hysteresis=config.hysteresis,
        min_dwell=config.min_dwell, ledger_limit=config.ledger_limit,
        geometry=geometry, planned_homes=planned_homes,
    )
    staves = align_chord_staves(staves=staves, member_of=member_of)
    group_of = build_groups(notes=notes, member_of=member_of, geometry=geometry)
    stems = assign_stems(
        notes=notes, staff=staves.staff_index, clef=staves.clef,
        group_of=group_of, member_of=member_of,
        voice_number=staves.voice_number,
        shared_staff_opposition=config.policy in (NOTATION_POLICY_GRAND_STAFF, NOTATION_POLICY_SINGLE_STAFF),
    )
    if config.policy == NOTATION_POLICY_SINGLE_STAFF:
        # A clean solo line: force a stem direction ONLY where a note shares its
        # cell with another SOUNDING voice (the cadence). Everywhere else the
        # note carries no forced stem ("none") so LilyPond / MuseScore auto-pick
        # the direction from pitch -- one melodic voice, not a \voiceOne column.
        shared_cells = sounding_shared_cells(notes, staves.staff_index)
        stems = [
            s if (staves.staff_index[i], n.bar) in shared_cells else "none"
            for i, (s, n) in enumerate(zip(stems, notes))
        ]
    beam_levels = assign_beams(
        notes=notes, group_of=group_of, member_of=member_of, geometry=geometry,
    )
    cross, positions = flag_cross_staff(
        notes=notes, group_of=group_of, member_of=member_of, staff=staves.staff_index,
        slope_quantum=config.slope_quantum,
    )
    glyphs = assign_accidentals(notes=notes, header=header)
    courtesy = assign_courtesy(
        notes=notes, glyphs=glyphs, header=header,
        courtesy_on=config.courtesy_on,
    )
    tags: list[LayoutTag] = []
    for i, note in enumerate(notes):
        printed: str | None = glyphs[i] if glyphs[i] is not None else courtesy[i]
        tags.append(LayoutTag(
            staff_index=staves.staff_index[i],
            stem=stems[i],
            voice_number=staves.voice_number[i],
            beam_group=group_of[i] if not note.is_rest else None,
            beam_levels=beam_levels[i],
            cross_staff=cross[i],
            clef_here=staves.clef_here[i],
            accidental=printed,
            courtesy=courtesy[i] is not None and glyphs[i] is None,
            chord_head=chord_head[i],
            chord_member=chord_member[i],
            beam_positions=positions[i],
        ))
    assert len(tags) == len(notes)
    return ResolvedLayout(tags=tuple(tags), homes=dict(staves.homes))
