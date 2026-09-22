"""The pair decision for a FUSED entry seat (planner.entry_pair_yield, #0414).

Falsifiers first: the ranking must refuse to hand a collision back, must refuse novelty bought with
Bach's order, and must refuse a yield that leaves its bounds; a seat the grid seated clean must come
back untouched (byte-identity for every entry that never fused).
"""
from collections import Counter
from fractions import Fraction

from common.domain import EntrySpec, Note
from planner.entry_pair_yield import _bounds, _choice_key, _inside, _moved, yield_fused_seat
from planner.entry_seat_judge import SeatContext, SeatVerdict
from tests.formal_planner_fixtures import make_pair, make_scoring


def _spec() -> EntrySpec:
    return EntrySpec(bar=7, local_key="C", lead_voice=1, treatment="statement",
                     register={0: (65, 77), 1: (41, 53)}, delay=None, entry_bars=1,
                     octaves={0: [4, 4, 4], 1: [3, 3, 4]})


def _verdict(*, errors: int = 0, inverted: int = 0, fusion: int = 0, warnings: int = 0,
             crossing: int = 0, reused: int = 0) -> SeatVerdict:
    return SeatVerdict(errors=["e"] * errors, inverted=inverted, warnings=warnings,
                       crossing=crossing, muddy=0, fusion=fusion, reused=reused, notes=[])


def _note(pitch: int, voice: int) -> Note:
    return Note(pitch=pitch, onset=Fraction(0), duration=Fraction(1, 4), voice=voice, degree=1)


def check_a_clean_seat_is_returned_untouched() -> None:
    """No fusion -> the very objects the grid chose, nothing judged (byte-identical entries)."""
    spec, verdict = _spec(), _verdict()
    ctx = SeatContext(pair=make_pair(), bar_length=Fraction(1), context=[], voice_ranges={},
                      baseline=Counter(), seats=frozenset())
    got_spec, got_verdict = yield_fused_seat(spec=spec, verdict=verdict, ctx=ctx, cs_voice=0,
                                             scoring=make_scoring(), entry_floor=38)
    assert got_spec is spec and got_verdict is verdict


def check_a_fused_seat_never_wins_back_over_a_clean_one() -> None:
    """MUST REJECT: the fused seat as the grid chose it (rank 0, no warning) against a clean
    partner yield carrying a warning -- fusion outranks warnings, so the clean one wins."""
    fused = (_spec(), _verdict(fusion=3), 0)
    clean = (_spec(), _verdict(warnings=1), 2)
    assert min([fused, clean], key=_choice_key) is clean


def check_the_lead_yields_before_the_partner() -> None:
    """Bach's order: two fresh clean seats -> the lead's move wins."""
    lead = (_spec(), _verdict(), 1)
    partner = (_spec(), _verdict(), 2)
    assert min([partner, lead], key=_choice_key) is lead


def check_a_repeated_seat_does_not_win_on_rank_alone() -> None:
    """The lead's move repeats a seat the piece has sounded; the partner's is fresh. Novelty ranks
    above the yield order, so the fresh one is kept -- never a paste bought with Bach's order."""
    lead = (_spec(), _verdict(reused=1), 1)
    partner = (_spec(), _verdict(), 2)
    assert min([lead, partner], key=_choice_key) is partner


def check_errors_and_inversion_dominate_everything() -> None:
    """A clean-register seat with an error never beats a fused one without."""
    fused = (_spec(), _verdict(fusion=5), 0)
    erroring = (_spec(), _verdict(errors=1), 1)
    inverted = (_spec(), _verdict(inverted=1), 2)
    assert min([erroring, inverted, fused], key=_choice_key) is fused


def check_a_move_shifts_one_voice_by_whole_octaves_only() -> None:
    moved = _moved(spec=_spec(), voice=1, step=-1)
    assert moved is not None
    assert moved.octaves == {0: [4, 4, 4], 1: [2, 2, 3]}


def check_a_move_off_the_octave_grid_is_refused() -> None:
    """MUST REJECT: octave 1 cannot go down one."""
    spec = EntrySpec(bar=1, local_key="C", lead_voice=1, treatment="statement",
                     register={0: (65, 77), 1: (41, 53)}, delay=None, entry_bars=1,
                     octaves={0: [4], 1: [1]})
    assert _moved(spec=spec, voice=1, step=-1) is None


def check_a_lower_lead_may_visit_down_to_the_entry_floor() -> None:
    """A keyboard's two hands share one planning band; a lower lead gets the genre's entry floor
    in place of its floor -- the OD-C ruling -- and a floor under the instrument clamps to the
    instrument's own sounding range (the fixture's left hand sounds from 29)."""
    scoring = make_scoring()
    band_floor, band_ceiling = scoring.voice_planning_band()[1]
    assert _bounds(voice=1, scoring=scoring, entry_floor=38) == (38, band_ceiling)
    assert _bounds(voice=1, scoring=scoring, entry_floor=None) == (band_floor, band_ceiling)
    assert _bounds(voice=1, scoring=scoring, entry_floor=20)[0] == 29


def check_a_yield_outside_its_bounds_is_not_a_candidate() -> None:
    """MUST REJECT: one note under the floor refuses the whole move."""
    notes = [_note(40, 1), _note(37, 1), _note(72, 0)]
    assert not _inside(notes=notes, voice=1, bounds=(38, 84))
    assert _inside(notes=notes, voice=1, bounds=(37, 84))
    assert not _inside(notes=[_note(72, 0)], voice=1, bounds=(0, 127)), "a silent voice is no seat"
