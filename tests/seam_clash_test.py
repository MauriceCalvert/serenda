"""The block path's entry/episode seams (plan_execute.md S7.4.1): the entry grid leaves a clash OPEN at its end
(`planner.entry_planner_seam.decided_faults`, (A)), the episode settles both its seams (`episode.render_seam_clash`,
(B)/(D)), and a subject the planner refuses is walked, never kept (`driver_weave.walks_subjects`, (C))."""
from fractions import Fraction

from checker.piece_checker_struck_second import KIND, unresolved_struck_second
from common.domain import Note
from driver_weave import walks_subjects
from episode.render_seam_clash import seam_clashes
from planner.entry_planner_seam import decided_faults
from tests.formal_planner_fixtures import make_brief, make_pair

S: Fraction = Fraction(1, 16)    # a semiquaver, in whole notes


def _n(pitch: int, onset: Fraction, dur: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=1)


# Duetto A/12241 bar 24, beat 2.25: the stretto follower's last B3 (then a rest) over the leader's A3 held to the seam.
_STRETTO_TAIL: tuple[Note, ...] = (_n(59, Fraction(0), 2 * S, 0), _n(57, Fraction(0), 3 * S, 1))
_EPISODE_ONSET: Fraction = 3 * S


def check_the_entry_grid_leaves_its_held_clash_open() -> None:
    """(A): the clash on the stretto's last notes, its leader sounding up to the episode, is no fault of the seat."""
    notes = list(_STRETTO_TAIL)
    faults = unresolved_struck_second(notes)
    assert [f.kind for f in faults] == [KIND]
    assert decided_faults(faults=faults, notes=notes, open_at=(_EPISODE_ONSET,)) == []


def check_the_entry_grid_keeps_a_clash_no_later_span_can_treat() -> None:
    """MUST REJECT (A): both voices stop before the seam, so no episode can step on -- the seat answers for it."""
    notes = [_n(59, Fraction(0), 2 * S, 0), _n(57, Fraction(0), 2 * S, 1)]
    faults = unresolved_struck_second(notes)
    assert [f.kind for f in decided_faults(faults=faults, notes=notes, open_at=(_EPISODE_ONSET,))] == [KIND]


def check_an_episode_opening_on_the_held_note_again_is_refused() -> None:
    """MUST REJECT (D): the episode's first attack re-strikes the held A3 (bar 24 as composed) -- a repeat is no step,
    and the follower has rested: the clash the seam decides is untreated."""
    episode = [_n(62, _EPISODE_ONSET, S, 0), _n(57, _EPISODE_ONSET, S, 1)]
    found = seam_clashes(notes=episode, neighbours=_STRETTO_TAIL, onset=_EPISODE_ONSET, end=Fraction(1),
                         starts=True, ends=False)
    assert [(f.kind, f.onset) for f in found] == [(KIND, Fraction(0))]


def check_an_episode_stepping_on_from_the_held_note_settles_it() -> None:
    """(D): the episode's lower voice steps A3 -> G#3: the leader treats the clash, so the seam is clean."""
    episode = [_n(62, _EPISODE_ONSET, S, 0), _n(56, _EPISODE_ONSET, S, 1)]
    assert seam_clashes(notes=episode, neighbours=_STRETTO_TAIL, onset=_EPISODE_ONSET, end=Fraction(1),
                        starts=True, ends=False) == []


# Duetto A/12241 bar 35 beat 4.5: the episode closes on E4/D4; the entry opens E4 (a repeat) over A3 (a leap).
_END: Fraction = Fraction(1, 8)
_CLOSE: list[Note] = [_n(64, Fraction(0), _END, 0), _n(62, Fraction(0), _END, 1)]


def check_an_episode_closing_on_a_second_its_entry_leaves_is_refused() -> None:
    """MUST REJECT (B): each voice's move into the entry is lawful alone (a repeat into a moving opening, a fourth),
    but neither steps on from the struck 2nd."""
    entry = (_n(64, _END, S, 0), _n(61, _END + S, S, 0), _n(57, _END, 2 * S, 1))
    found = seam_clashes(notes=_CLOSE, neighbours=entry, onset=Fraction(0), end=_END, starts=False, ends=True)
    assert [(f.kind, f.onset) for f in found] == [(KIND, Fraction(0))]


def check_an_episode_closing_on_a_second_its_entry_steps_from_is_clean() -> None:
    """(B): the entry's lower voice opens C#4, a step from D4: the clash is treated."""
    entry = (_n(64, _END, S, 0), _n(61, _END, 2 * S, 1))
    assert seam_clashes(notes=_CLOSE, neighbours=entry, onset=Fraction(0), end=_END, starts=False, ends=True) == []


def check_a_clash_the_stamp_already_decided_is_not_the_episode_s() -> None:
    """(D) reads only the clashes the SEAM decides: one whose voices both move on inside the stamp before is the
    stamp's own, whatever the episode does."""
    stamp = (_n(59, Fraction(0), S, 0), _n(64, S, 2 * S, 0), _n(57, Fraction(0), S, 1), _n(52, S, 2 * S, 1))
    episode = [_n(62, _EPISODE_ONSET, S, 0), _n(57, _EPISODE_ONSET, S, 1)]
    assert seam_clashes(notes=episode, neighbours=stamp, onset=_EPISODE_ONSET, end=Fraction(1),
                        starts=True, ends=False) == []


def check_an_imitative_drawn_subject_is_walked_and_a_pin_is_not() -> None:
    """(C): an imitative piece whose subject the pool drew walks the pool on a planner refusal; a pinned stem is an
    instruction, refused rather than walked; no pair, no walk."""
    pair = make_pair()
    assert walks_subjects(brief=make_brief(composition_model="imitative", subject_stem=None), pair=pair)
    assert not walks_subjects(brief=make_brief(composition_model="imitative", subject_stem="prize_C_47_2299"),
                              pair=pair)
    assert not walks_subjects(brief=make_brief(composition_model="imitative", subject_stem=None), pair=None)
