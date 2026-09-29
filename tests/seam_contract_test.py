"""Tests for the N6 seam contract (#0008, OD-E): the D013 pair
predicate, the episode end-side vetoes, the #0017 start-side veto,
the driver's seam-vertical extraction, and the entry gate's
context-aware fault counting."""

from collections import Counter
from fractions import Fraction

from functools import partial

from checker import piece_checker
from checker.pair_scope import PAIR_DEFAULT
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = partial(piece_checker.check_piece, pairs=PAIR_DEFAULT)
from checker.piece_checker import is_parallel_perfect_pair
from common.domain import (
    CadenceSpec,
    GeneratedSubjectPair,
    HarmonicGrid,
    HarmonicSlot,
    Note,
    SubjectZones,
)
from driver import _first_vertical_within, _last_vertical_before
from episode.episode_renderer import (
    StartSeam,
    _decouple_locked_knots,
    _end_seam_follower_knots,
    _seam_safe_final_pl,
)
from episode.episode_solver import EpisodeKnot
from episode.rhythm_transform import TransformedGrid
from planner.entry_planner import _adjacent_context_notes, _new_faults
from theory.harmony import MAJOR_SCALE_ST, diatonic_pos_to_midi

METRE: tuple[int, int] = (4, 4)
C4_BASE_POS: int = 4 * 7  # anchor: pl 0 = C4 (MIDI 60), opening degree 1


def _midi(pl: int) -> int:
    return diatonic_pos_to_midi(
        pos=C4_BASE_POS + pl, root_pc=0, scale=MAJOR_SCALE_ST,
    )


def _c_slot(end: Fraction) -> HarmonicGrid:
    return HarmonicGrid(slots=(
        HarmonicSlot(
            start=Fraction(0), end=end, local_key="C", function="T",
            numeral="I", root_pc=0, chord_pcs=frozenset({0, 4, 7}),
            raised_natural_pcs=frozenset(), is_dominant_prep=False,
        ),
    ))


# ---------------------------------------------------------------------------
# D013 pair predicate (single source of truth)
# ---------------------------------------------------------------------------


def check_parallel_pair_predicate() -> None:
    # The live C_42 shape: compound fifths, both voices stepping up.
    assert is_parallel_perfect_pair(a1=72, b1=41, a2=74, b2=43)
    # Am_2026 8.1: octaves, both voices stepping down.
    assert is_parallel_perfect_pair(a1=64, b1=52, a2=62, b2=50)
    # Oblique: one voice holds its pitch.
    assert not is_parallel_perfect_pair(a1=72, b1=41, a2=72, b2=43)
    # Contrary into a perfect: hidden-motion class, not D013.
    assert not is_parallel_perfect_pair(a1=72, b1=41, a2=67, b2=48)
    # Class change: fifth into octave.
    assert not is_parallel_perfect_pair(a1=72, b1=41, a2=74, b2=50)
    # Imperfect classes never qualify.
    assert not is_parallel_perfect_pair(a1=72, b1=44, a2=74, b2=46)


# ---------------------------------------------------------------------------
# End-side veto helpers
# ---------------------------------------------------------------------------


def check_seam_safe_final_pl_escapes_via_chord_degree() -> None:
    """Final E4 (pl 2) over leader E5 would ride octaves into the next
    stamp's F4/F5; the root (pl 0, C4) is the nearest safe chord tone."""
    safe: int | None = _seam_safe_final_pl(
        base_pl=2, opening_degree=1, base_pos=C4_BASE_POS,
        other_final_midi=76,
        next_self_midi=65, next_other_midi=77,
        chord_tiers=(
            frozenset({1, 3}), frozenset({1, 3, 5}),
            frozenset(range(1, 8)),
        ),
        pl_bounds=(-7, 7),
        root_pc=0, scale=MAJOR_SCALE_ST,
    )
    assert safe == 0, f"expected the root pl 0, got {safe}"
    assert not is_parallel_perfect_pair(
        a1=_midi(safe), b1=76, a2=65, b2=77,
    )


