"""The episode's material is chosen by its two SEAMS, not by one constant list (S2b, 2026-09-19).

Blind Bob on invention C/1000 refused the W1 build because "neighbouring episodes are
distinguished mainly by transposition, which is not difference". The cause was exact: every
ground LINK took `_HEAD_FIRST`, so every link spun the kopfmotiv. Each check below is
FALSIFIABLE against that constant -- under it all five would return the head-first list.
"""
from episode.episode_planner_material import GapSeams, preference_for

_LINK: str = "link"
_PANEL: str = "D.sequence.down"


def _seams(
    *, previous: str = "statement", nxt: str = "statement",
    frm: bool = False, into: bool = False,
) -> GapSeams:
    return GapSeams(
        previous_treatment=previous, next_treatment=nxt,
        from_arrival=frm, into_arrival=into,
    )


def check_a_plain_link_between_two_statements_answers_the_head() -> None:
    """The one case the old constant got right -- kept, so the fix is additive."""
    assert preference_for(device=_LINK, seams=_seams())[0] == "kopfmotiv"


def check_a_link_after_an_inversion_keeps_the_inverted_material() -> None:
    """W1's rule, unchanged: continuity across the seam behind."""
    assert preference_for(
        device=_LINK, seams=_seams(previous="inversion"))[0] == "inverted_kopfmotiv"


def check_a_gap_that_DELIVERS_an_inversion_also_takes_it() -> None:
    """The forward half W1 lacked. Falsifiable: under W1 this returned kopfmotiv for a link
    and kadenz for a panel, which is what made bars 11-12 and 19-20 the same thought at the
    fifth (both panels, both kadenz)."""
    assert preference_for(
        device=_LINK, seams=_seams(nxt="inversion"))[0] == "inverted_kopfmotiv"
    assert preference_for(
        device=_PANEL, seams=_seams(nxt="inversion"))[0] == "inverted_kopfmotiv"


def check_a_gap_driving_into_a_key_arrival_spins_out() -> None:
    """The travelling episode takes the fortspinnung -- the modulating device of the idiom.
    Falsifiable: under W1 a link into an arrival took kopfmotiv and a panel took kadenz."""
    assert preference_for(device=_LINK, seams=_seams(into=True))[0] == "fortspinnung"
    assert preference_for(device=_PANEL, seams=_seams(into=True))[0] == "fortspinnung"


def check_a_gap_departing_a_key_arrival_settles_on_the_cadenz() -> None:
    """The new key has just been stated; the episode confirms it. Falsifiable: under W1 this
    link took kopfmotiv (it is the bars-30-32 gap of invention G/1000)."""
    assert preference_for(device=_LINK, seams=_seams(frm=True))[0] == "kadenz"


def check_driving_into_an_arrival_outranks_departing_one() -> None:
    """A link BETWEEN two arrivals travels; it does not settle. Both of invention C/1000's
    long links are of this shape."""
    assert preference_for(
        device=_LINK, seams=_seams(frm=True, into=True))[0] == "fortspinnung"


def check_an_inversion_seam_outranks_both_arrival_rules() -> None:
    """Material continuity is the stronger tie: the notes, not the key."""
    assert preference_for(
        device=_PANEL, seams=_seams(nxt="inversion", frm=True, into=True),
    )[0] == "inverted_kopfmotiv"


def check_every_rule_names_a_complete_preference_list() -> None:
    """Each list must cover all four zones, so the fall-through to the pair's capability set
    can never run off the end (skeleton_for's assert)."""
    zones = {"kopfmotiv", "inverted_kopfmotiv", "kadenz", "fortspinnung"}
    cases = (
        _seams(), _seams(previous="inversion"), _seams(nxt="inversion"),
        _seams(into=True), _seams(frm=True),
    )
    for device in (_LINK, _PANEL, "D.solo", "dominant_prep"):
        for seams in cases:
            assert set(preference_for(device=device, seams=seams)) == zones
