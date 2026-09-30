"""The entry-seam law (`counterpoint.entry_seam_law`; fingerprints W1 S4.7c): the fixtures it MUST
reject -- each a hand-over the record names (D/37 bar 24, the stopped build's two sevenths, the
falling augmented second, parallels across the join) -- and the ones it MUST accept, the spine and
every partner Bach uses (`data/mined/<slice>/entry_seam.yaml`).

MIDI: C4 = 60. Keys are serenda key strings, the ARRIVAL's key, which both pitches are spelled in.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from analysis.form.entry_seam_read import read_join
from counterpoint.entry_seam_law import (
    AUGMENTED_SECOND, CONSONANT_LEAP, LAWFUL_MOVES, REPEAT, REPEAT_INTO_REPEAT, RESOLVED_LEAP,
    STEP_MOVE, UNRESOLVED_LEAP, StampOpening, join_move, seam_lawful,
)
from episode.solver_pair import PairBoundary


# --- must REJECT -------------------------------------------------------------------------------


def check_d37_bar_24_the_unresolved_tritone_is_refused() -> None:
    """F#5 into the countersubject's C5 (E minor), which leaves by a third to A4: Bob's fault."""
    assert join_move(last=78, first=72, second=69, key="Em") == UNRESOLVED_LEAP


def check_the_falling_augmented_second_is_refused_even_with_a_step_after() -> None:
    """D#5 (raised in B minor's V/iv) into C5 in E minor: the raised seventh falling to the lowered
    sixth -- the stopped build's next-ranked D/37 candidate. Never lawful, whatever follows."""
    assert join_move(last=75, first=72, second=71, key="Em") == AUGMENTED_SECOND
    assert join_move(last=68, first=65, second=64, key="Am") == AUGMENTED_SECOND


def check_the_stopped_builds_seventh_left_by_leap_is_refused() -> None:
    """Invention Dm/1019 bar 17's replacement: C4 up a major seventh to B4, left by a third."""
    assert join_move(last=60, first=71, second=68, key="Dm") == UNRESOLVED_LEAP


def check_a_leap_beyond_the_octave_left_by_a_repeat_is_refused() -> None:
    """D/37 bar 42's bass: F#2 up a minor thirteenth to D4, which repeats."""
    assert join_move(last=42, first=62, second=62, key="D") == UNRESOLVED_LEAP


def check_a_diminished_fourth_left_by_leap_is_refused() -> None:
    """G#4 up to C5 in A minor is a diminished fourth (the raised seventh to the third), a
    dissonance by its letters though its four semitones are a major third's."""
    assert join_move(last=68, first=72, second=76, key="Am") == UNRESOLVED_LEAP


def check_a_repeat_into_a_repeated_opening_is_refused() -> None:
    """D/37 bar 42 (Bob, 2026-09-30): the left hand ends D4 and its entry opens D4 D4 -- one pitch
    sounded on across the seam, so the entry cannot be heard to begin. Refused in either voice."""
    assert join_move(last=62, first=62, second=62, key="D") == REPEAT_INTO_REPEAT
    openings = (StampOpening(first=74, second=74, key="D"), StampOpening(first=62, second=62, key="D"))
    assert not seam_lawful(closing=(74, 62), openings=openings, opening_vertical=(74, 62))


def check_parallel_octaves_across_the_seam_are_refused() -> None:
    """E5/E4 into F5/F4: both voices step, so the melody is lawful and the pair is not."""
    openings = (StampOpening(first=77, second=76, key="C"), StampOpening(first=65, second=64, key="C"))
    assert not seam_lawful(closing=(76, 64), openings=openings, opening_vertical=(77, 65))


def check_one_unlawful_voice_refuses_the_seam() -> None:
    openings = (StampOpening(first=72, second=69, key="Em"), StampOpening(first=52, second=52, key="Em"))
    assert not seam_lawful(closing=(78, 47), openings=openings, opening_vertical=(72, 52))


def check_a_boundary_is_one_kind_never_both_or_neither() -> None:
    """The joint solve's boundary is the next rep's opening OR the entry-seam law."""
    for kwargs in ({}, {"next_leader_midi": 60, "next_follower_midi": 48,
                        "seam": lambda _a, _b: True}):
        with pytest.raises(AssertionError):
            PairBoundary(leader_base_pos=28, follower_base_pos=21, root_pc=0,
                         scale=(0, 2, 4, 5, 7, 9, 11), **kwargs)


