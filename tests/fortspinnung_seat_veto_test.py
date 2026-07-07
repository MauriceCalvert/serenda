"""Falsifiable tests for the fortspinnung SEAT vetoes (finding #0122).

Every WITHIN-unit voice-leading choice in the package already carries the D013
parallel-perfect veto (the dialogue answer's _choose_rung, the walking bass's
interior moves). The SEATS did not: the dialogue answer's first note of a
lead-stretch and the walking bass's first note of each chord were chosen by
nearest-to-target with no look at the previous chord's vertical across the seam.
#0122 gives each seat the same veto, with a nearest-target fallback when the seam
is unknown or every rung parallels (D012).

The reject fixtures below are crafted verticals whose NEAREST seat completes a
parallel perfect while a farther legal seat does not: the vetoed seat must dodge,
and with the veto removed it reproduces the parallel. The accept fixtures pin the
byte-identical fallback (no seam / all-paralleling -> the bare nearest seat).
"""

from checker.piece_checker import is_parallel_perfect_pair
from figuration.fortspinnung.answer import _seat_answer
from figuration.fortspinnung.bass_engines import _seat


def check_answer_seat_dodges_a_seam_parallel_perfect() -> None:
    # Seam vertical: lead 72 over follower 60 (a bare octave). The lead now moves
    # to 74; the nearest-anchor follower rung 62 would move in parallel octaves
    # (72/60 -> 74/62), so the seat must pick 65 (a sixth, imperfect) instead.
    assert is_parallel_perfect_pair(72, 60, 74, 62), "fixture: 62 parallels"
    assert not is_parallel_perfect_pair(72, 60, 74, 65), "fixture: 65 is clean"
    seat = _seat_answer([62, 65, 69], anchor=62,
                        seam_lead=72, seam_foll=60, lead_now=74)
    assert seat == 65, f"the answer seat must dodge the seam parallel, got {seat}"


def check_answer_seat_falls_back_to_nearest_without_a_seam() -> None:
    # No seam threaded (a genuine period opening): the bare nearest-anchor seat,
    # byte-identical to the pre-#0122 behaviour.
    assert _seat_answer([62, 65, 69], anchor=62,
                        seam_lead=None, seam_foll=None, lead_now=74) == 62


def check_answer_seat_falls_back_when_every_rung_parallels() -> None:
    # If EVERY candidate parallels the seam (a degenerate register), the nearest
    # stands (D012): no silent hole, no worse fault chased.
    cands = [62, 74]                       # both octave-equivalents of the bass
    for m in cands:
        assert is_parallel_perfect_pair(72, 60, 74, m), f"fixture: {m} parallels"
    assert _seat_answer(cands, anchor=62,
                        seam_lead=72, seam_foll=60, lead_now=74) == 62


def check_walking_seat_dodges_a_seam_parallel_perfect() -> None:
    # Ladder with the bass pc (2 = D) at 38 and 50. Seam: lead 81 over bass 45.
    # The lead now opens at 74; the nearest rung 38 walks in parallel octaves
    # (81/45 -> 74/38), so the seat must take 50 (contrary motion, clean).
    lad = [38, 45, 50]

    def veto(m: int) -> bool:
        return is_parallel_perfect_pair(81, 45, 74, m)

    assert veto(38) and not veto(50), "fixture: 38 parallels, 50 is clean"
    assert _seat(lad, pc=2, target=38, veto=veto) == 2, "walking seat must dodge"


def check_walking_seat_is_byte_identical_without_a_veto() -> None:
    # No veto (or a never-firing one): the bare nearest-target seat, unchanged.
    lad = [38, 45, 50]
    assert _seat(lad, pc=2, target=38) == 0
    assert _seat(lad, pc=2, target=38, veto=lambda m: False) == 0