def check_seam_safe_final_pl_none_when_bounds_pin_the_parallel() -> None:
    safe: int | None = _seam_safe_final_pl(
        base_pl=2, opening_degree=1, base_pos=C4_BASE_POS,
        other_final_midi=76,
        next_self_midi=65, next_other_midi=77,
        chord_tiers=(frozenset({3}),),
        pl_bounds=(2, 2),
        root_pc=0, scale=MAJOR_SCALE_ST,
    )
    assert safe is None


def check_end_seam_follower_knot_moves_only_when_vetoed() -> None:
    knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
        EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2),
    ]
    common = dict(
        leader_final_midi=76,
        next_leader_midi=77,
        lower_opening=1,
        follower_base_pos=C4_BASE_POS,
        pl_low=-7, pl_high=7,
        harmonic_grid=_c_slot(end=Fraction(2)),
        frame_key="C",
        bar_length=Fraction(1),
    )
    # E4 under E5 into F4/F5: octaves in parallel; the knot must move.
    moved: list[EpisodeKnot] = _end_seam_follower_knots(
        f_knots=knots, next_follower_midi=65, **common,
    )
    assert moved[-1].pitch_level != 2
    assert not is_parallel_perfect_pair(
        a1=76, b1=_midi(moved[-1].pitch_level), a2=77, b2=65,
    )
    # A next stamp opening a sixth apart completes nothing: untouched.
    clean: list[EpisodeKnot] = _end_seam_follower_knots(
        f_knots=knots, next_follower_midi=68, **common,
    )
    assert clean[-1].pitch_level == 2


# ---------------------------------------------------------------------------
# Start-side veto (the #0017 re-derivation)
# ---------------------------------------------------------------------------


def _locked_grid_and_knots() -> tuple[TransformedGrid, list[EpisodeKnot]]:
    grid: TransformedGrid = TransformedGrid(
        positions=tuple(
            (Fraction(i, 4), Fraction(1, 4)) for i in range(3)
        ),
        knot_mask=(True, True, True),
        transform_name="original",
    )
    knots: list[EpisodeKnot] = [
        EpisodeKnot(
            onset=Fraction(i, 4),
            degree=((1 - 1 + pl) % 7) + 1,
            pitch_level=pl,
        )
        for i, pl in enumerate([-7, -6, -5])  # octave-locked to leader
    ]
    return grid, knots


def check_decouple_first_knot_respects_start_seam() -> None:
    """A contour-locked follower's re-derived FIRST knot must not
    complete a parallel from the previous span's closing vertical;
    without the seam the same setup demonstrably would (falsifiable)."""
    grid, knots = _locked_grid_and_knots()
    common = dict(
        f_grid=grid,
        leader_pls=(0, 1, 2),
        leader_degrees=(1, 2, 3),
        lower_opening=1,
        pl_low=-20, pl_high=10,
        follower_is_above=False,
        harmonic_grid=_c_slot(end=Fraction(2)),
        frame_key="C",
        metre=METRE,
        rep_onset=Fraction(0),
        bar_length=Fraction(1),
    )
    prev_leader, prev_follower = 62, 50   # the previous span closed D4/D3
    leader_first = 64                     # the leader opens on E4
    bare: list[EpisodeKnot] = _decouple_locked_knots(
        f_knots=list(knots), **common,
    )
    assert is_parallel_perfect_pair(
        a1=prev_leader, b1=prev_follower,
        a2=leader_first, b2=_midi(bare[0].pitch_level),
    ), "without the seam the re-derivation must walk into the parallel"
    vetoed: list[EpisodeKnot] = _decouple_locked_knots(
        f_knots=list(knots),
        start_seam=StartSeam(
            prev_leader_midi=prev_leader,
            prev_follower_midi=prev_follower,
            leader_first_midi=leader_first,
            follower_base_pos=C4_BASE_POS,
        ),
        **common,
    )
    assert not is_parallel_perfect_pair(
        a1=prev_leader, b1=prev_follower,
        a2=leader_first, b2=_midi(vetoed[0].pitch_level),
    )


