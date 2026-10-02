"""The carrier's anchor seam (#0414; operator ruling 2026-09-22, S5.1 item 12): at a rep joint the
figure opens on the chord member nearest the voice's previous close, so the frame's drift is not
quantised to an octave. Falsifiable: return shift 0 always and the joint fixture below leaps.
"""
from counterpoint.arpeggio_anchor import anchor_shift, rotated
from counterpoint.arpeggiate import _reachable_pls


def check_rotation_walks_the_chord_members() -> None:
    """root -> third -> fifth -> root, and a shape keeps its inversion: 1-3-1-5-1 on the third is
    3-5-3-1-3."""
    assert [rotated(o, 1) for o in (0, 2, 0, 4, 0)] == [2, 4, 2, 0, 2]
    assert [rotated(o, 2) for o in (0, 2, 4)] == [4, 0, 2]
    assert rotated(1, 1) == 1, "an offset that names no triad member is left alone"


def check_a_drifted_frame_takes_the_nearest_member_not_an_octave() -> None:
    """The frame sits on degree 1; the previous close is pitch level +3 (the frame's fourth). The
    root of a I chord reaches only pl 0 (+7 is out of reach) -- three steps away -- while its third
    (pl +2) and fifth (pl +4) are one step away each. The anchor leaves the root; the tie between
    the two takes the nearer rotation, the third."""
    shift = anchor_shift(first_offset=0, root_deg=1, near=3,
                         reachable_pls=lambda deg: _reachable_pls(deg, 1))
    assert rotated(0, shift) == 2, f"expected the third, got member {rotated(0, shift)}"


def check_a_joint_inside_its_slot_never_restrikes() -> None:
    """REJECT the stammer (D/37 bar 5, Am/1003 bars 5 and 8): a rep entering its slot mid-slot, whose previous
    close (pl 0) IS the chord's root, opens on another member -- the nearer of third (pl +2) and fifth (pl -3,
    the fifth below), the third -- never the root at the close."""
    shift = anchor_shift(first_offset=0, root_deg=1, near=0,
                         reachable_pls=lambda deg: _reachable_pls(deg, 1), inside=True)
    assert rotated(0, shift) != 0, "a joint inside its slot re-struck the close"
    assert rotated(0, shift) == 2, f"expected the nearer member, the third; got member {rotated(0, shift)}"


def check_a_smooth_joint_is_left_as_drawn() -> None:
    """REJECT a gratuitous re-voicing: when the root already lies at the previous close, the figure
    keeps its root anchor (ties keep shift 0)."""
    shift = anchor_shift(first_offset=0, root_deg=1, near=0,
                         reachable_pls=lambda deg: _reachable_pls(deg, 1))
    assert shift == 0
