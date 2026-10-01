"""The peer counter-line holds a LINE instead of alternating between two pitches.

Every objective in `spun_peer_rank.ranked_peer_positions` used to be local to one onset, and `step` was
MINIMISED -- with `prev` itself a candidate, a consonant clear previous note took step 0, the weak
8th stepped one away, and the next strong beat minimised straight back. Two pitches, forever. The
`prev_dir` term makes continuing the peer's own direction a tie-break.

The WEAK onset is where it bites, and deliberately so: there `melodic` is the primary and
consonance only a late tiebreak, so the line's own direction can decide. On a STRONG onset
consonance still dominates outright -- persistence must never buy a line at the cost of a
strong-beat dissonance -- so the checks below assert exactly that asymmetry rather than a
uniform "it always continues", which would be the wrong contract.
"""
from realizer.spun_peer_rank import _PEER_BAND
from tests.spun_window_fixture import rank_peer

_LOW, _HIGH = 21, 108
# The peer's lane bounds, now REQUIRED (S1.1a): the whole MIDI range, so `in_window` is the constant 0
# the deleted window-None path gave -- every candidate lies inside the instrument compass, itself inside it.
_ANY_WINDOW: tuple[int, int] = (0, 127)
# The seat sits WELL below the figure on purpose: the #0264 clearance (`clear`) outranks the
# persistence term, so a seat near the figure's extreme lets clearance decide every candidate and
# the term under test never gets to speak. These checks isolate it; the clearance contract has its
# own tests in spun_hand_clearance_test.
_SEAT: int = 3
_FIG_MIDI: int = 84


def _pos_midi(pos: int) -> int:
    octave, degree = divmod(pos, 7)
    return 60 + 12 * octave + (0, 2, 4, 5, 7, 9, 11)[degree]


def _ranked(*, prev_pos: int, prev_dir: int, is_strong: bool) -> list[int]:
    """Never the PINNED onset: that branch is the functional bass stating its planned ROOT
    (campaign 5.15, #0381),
    where persistence is deliberately absent. These check the free counter-line that owns the
    rest of the bar."""
    return rank_peer(
        fig_midi=_FIG_MIDI, clear_midi=_FIG_MIDI - 9, base_pos=_SEAT, fig_is_upper=True,
        prev_pos=prev_pos, fig_dir=0, is_strong=is_strong, states_root=False,
        inst_low=_LOW, inst_high=_HIGH, pos_midi=_pos_midi, window=_ANY_WINDOW, prev_dir=prev_dir)


def check_a_travelling_line_keeps_travelling_on_a_weak_onset():
    """The defect in one assert. Falsifiable: on the pre-`prev_dir` ranking both directions tie on
    (melodic, clear, step) and the sort returned the LOWER position regardless of where the line
    was heading, which is the reversal that makes the two-pitch metronome."""
    assert _ranked(prev_pos=_SEAT, prev_dir=1, is_strong=False)[0] > _SEAT, "a rising line reversed"
    assert _ranked(prev_pos=_SEAT, prev_dir=-1, is_strong=False)[0] < _SEAT, "a falling line reversed"


def check_direction_is_the_only_thing_that_changed_between_them():
    """The two calls above differ ONLY in prev_dir, so the term is genuinely what decides -- not
    some asymmetry of the candidate window."""
    up = _ranked(prev_pos=_SEAT, prev_dir=1, is_strong=False)[0]
    down = _ranked(prev_pos=_SEAT, prev_dir=-1, is_strong=False)[0]
    assert up != down, "prev_dir must change the chosen note"
    assert up - _SEAT == _SEAT - down, "and it should be symmetric about the previous note"


def check_persistence_never_outranks_consonance_on_a_strong_beat():
    """The tie-break contract, and the reason this is safe to ship: on a strong onset the ranking
    is consonance-first, so the winner is the best consonance available whatever the line is
    doing. Both directions must agree on it."""
    with_up = _ranked(prev_pos=_SEAT, prev_dir=1, is_strong=True)[0]
    with_down = _ranked(prev_pos=_SEAT, prev_dir=-1, is_strong=True)[0]
    assert with_up == with_down, (
        "a strong beat must be decided by consonance, not by the peer's direction")


def check_no_direction_yet_is_inert():
    """The first onset of a bar has no direction, so the term must not fire at all."""
    assert _ranked(prev_pos=_SEAT, prev_dir=0, is_strong=False) == _ranked(
        prev_pos=_SEAT, prev_dir=0, is_strong=False), "deterministic (A005)"
    neutral = _ranked(prev_pos=_SEAT, prev_dir=0, is_strong=False)[0]
    assert neutral in (_SEAT - 1, _SEAT + 1), (
        f"with no direction the weak onset still prefers a real step, either way: {neutral}")


def check_the_line_stays_inside_its_register_band():
    """Persistence must not run away. The band is measured from the fixed SEAT, so a travelling
    line turns at the edge instead of climbing out of its register."""
    pos: int = _SEAT
    for _ in range(24):                       # far more onsets than any bar has
        pos = _ranked(prev_pos=pos, prev_dir=1, is_strong=False)[0]
        assert abs(pos - _SEAT) <= _PEER_BAND, f"the peer drifted past its band: {pos}"


def check_every_candidate_stays_on_the_peers_own_side():
    for pos in _ranked(prev_pos=_SEAT, prev_dir=1, is_strong=True):
        assert _pos_midi(pos) <= _FIG_MIDI - 9, "a candidate crossed onto the figure's side"