# ---------------------------------------------------------------------------
# Driver seam-vertical extraction
# ---------------------------------------------------------------------------


def check_seam_vertical_extraction() -> None:
    notes: list[Note] = [
        Note(pitch=72, onset=Fraction(0), duration=Fraction(1, 2),
             voice=0, degree=1),
        Note(pitch=41, onset=Fraction(1, 4), duration=Fraction(1, 4),
             voice=1, degree=4),
        Note(pitch=74, onset=Fraction(1, 2), duration=Fraction(1, 2),
             voice=0, degree=2),
        Note(pitch=43, onset=Fraction(1, 2), duration=Fraction(1, 2),
             voice=1, degree=5),
    ]
    assert _last_vertical_before(
        notes=notes, boundary=Fraction(1, 2), lead=0, follower=1,
    ) == {0: 72, 1: 41}
    # A bass-led episode anchors on the same pair: the order of lead and follower is immaterial.
    assert _first_vertical_within(
        notes=notes, start=Fraction(1, 2), end=Fraction(1), lead=1, follower=0,
    ) == {0: 74, 1: 43}
    # A window where only one voice sounds yields no seam.
    assert _last_vertical_before(notes=notes, boundary=Fraction(1, 4), lead=0, follower=1) is None


def _note(pitch: int, onset: Fraction, duration: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1)


def check_the_seam_is_anchored_on_the_episodes_planned_pair() -> None:
    """Three parts sound; the episode's planned pair (lead 2, follower 0: the parts core's K10, S72) anchors the
    offset, and the third part is sampled where it sounds there (here it has not yet entered)."""
    notes = [_note(72, Fraction(0), Fraction(1, 2), 0), _note(67, Fraction(1, 4), Fraction(1, 4), 1),
             _note(48, Fraction(0), Fraction(1), 2)]
    assert _last_vertical_before(notes=notes, boundary=Fraction(1, 2), lead=2, follower=0) == {0: 72, 2: 48}


def check_the_planned_pair_not_the_sounded_outer_voices_anchors_the_seam() -> None:
    """FALSIFIER: the planned pair is (0, 1) while part 2 also sounds. Anchored on the pair, the last shared offset is 0; anchored on the sounded outer voices
    (0, 2), as before K10, it would be 1/4, where part 2 has moved to 50."""
    notes = [_note(72, Fraction(0), Fraction(1, 2), 0), _note(60, Fraction(0), Fraction(1, 2), 1),
             _note(48, Fraction(0), Fraction(1, 4), 2), _note(50, Fraction(1, 4), Fraction(1, 4), 2)]
    assert _last_vertical_before(notes=notes, boundary=Fraction(1, 2), lead=0, follower=1) == {0: 72, 1: 60, 2: 48}


def check_a_window_missing_a_planned_part_yields_no_seam() -> None:
    """FALSIFIER: the planned follower (2) does not sound in the window, so there is no seam -- although two other
    parts do sound."""
    notes = [_note(72, Fraction(0), Fraction(1, 2), 0), _note(60, Fraction(0), Fraction(1, 2), 1)]
    assert _first_vertical_within(notes=notes, start=Fraction(0), end=Fraction(1), lead=0, follower=2) is None


# ---------------------------------------------------------------------------
# Entry gate: context-aware fault counting
# ---------------------------------------------------------------------------


def _two_voice(
    upper: list[tuple[int, Fraction]],
    lower: list[tuple[int, Fraction]],
    dur: Fraction,
) -> list[Note]:
    return [
        Note(pitch=p, onset=o, duration=dur, voice=0, degree=1)
        for p, o in upper
    ] + [
        Note(pitch=p, onset=o, duration=dur, voice=1, degree=1)
        for p, o in lower
    ]


