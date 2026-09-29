"""The emit / finalisation phase of the episode renderer.

`_degrees_to_notes` realises every repetition result to MIDI `Note` objects
(natural-scale pitch, grid chromatic spelling, R016 truncation); `_finalise_notes`
then ties suspensions and asserts the R016 end boundary before returning the sorted
notes. Both were carved out of `render_episode` so the facade entry point stays
within the M008 statement budget; the bodies are a pure move -- byte-identical to
the former in-line block.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from checker.pair_scope import PairScope, episode_scope
from checker.piece_checker_crossing import voice_crossing_faults
from checker.piece_checker_faults import PieceFault
from common.domain import (
    EpisodeSpec,
    HarmonicGrid,
    Note,
    Scoring,
)
from episode import pseudo_third
from episode.render_grids import _pl_to_midi
from episode.render_types import RepetitionResult
from theory.grid_harmony import spell_lines
from theory.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    parse_key,
)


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
    """Convert all repetition results to Note objects with MIDI pitches.

    Pitch realisation: natural-scale MIDI from (pl, anchor) in the
    key's OWN mode (#0013), then the grid's chromatic spelling per
    voice line (spell_line -- the OD-1/B2 raise component of L025).
    R016 truncation: notes extending beyond episode_end are
    truncated; notes starting at or after it dropped.

    The stored opening octave IS the line's register frame (#0111 Stage 2.3):
    the per-rep capability-first register authority (`seat_voice`) already seated
    each line inside its voice's compass and recorded the seated octave -- the free
    tail stores its repetition's own, never re-seated (#0472) -- so
    realisation reads `base_pos = open_oct*7 + (open_deg-1)` directly -- the old
    emit-time whole-octave seat (`_anchor_pos_in_compass`, #0079/#0110) is gone
    (it could only translate, never reshape a span wider than a narrow consort
    compass). `scoring` is retained for the Phase-2 spelling seam (currently
    unused here)."""
    root_pc, key_mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if key_mode == "major" else MINOR_SCALE_ST

    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {}

    # The skeleton's two lines ride the episode's PLANNED pair (`spec.lead_voice`,
    # `spec.follower_voice`); a rep's follower is the other member of it
    # (`EpisodeSpec.pair_other`, the exchange swapping the two), not a re-spelled
    # `1 - leader` (#0156; nvoice_parts.md S10.6 item 122).
    for rep_idx, rep in enumerate(results):
        leader_v: int = leader_voices[rep_idx]
        follower_v: int = spec.pair_other(leader_v)

        lines: list[tuple[int, tuple[tuple[Fraction, Fraction], ...],
                          tuple[int, ...], int, int]] = [
            (leader_v, rep.upper_grid, rep.upper_pitch_levels,
             rep.upper_opening_degree, rep.upper_opening_octave),
            (follower_v, rep.lower_grid, rep.lower_pitch_levels,
             rep.lower_opening_degree, rep.lower_opening_octave),
        ]
        for voice, grid_positions, pls, open_deg, open_oct in lines:
            # The seated anchor (#0111 Stage 2.3): read it; do not re-seat.
            base_pos: int = open_oct * 7 + (open_deg - 1)
            for i, (onset, dur) in enumerate(grid_positions):
                if onset >= episode_end:
                    break
                deg, _oct, midi = _pl_to_midi(
                    pl=pls[i], base_pos=base_pos,
                    root_pc=root_pc, scale=scale,
                )
                actual_dur: Fraction = min(dur, episode_end - onset)
                if actual_dur <= Fraction(0):
                    continue
                raw.setdefault(voice, []).append((onset, actual_dur, deg, midi))

    notes: list[Note] = []
    ordered: list[tuple[int, list[tuple[Fraction, Fraction, int, int]]]] = (
        sorted(raw.items())
    )
    for _voice, items in ordered:
        items.sort(key=lambda t: t[0])

    _assert_no_episode_crossing(ordered=ordered, metre=metre, scoring=scoring)

    spelled_lines: list[list[int]] = spell_lines(
        lines=[
            ([m for _o, _d, _g, m in items], [o for o, _d, _g, _m in items])
            for _voice, items in ordered
        ],
        grid=harmonic_grid,
    )
    for (voice, items), spelled in zip(ordered, spelled_lines):
        for (onset, dur, deg, _nat), pitch in zip(items, spelled):
            notes.append(Note(
                pitch=pitch, onset=onset, duration=dur,
                voice=voice, degree=deg,
            ))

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

    # Device D (bicinium_genre.md S3.3a): the pseudo-third swell rides ON the finalised two-voice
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