# --- must ACCEPT -------------------------------------------------------------------------------


def check_the_spine_and_partners_are_lawful() -> None:
    assert join_move(last=71, first=72, second=69, key="Em") == STEP_MOVE      # B4-C5, D/37's cure
    assert join_move(last=62, first=62, second=64, key="D") == REPEAT          # into an opening that moves
    assert join_move(last=64, first=64, second=66, key="Em") == REPEAT         # BWV 802 bar 19: E4 into E4 F#4
    assert join_move(last=61, first=62, second=62, key="D") == STEP_MOVE       # a step into a repeated head
    assert join_move(last=57, first=62, second=62, key="D") == CONSONANT_LEAP  # a leap into it
    assert join_move(last=62, first=66, second=64, key="D") == CONSONANT_LEAP  # third
    assert join_move(last=57, first=62, second=64, key="D") == CONSONANT_LEAP  # fourth
    assert join_move(last=62, first=69, second=67, key="D") == CONSONANT_LEAP  # fifth
    assert join_move(last=62, first=71, second=69, key="D") == CONSONANT_LEAP  # sixth
    assert join_move(last=50, first=62, second=64, key="D") == CONSONANT_LEAP  # octave
    assert {STEP_MOVE, REPEAT, CONSONANT_LEAP, RESOLVED_LEAP} == LAWFUL_MOVES


def check_a_dissonant_leap_resolved_by_step_is_lawful() -> None:
    """Bach's own: BWV 775 bar 46, the bass C#4 down a major seventh to D3, then E3 (an octave-
    displaced leading tone); a tritone and a diminished fourth each left by step."""
    assert join_move(last=61, first=50, second=52, key="Dm") == RESOLVED_LEAP
    assert join_move(last=65, first=71, second=72, key="C") == RESOLVED_LEAP
    assert join_move(last=68, first=72, second=71, key="Am") == RESOLVED_LEAP


def check_the_letters_follow_the_arrival_key() -> None:
    """D#5 to C5 is a third where C is read as B# (B minor) and an augmented second in E minor."""
    assert join_move(last=75, first=72, second=71, key="Bm") == CONSONANT_LEAP
    assert join_move(last=75, first=72, second=71, key="Em") == AUGMENTED_SECOND


def check_a_lawful_seam_and_oblique_or_contrary_perfects_pass() -> None:
    openings = (StampOpening(first=72, second=69, key="Em"), StampOpening(first=52, second=52, key="Em"))
    assert seam_lawful(closing=(71, 47), openings=openings, opening_vertical=(72, 52))
    # contrary motion into an octave, and a held voice (oblique) into a fifth: no parallel
    assert seam_lawful(closing=(74, 55), openings=(StampOpening(72, 71, "C"), StampOpening(60, 62, "C")),
                       opening_vertical=(72, 60))
    assert seam_lawful(closing=(67, 60), openings=(StampOpening(67, 69, "C"), StampOpening(60, 62, "C")),
                       opening_vertical=(67, 60))


def check_a_voice_the_stamp_does_not_sound_is_not_judged() -> None:
    assert seam_lawful(closing=(78, 47), openings=(None, StampOpening(52, 52, "Em")),
                       opening_vertical=None)


# --- the Bach reader ---------------------------------------------------------------------------


def check_the_reader_judges_parallels_only_where_both_voices_attack() -> None:
    """Octaves C5/C4 -> D5/D4 across the join: a parallel when both attack at it, oblique (not
    judged) when the lower holds across."""
    j: Fraction = Fraction(1)
    top = [(Fraction(3, 4), Fraction(1, 4), 72), (j, Fraction(1, 4), 74), (Fraction(5, 4), Fraction(1, 4), 76)]
    low = [(Fraction(3, 4), Fraction(1, 4), 60), (j, Fraction(1, 4), 62), (Fraction(5, 4), Fraction(1, 4), 64)]
    both = read_join(voices=[top, low], entering=frozenset({0}), join=j, key_at=lambda _o: "C")
    assert (both.parallel_pairs, both.attacking_pairs) == (1, 1)
    held = [(Fraction(3, 4), Fraction(1, 2), 60), (Fraction(5, 4), Fraction(1, 4), 62)]
    oblique = read_join(voices=[top, held], entering=frozenset({0}), join=j, key_at=lambda _o: "C")
    assert (oblique.parallel_pairs, oblique.attacking_pairs) == (0, 0)
    assert [v.move for v in both.voices] == [STEP_MOVE, STEP_MOVE]
