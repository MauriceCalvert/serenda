"""The emit / finalisation phase of the episode renderer.

`_degrees_to_notes` realises every repetition result to MIDI `Note` objects -- the raw
lines (`render_raw_lines`), spelled (`episode_spelled_lines`), emitted; `_finalise_notes`
then ties suspensions and asserts the R016 end boundary before returning the sorted
notes. Both were carved out of `render_episode` so the facade entry point stays
within the M008 statement budget; the bodies are a pure move -- byte-identical to
the former in-line block.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from checker.pair_scope import PairScope, episode_scope, formation_scope
from checker.piece_checker_crossing import voice_crossing_faults
from checker.piece_checker_faults import PieceFault
from checker.piece_checker_parts import part_faults
from common.domain import (
    EpisodeSpec,
    HarmonicGrid,
    Note,
    Scoring,
)
from episode import pseudo_third
from episode.render_raw_lines import episode_raw_lines
from episode.render_types import RawEpisodeNote, RepetitionResult
from theory.grid_harmony import spell_lines


def hold_pedals(
    *,
    notes: list[Note],
    zones: frozenset[tuple[int, Fraction, Fraction]],
) -> list[Note]:
    """Merge each pedal ZONE's re-struck notes into the one held note the device is.

    *zones* is `(voice, start, end)` per build-up, taken from the repetitions that seated a
    pedal. Inside one zone the pedal voice sounds ONE pitch by construction, but it is
    emitted repetition by repetition, because the rhythm grid is drawn per statement span
    and the span is fixed before the zone is known. So the attack pattern cannot carry the
    intent and this reconstructs it -- the same reconstruction `theory.harmony_realise.
    tie_suspensions` performs for a suspension, and for the same reason.

    It is not a repair of an arbitrary surface: only contiguous notes of the pedal voice,
    inside a zone that voice was seated to hold, at the pitch it holds, are joined. A
    re-struck note anywhere else is left alone. The former `_pedal_follower` bar-split
    relied on `tie_suspensions` to do this; since #0037 that function tests what a
    suspension IS -- a dissonance held and resolved down by step -- and a consonant pedal
    passes no such test, so nothing has merged a pedal since."""
    merged: list[Note] = []
    for n in sorted(notes, key=lambda note: (note.voice, note.onset)):
        held: bool = any(
            voice == n.voice and start <= n.onset < end
            and merged and merged[-1].voice == n.voice
            and merged[-1].pitch == n.pitch
            and merged[-1].onset + merged[-1].duration == n.onset
            and start <= merged[-1].onset < end
            for voice, start, end in zones
        )
        if not held:
            merged.append(n)
            continue
        merged[-1] = replace(merged[-1], duration=merged[-1].duration + n.duration)
    merged.sort(key=lambda note: (note.onset, note.voice))
    return merged


def _assert_no_episode_crossing(
    *,
    ordered: list[tuple[int, list[tuple[Fraction, Fraction, int, int]]]],
    metre: tuple[int, int],
    scoring: Scoring,
) -> None:
    """Emit gate (L004/#0318, L030 proof): the by-construction non-crossing gates
    (the pair-solve DP veto and the certified `clears_crossing`) must have
    prevented every episode crossing. This is the ONE site all four seat paths'
    realised notes coexist, so it is the falsifiable guarantee -- and the only
    cover for the post-seat pedal reps that no by-construction gate sees. Judge the
    natural-scale MIDI (`nat`): the invariant is diatonic, and
    an enharmonic raise (<=1 st) must not split a diatonic unison into a throw.
    Scoped by the scoring's formation (`pair_scope.episode_scope`: every same-body
    pair, the upper by its body's declared order; a distinct-body consort is inert);
    `spans=None` because no episode simultaneity is crossing_exempt (planned
    crossings are entries, a separate render path). A breach is a producing-seat
    defect, never repaired here."""
    assert scoring.formation is not None, (
        "the episode emit gate scopes its crossing check by the scoring's FORMATION "
        "(pair_scope.episode_scope), and this scoring carries none; score it with "
        "driver_scoring.scoring_from_formation (a test: tests/formed_scoring.formed)")
    pairs: PairScope = episode_scope(scoring.formation)
    natural_by_voice: dict[int, list[Note]] = {
        voice: [
            Note(pitch=nat, onset=onset, duration=dur, voice=voice, degree=deg)
            for onset, dur, deg, nat in items
        ]
        for voice, items in ordered
    }
    crossings: list[PieceFault] = voice_crossing_faults(
        by_voice=natural_by_voice, metre=metre, spans=None, pairs=pairs,
    )
    assert not crossings, (
        f"episode voice crossing survived the by-construction gates: {crossings} "
        f"-- a seat produced a crossed vertical; fix at the producing seat, never "
        f"by repair here (L004/#0318, L030)"
    )


def episode_texture_faults(
    *,
    raw: dict[int, list[RawEpisodeNote]],
    metre: tuple[int, int],
    scoring: Scoring,
) -> list[PieceFault]:
    """The texture faults an episode's searches PRICED instead of refusing (operator ruling 2026-10-07,
    CLAUDE.md S *Out of the rut*), on its raw natural lines: every part fault between two PLAYERS
    (stage M4, nvoice_parts.md S5.3: a fused run past the formation's `fusion_max_bars`, two attacks
    running in unison or a unison held past `collision_max_beats`), by the checker's own ruler
    (`checker.piece_checker_parts.part_faults`). Each is a checker WARNING, so it is REPORTED -- the
    cascade traces it (`episode_renderer.cascade_episode`) and `check_piece` judges the piece -- and
    never refused here: the pair solve and the certified carriers pay for it and rank fewest first.
    Empty on a formation with no distinct pair."""
    notes: list[Note] = [
        Note(pitch=n.midi, onset=n.onset, duration=n.duration, voice=voice, degree=n.degree)
        for voice, items in raw.items() for n in items
    ]
    return part_faults(notes=notes, metre=metre, pairs=formation_scope(scoring.formation), spans=None) if notes else []


def episode_spelled_lines(
    *,
    raw: dict[int, list[RawEpisodeNote]],
    metre: tuple[int, int],
    scoring: Scoring,
    grid: HarmonicGrid,
) -> dict[int, list[Note]]:
    """The raw lines (`render_raw_lines.episode_raw_lines`) as SPELLED pre-tie notes, keyed exactly as *raw*
    (voice, then the raw line's index): the emit gate on the natural surface (`_assert_no_episode_crossing`),
    then the grid's chromatic spelling of every voice line in ONE joint `spell_lines` call (the OD-1/B2 raise
    component of L025)."""
    _assert_no_episode_crossing(
        ordered=[(voice, [(n.onset, n.duration, n.degree, n.midi) for n in items]) for voice, items in raw.items()],
        metre=metre, scoring=scoring)
    spelled_lines: list[list[int]] = spell_lines(
        lines=[([n.midi for n in items], [n.onset for n in items]) for items in raw.values()],
        grid=grid,
    )
    return {
        voice: [Note(pitch=pitch, onset=n.onset, duration=n.duration, voice=voice, degree=n.degree)
                for n, pitch in zip(items, spelled)]
        for (voice, items), spelled in zip(raw.items(), spelled_lines)
    }


def _degrees_to_notes(
    results: list[RepetitionResult],
    spec: EpisodeSpec,
    key: str,
    episode_end: Fraction,
    leader_voices: list[int],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    metre: tuple[int, int],
) -> list[Note]:
    """Convert all repetition results to Note objects with MIDI pitches: the raw lines
    (`render_raw_lines.episode_raw_lines`: natural-scale MIDI in the key's own mode, #0013, from each rep's
    seated frame, #0111 Stage 2.3, with the R016 truncation), spelled (`episode_spelled_lines`), then emitted
    sorted by (onset, voice). `scoring` scopes the emit gate."""
    spelled: dict[int, list[Note]] = episode_spelled_lines(
        raw=episode_raw_lines(results=results, spec=spec, key=key, episode_end=episode_end,
                              leader_voices=leader_voices),
        metre=metre, scoring=scoring, grid=harmonic_grid)
    notes: list[Note] = [n for line in spelled.values() for n in line]
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes


def _finalise_notes(
    results: list[RepetitionResult],
    spec: EpisodeSpec,
    key: str,
    episode_end: Fraction,
    leader_voices: list[int],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    metre: tuple[int, int],
) -> list[Note]:
    """Emit, tie, and R016-check the episode's notes (the tail of render_episode).

    Asserts: R016 -- no note extends beyond the episode's end boundary.
    """
    # 14-16. Convert to MIDI Notes (grid spelling), apply R016, sort
    notes: list[Note] = _degrees_to_notes(
        results=results, spec=spec, key=key,
        episode_end=episode_end, leader_voices=leader_voices,
        harmonic_grid=harmonic_grid, scoring=scoring, metre=metre,
    )

    # 16b. Hold each dominant pedal (#0465): a build-up's pedal is ONE note, but it is
    # emitted repetition by repetition because the rhythm grid is drawn per statement span,
    # before the zone is known. The reps that seated one carry the zone they hold, so the
    # merge is exact -- only the pedal voice, only inside its own zone, only at the pitch it
    # holds. Empty unless this episode seated a pedal, so every other episode is untouched.
    # The pedal is the rep's LOWER line, sounded by its follower (`EpisodeSpec.pair_other`).
    notes = hold_pedals(notes=notes, zones=frozenset(
        (spec.pair_other(leader_voices[i]), *rep.lower_pedal_zone)
        for i, rep in enumerate(results) if rep.lower_pedal_zone is not None
    ))

    # 17. Tie suspensions (v1.1 item 1): the solver's HC1 license only
    # admits an equal-pitch pair as a suspension preparation into a
    # strong beat; notate the tie by merging the pair, so the sustained
    # note carries into the dissonance and resolves down by step (the
    # shape R015 and the piece checker recognise). Shared tie (#0037,
    # A007): the same merge the statement realiser and the entry/exordium
    # renderers use, so every realised surface agrees.
    from theory.harmony import tie_suspensions
    notes = tie_suspensions(notes=notes, metre=metre)

    # Device D (duetto_genre.md S3.3a): the pseudo-third swell rides ON the finalised two-voice
    # surface (tie included, so the real voices are untouched). The double is certified clean against
    # the real voices at its producing seat (episode.pseudo_third), so the piece checker never has to;
    # empty unless THIS episode schedules it, so every other episode of every genre is byte-identical.
    notes = notes + pseudo_third.doubled_notes(
        results=results, spec=spec, key=key, episode_end=episode_end,
        leader_voices=leader_voices, harmonic_grid=harmonic_grid,
        real_notes=notes, metre=metre,
    )

    # R016 assertion
    for n in notes:
        assert n.onset < episode_end, (
            f"Note onset {n.onset} >= episode_end {episode_end}"
        )
        assert n.onset + n.duration <= episode_end, (
            f"Note extends to {n.onset + n.duration} > episode_end {episode_end}"
        )

    return notes
