"""A composed subject's spinnable zones must hold enough notes to BE spun (#0496 axis 2).

#0496 was filed on "the subject is welded to its countersubject as a two-bar block the piece can
only transpose and stamp", and every measurement since refutes it: the 2-bar frames are never
developmentally barren and the ONE-bar frames routinely are. `4-4_1bar_bar_2v` gives 10 of 33
prizes exactly one distinct material and `4-4_1bar_bar_2v_line` 8 of 13, against **0 of 500** for
both 2-bar frames. The subject's LENGTH is not the variable; the ZONE SPLIT is.

The cure the finding names is a refusal at construction, beside the legality check in the same
retry loop -- never a repair afterwards and never a planner-side knob alternating head and
inverted head to hide the poverty (both refused in its section 6). These pin the refusal, the one
zone it must NOT police, and the two things the finding's own spec got wrong:

- the AUTHORITY on zone viability already exists, `episode.episode_planner_zone._zone_viable`,
  and it is STRONGER -- it also requires enough CS notes overlapping the zone. It needs a realised
  subject+CS PAIR, and the composer has none: the CS is paired later by the DCP search. So
  construction can only test the subject half, and it shares the planner's CONSTANT rather than
  re-implementing its logic (A007);
- the refusal must NOT reach the canon. `subject_source_dcp.generate_subject` calls
  `gesture_compose.compose_subject` live for the canon family, whose own comment reads "canons are
  closed, so their subjects must not change". A canon imitates its subject whole and spins no zone,
  so the refusal lives in the LIBRARY composer only (`subject_library_compose.draft_faults`, refusal `zones`,
  subject_quality_first.md P6), and the canons' composer carries none (the `zones_must_spin` switch
  that once chose between them is gone; tests/counterpoint/subject_library_isolation_test.py pins
  that the canon never reaches the library's machinery).
"""
import pytest

from common.constants import MIN_ZONE_SKELETON_NOTES
from counterpoint.gesture_legal import zones_developable


def check_a_row_with_BOTH_spun_zones_PASSES() -> None:
    """Two notes of head, three of spin, three of close: three materials. The gate must let the
    library's good rows through -- without this the refusals below would pass on a gate that
    refused everything, and the sweep would return an empty library."""
    assert zones_developable(kopfmotiv_end=2, fortspinnung_end=5, note_count=8)


def check_a_ONE_NOTE_kadenz_ALONE_still_passes() -> None:
    """The case the finding's own wording would have refused, and it is most of the library. The
    composer closes on a ONE-note kadenz in almost every subject it builds -- measured over 120
    drafts per frame length, the splits are (4,1,1), (3,7,1), (3,15,1) and so on. Demanding two
    notes in BOTH spun zones refused 58 of 119 one-bar drafts and 40 of 66 two-bar drafts. A
    viable SPIN is a second material; that is enough."""
    assert zones_developable(kopfmotiv_end=3, fortspinnung_end=7, note_count=8)


def check_a_ONE_NOTE_fortspinnung_ALONE_still_passes() -> None:
    """The mirror case, and it is the one the committed library actually leans on: in
    `4-4_1bar_bar_2v`'s prizes the kadenz is viable in 23 of 33 rows and the fortspinnung in only
    7. A viable CLOSE is a second material just as a viable spin is."""
    assert zones_developable(kopfmotiv_end=3, fortspinnung_end=4, note_count=8)


def check_NEITHER_spun_zone_viable_is_REFUSED() -> None:
    """The fixture the gate must reject, and the only one. With both spun zones under the floor
    the planner is left with `kopfmotiv` and its inversion -- and the inverted head is the head,
    read upside down -- so every episode of every piece drawn on that row spins the same material
    and differs from its neighbours by transposition alone. That is exactly the shape the probe
    reports for the 10 condemned prize rows of `4-4_1bar_bar_2v`:
    `kopfmotiv+inverted_kopfmotiv`, nothing else."""
    assert not zones_developable(kopfmotiv_end=4, fortspinnung_end=5, note_count=6)


def check_an_EMPTY_pair_of_spun_zones_is_REFUSED() -> None:
    """The degenerate case of the same fault: a head that eats the whole subject. It must not slip
    through on a boundary being equal rather than less."""
    assert not zones_developable(kopfmotiv_end=8, fortspinnung_end=8, note_count=8)


def check_a_ONE_NOTE_kopfmotiv_is_ALLOWED() -> None:
    """The zone the gate must NOT police, and the reason is not squeamishness. A one-note head is
    a legitimate head MOTIF, and the head boundary drives `derive_answer_type`
    (`subject_import_zones`) -- policing it would change the ANSWER every piece sounds, which
    #0496 section 6 refuses by name. Only the two zones the episode planner spins are read."""
    assert zones_developable(kopfmotiv_end=1, fortspinnung_end=4, note_count=7)


def check_out_of_order_boundaries_THROW() -> None:
    """Zone boundaries are cumulative indices into one line. Out of order means the caller built
    them wrongly, and a silent False would read as "this subject is barren" -- hiding a
    construction bug as a library statistic, which is the failure mode this whole finding is
    about."""
    with pytest.raises(AssertionError, match="out of order"):
        zones_developable(kopfmotiv_end=5, fortspinnung_end=2, note_count=8)
    with pytest.raises(AssertionError, match="out of order"):
        zones_developable(kopfmotiv_end=2, fortspinnung_end=9, note_count=8)


def check_construction_and_the_PLANNER_share_one_floor() -> None:
    """A007. The episode planner is the authority (`_zone_viable`); construction checks the half
    it can see. Two layers writing `2` independently is exactly how they drift apart, so the floor
    is named once in `common.constants` and both read it."""
    assert MIN_ZONE_SKELETON_NOTES == 2, (
        "the floor moved; this is a library-shrinking decision, not a tuning knob"
    )
    n = MIN_ZONE_SKELETON_NOTES
    assert not zones_developable(kopfmotiv_end=0, fortspinnung_end=n - 1, note_count=2 * (n - 1))
    assert zones_developable(kopfmotiv_end=0, fortspinnung_end=n, note_count=n)