def check_new_faults_counts_only_what_the_candidate_adds() -> None:
    q: Fraction = Fraction(1, 4)
    # Context carries its own parallel fifths (72/41 -> 74/43).
    context: list[Note] = _two_voice(
        upper=[(72, Fraction(0)), (74, q)],
        lower=[(41, Fraction(0)), (43, q)],
        dur=q,
    )
    baseline: Counter = Counter(
        (f.kind, f.onset, f.voices, f.detail)
        for f in _check_piece(notes=context, metre=METRE)
    )
    assert baseline, "the context fixture must carry its own fault"

    # A clean continuation (a third) adds nothing.
    clean: list[Note] = _two_voice(
        upper=[(76, Fraction(1, 2))], lower=[(48, Fraction(1, 2))], dur=q,
    )
    fresh = _new_faults(
        faults=_check_piece(notes=context + clean, metre=METRE),
        baseline=baseline,
    )
    assert [f for f in fresh if f.kind == "parallel_perfect"] == []

    # A fifth a step higher completes a parallel ACROSS the seam: the
    # gate must see exactly that one new fault.
    dirty: list[Note] = _two_voice(
        upper=[(76, Fraction(1, 2))], lower=[(45, Fraction(1, 2))], dur=q,
    )
    fresh = _new_faults(
        faults=_check_piece(notes=context + dirty, metre=METRE),
        baseline=baseline,
    )
    seam_parallels = [f for f in fresh if f.kind == "parallel_perfect"]
    assert len(seam_parallels) == 1
    assert seam_parallels[0].onset == Fraction(1, 2)


def _minimal_pair() -> GeneratedSubjectPair:
    degrees: list[int] = [1, 2, 3, 2, 1, 7, 1, 2]
    return GeneratedSubjectPair(
        subject_degrees=degrees,
        subject_durations=[Fraction(1, 4)] * 8,
        answer_degrees=degrees,
        answer_durations=[Fraction(1, 4)] * 8,
        answer_type="octave",
        cs1_degrees=[3, 4, 5, 4, 3, 2, 3, 4],
        cs1_durations=[Fraction(1, 4)] * 8,
        cs2_degrees=None,
        cs2_durations=None,
        subject_pitch_levels=[0, 1, 2, 1, 0, -1, 0, 1],
        cs1_pitch_levels=[0, 1, 2, 1, 0, -1, 0, 1],
        cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=4, fortspinnung_end=6, kadenz_end=8,
            codetta_end=None,
        ),
        home_key="C",
        metre=METRE,
        cs1_transform="cp_sat",
        stretto_offset=None,
    )


def check_adjacent_context_renders_only_adjoining_stamps() -> None:
    """Only the cadence ending at the entry's start (or starting at
    its end) is context; a distant cadence is not."""
    adjoining: CadenceSpec = CadenceSpec(
        bar=16, cadence_type="HC", local_key="G", suspension=None,
        bars=1, octaves={0: [4, 4], 1: [3, 3]},
    )
    distant: CadenceSpec = CadenceSpec(
        bar=8, cadence_type="HC", local_key="C", suspension=None,
        bars=1, octaves={0: [4, 4], 1: [3, 3]},
    )
    notes: list[Note] = _adjacent_context_notes(
        bar=17, entry_bars=2,
        cadences=[adjoining, distant],
        planned_entries=[], exposition_count=2,
        pair=_minimal_pair(),
    )
    assert notes, "the adjoining cadence must render as context"
    assert all(Fraction(15) <= n.onset < Fraction(16) for n in notes), (
        "only the adjoining stamp's window may appear in the context"
    )
    none_adjacent: list[Note] = _adjacent_context_notes(
        bar=11, entry_bars=2,
        cadences=[adjoining, distant],
        planned_entries=[], exposition_count=2,
        pair=_minimal_pair(),
    )
    assert none_adjacent == []

