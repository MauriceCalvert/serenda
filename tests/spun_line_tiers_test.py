"""The solve's terms and their weights (stage M1w, design C3 S2, S2.2, S17; the weighted sum of 2026-10-07;
`planner.spun_line_tiers`, `planner.spun_line_weights`).

Must-rejects: a weight that is neither the unit nor Bach's measured rate (a `unit` term off the unit, a `bach` term
off its rate, one above the unit's own `d013`); a rates table of another schema, or missing a term's rate, read
instead of refused; an upper second voice above the planned apex left unpriced, or FILTERED out instead of priced; a
lower one priced; a melodic tritone into a change onset left unpriced (today's peer rule, S17); the leap cost
anything but ONE price graded by Bach's move sizes (his answer 7: no compound, no octave carry beside it), a hand-over
priced as a line move, or two octaves carried priced below one; a see-saw or pivot left unpriced,
an octave alternation priced, a model's own rocking priced; the peer carrying no rock (Bob's churn, C3 S17).
"""
from fractions import Fraction
from dataclasses import replace
from types import SimpleNamespace

import pytest

from planner.spun_line_ahead import rock_seed
from planner.spun_line_peer import peer_profile
from planner.spun_line_facts import LEVEL_BEAT, LEVEL_SKELETON, ROW_CHANGE, ROW_STRONG
from planner.spun_line_gates import above_apex, peer_band, role_rank
from planner.spun_line_rock import ROCK_START, drawn_rocks, rock_step
from planner.spun_line_tiers import free_cost, move_cost
from planner.spun_line_weights import (
    BASIS, BASIS_BACH, BASIS_MOVE, BASIS_TIE, BASIS_UNIT, LEAP, RATES_PATH, UNIT, W, leap_weights, weights,
)
from tests.spun_window_fixture import a_spun_window, an_onset

# The solved peer's profile (its frame is read only by its pin and binder, which these tests never call).
_PEER = peer_profile(frame=None)
# A WIDE profile: no tritone terms, no lane, a step cap of an octave -- the shape the deleted drawn bass had, kept as a
# fixture so the profile flags stay checked both ways.
_BASS = replace(_PEER, name="wide", max_step=7, tritone_change=False, tritone_every=False, tritone_seam=False,
                lane=False)


def _rock(midis: tuple[int, ...], *, saw: bool = False, pivot: bool = False) -> int:
    """The `seesaw` total of a bass line *midis* opening on `ROCK_START`."""
    rock, total = ROCK_START, 0
    for midi in midis:
        charge, rock = rock_step(rock=rock, midi=midi, model_saw=saw, model_pivot=pivot)
        total += charge
    return total // W["seesaw"]


def check_a_bass_see_saw_and_pivot_pay_seesaw() -> None:
    """Bob 2026-10-01: D_7 b11 D3-A3-D3-A3; G_4 b13 B2-F3 x5; a pivot D-A-D-F#-D; octave-displaced D-A-D'-A."""
    assert _rock((50, 57, 50, 57)) == 1
    assert _rock((47, 53, 47, 53, 47, 53, 47, 53, 47, 53)) == 7
    assert _rock((50, 57, 50, 54, 50)) == 1
    assert _rock((50, 57, 62, 57)) == 1


def check_free_bass_lines_pay_no_seesaw() -> None:
    """BWV 850's octave alternation, a leap and return, a walk, a repeat: none rocks."""
    assert _rock((50, 62, 50, 62, 50)) == 0
    assert _rock((50, 57, 50, 52)) == 0
    assert _rock((50, 52, 54, 55, 57)) == 0
    assert _rock((50, 50, 50, 50)) == 0


def check_the_models_own_rocking_is_free_and_only_its_own() -> None:
    assert _rock((50, 57, 50, 57), saw=True) == 0
    assert _rock((50, 57, 50, 54, 50), saw=True) == 1           # a see-saw licence does not license a pivot
    assert _rock((50, 57, 50, 54, 50), pivot=True) == 0
    assert drawn_rocks((None, 7, -7, 7), 3) == (True, False)
    assert drawn_rocks((None, 12, -12, 12), 3) == (False, False)   # octaves return to no other pitch class
    assert drawn_rocks((None, 7, -3, 3), 3) == (False, False)


def check_a_family_without_a_rock_pays_none_and_the_peer_carries_one() -> None:
    """The co-run carries no rock; the peer does since the weighted sum (Bob's churn, prelude 14 b2 A2-C3-A2-C3, is a
    see-saw then a pivot: C3 S17's `persist` cure became `seesaw` when Bach's own reversal rate priced `persist`)."""
    assert rock_step(rock=(), midi=57, model_saw=False, model_pivot=False) == (0, ())
    assert _PEER.rocks and _BASS.rocks
    assert _rock((45, 48, 45, 48, 50, 48, 45)) == 2, "the churn: the see-saw, then the pivot"



class _Frame:
    """A register frame whose apex for part 1 is *apex* (MIDI) in every bar."""

    def __init__(self, apex: int, voices: tuple[int, ...] = (1,)) -> None:
        self.apex = SimpleNamespace(midi_by_voice={v: apex for v in voices})
        self._apex = apex

    def breaks_apex(self, *, voice: int, bar: int, hi: int) -> bool:
        return hi > self._apex


def _upper_onset() -> object:
    window = a_spun_window(runner_above=False, base_pos=35, compass=(48, 96), runner_notes=((Fraction(0), Fraction(1), 60, 1),))
    return an_onset(window=window, fig_midi=60)


def check_the_apex_prices_an_upper_voice_above_it_and_filters_nothing() -> None:
    """C3 S2.2's apex, a COST since the weighted sum: an upper second voice above its part's planned apex pays the
    `apex` term; every candidate stays (must reject the old filter)."""
    from realizer.spun_peer_rank import peer_candidates
    onset = _upper_onset()
    frame = _Frame(apex=76)
    above = [p for p in peer_band(onset) if above_apex(onset, p, frame=frame)]
    assert above and all(onset.window.seat.pos_midi(p) > 76 for p in above)
    assert peer_band(onset) == list(peer_candidates(onset)), "no filter: the planned apex is priced, never cut"


def check_a_lower_second_voice_never_breaks_the_apex() -> None:
    window = a_spun_window(runner_above=True)
    onset = an_onset(window=window, fig_midi=72)
    assert not any(above_apex(onset, p, frame=_Frame(apex=0)) for p in peer_band(onset))


def check_a_voice_with_no_planned_apex_refuses() -> None:
    onset = _upper_onset()
    with pytest.raises(AssertionError, match="no planned apex"):
        above_apex(onset, peer_band(onset)[0], frame=_Frame(apex=76, voices=(0,)))


def check_every_weight_is_the_unit_or_bachs_rate() -> None:
    """The todo's guard: a `unit` term costs one warning; a `bach` term the unit x min(1, r(parallel_perfect) / r) of
    the mined table; a `move` term the unit's own rate per opportunity; the `tie` term (M1w's last tie-break, the seat)
    one point, a thousand of which never reach one point of a priced term (must reject the seat priced as a plan fact:
    it drew every line onto its seat, Bob's circling, 2026-10-07); none above `d013`, the top cost."""
    import yaml
    raw = yaml.safe_load(RATES_PATH.read_text(encoding="utf-8"))
    unit_rate = raw["unit"]["rate"]
    assert set(W) == set(BASIS)
    for name, basis in BASIS.items():
        if basis == BASIS_UNIT:
            assert W[name] == UNIT, name
        if basis == BASIS_MOVE:
            assert W[name] == round(UNIT * unit_rate), name
        if basis == BASIS_TIE:
            assert W[name] == 1 and 1000 * W[name] < min(w for n, w in W.items() if BASIS[n] != BASIS_TIE), name
        if basis == BASIS_BACH:
            rate = raw["terms"][name]["rate"]
            assert W[name] == (UNIT if rate <= unit_rate else round(UNIT * unit_rate / rate)), name
    assert max(W.values()) == W["d013"] == UNIT
    assert W["persist"] < W["diss"] < W["perf"], "Bach reverses more often than he strikes a dissonance or a perfect"


@pytest.mark.parametrize("broken", [
    {"schema": "other/1"},
    {"schema": "spun_cost_rates/1", "unit": {"rate": 0.004}, "terms": {}},
    {"schema": "spun_cost_rates/1", "unit": {"rate": 2.0}, "terms": {}},
], ids=["another schema", "a missing rate", "no rate at all"])
def check_a_broken_rates_table_refuses(broken: dict, tmp_path) -> None:
    import yaml
    path = tmp_path / "rates.yaml"
    path.write_text(yaml.safe_dump(broken), encoding="utf-8")
    with pytest.raises(AssertionError):
        weights(path=path)


def check_a_parallel_second_or_seventh_is_read_and_nothing_else() -> None:
    """`pdiss` (Bob's arch Bb_1021 b30: A2/G4 -> G2/F4): the same second / seventh class before and at the attack, both
    voices moving. Must reject: a seventh then a sixth, an oblique pair (one voice held), a seventh then a second, a
    parallel third."""
    from planner.spun_line_moves import parallel_dissonance
    assert parallel_dissonance(45, 67, 43, 65), "parallel sevenths"
    assert parallel_dissonance(60, 62, 62, 64), "parallel seconds"
    assert not parallel_dissonance(45, 67, 43, 64), "a seventh then a sixth"
    assert not parallel_dissonance(45, 67, 45, 66), "the lower voice held"
    assert not parallel_dissonance(45, 67, 43, 45), "a seventh then a second: no parallel"
    assert not parallel_dissonance(60, 64, 62, 65), "parallel thirds are no dissonance"


def check_role_is_zero_off_a_breath() -> None:
    onset = an_onset(window=a_spun_window(), fig_midi=72)
    assert role_rank(walk=None, onset=onset, pos=24) == 0


def _facts(row: str) -> SimpleNamespace:
    return SimpleNamespace(attack=(None, None), figdir=(0, 0), rows=("pinned", row), drawn=(None, None))


def check_a_tritone_into_a_change_onset_is_priced_for_the_peer_only() -> None:
    change, strong = _facts(ROW_CHANGE), _facts(ROW_STRONG)
    tritone = dict(i=1, prev_pos=24, pos=27, prev_midi=65, midi=71)
    fourth = dict(i=1, prev_pos=24, pos=27, prev_midi=65, midi=70)
    assert move_cost(facts=change, profile=_PEER, **tritone) - move_cost(facts=change, profile=_PEER, **fourth) == W["tritone"]
    assert move_cost(facts=strong, profile=_PEER, **tritone) == move_cost(facts=strong, profile=_PEER, **fourth)
    assert move_cost(facts=change, profile=_BASS, **tritone) == move_cost(facts=change, profile=_BASS, **fourth)


def check_the_corun_prices_a_tritone_on_every_move() -> None:
    """A3b.2: the co-run's melodic tritone is priced into ANY onset (C_9's F2-B1-F2), not only a change onset."""
    corun = replace(_PEER, name="corun", tritone_change=False, tritone_every=True, lane=False, attack=True)
    strong = _facts(ROW_STRONG)
    tritone = dict(i=1, prev_pos=24, pos=27, prev_midi=65, midi=71)
    fourth = dict(i=1, prev_pos=24, pos=27, prev_midi=65, midi=70)
    assert move_cost(facts=strong, profile=corun, **tritone) - move_cost(facts=strong, profile=corun, **fourth) == W["tritone"]


def _attack_cost(*, profile, struck: int | None, chord: bool = True, struck_chord: bool = False,
                 level: int = LEVEL_SKELETON, treated: bool = False) -> tuple[int, int]:
    """The free cost of the seat root under *struck*; *chord*: the root is a chord tone; *struck_chord*: so is the
    struck note."""
    midi = a_spun_window(runner_above=True, compass=(29, 96)).seat.pos_midi(24)
    pcs = ({midi % 12} if chord else set()) | ({struck % 12} if struck_chord and struck is not None else set())
    window = a_spun_window(runner_above=True, compass=(29, 96), chord_pcs=frozenset(pcs))
    onset = an_onset(window=window, fig_midi=84)
    facts = SimpleNamespace(onsets=(onset,), rows=(ROW_STRONG,), level=(level,))
    return free_cost(facts=facts, i=0, pos=window.seat.base_pos, midi=midi, pin=None, walk=None, profile=profile,
                     struck=None if struck is None else (struck, treated)), midi


_CORUN = replace(_PEER, name="corun", tritone_change=False, tritone_every=True, lane=False, attack=True)


def check_the_corun_attack_prices_a_struck_dissonance_never_a_consonance() -> None:
    """A3b.2 MUST REJECT: a co-run note a seventh, or a fourth, under a runner note STRUCK at the same onset charged
    nothing (Eb_23 b20/b22's sevenths); a tenth charged; the peer charged at all."""
    base, midi = _attack_cost(profile=_CORUN, struck=None)
    assert _attack_cost(profile=_CORUN, struck=midi + 11)[0] - base == W["attack"], "a major seventh struck together"
    assert _attack_cost(profile=_CORUN, struck=midi + 5)[0] - base == W["attack"], "a fourth above the lower part"
    assert _attack_cost(profile=_CORUN, struck=midi + 16)[0] == base, "a tenth is no dissonance"
    assert _attack_cost(profile=_PEER, struck=midi + 11)[0] == _attack_cost(profile=_PEER, struck=None)[0]


def check_the_corun_attack_reaches_every_common_attack() -> None:
    """A3b.3 MUST REJECT: a struck seventh at a SUB-BEAT onset charged nothing (006 b22, Eb_23 b21's beat-3.5 tritone,
    the A3b.2 refusals)."""
    weak = max(LEVEL_SKELETON, LEVEL_BEAT) + 1
    base, midi = _attack_cost(profile=_CORUN, struck=None, level=weak)
    assert _attack_cost(profile=_CORUN, struck=midi + 11, level=weak)[0] - base == W["attack"]


def check_a_corun_non_chord_tone_pays_the_weak_diss_never_attack() -> None:
    """A3b.3 MUST REJECT: `attack` charged on a co-run NON-CHORD tone (its in-and-out by step is `sits`'); its
    dissonance against a struck note left free, treated or not (Eb_23 b20/b22: 10 of 18 common attacks dissonant)."""
    base, midi = _attack_cost(profile=_CORUN, struck=None, chord=False)
    for treated in (False, True):
        assert _attack_cost(profile=_CORUN, struck=midi + 11, chord=False, treated=treated)[0] - base == W["diss"]
    assert _attack_cost(profile=_CORUN, struck=midi + 16, chord=False)[0] == base, "a consonance pays nothing"


def check_a_runner_passing_note_spares_the_corun_attack() -> None:
    """A3b.3 MUST REJECT: `attack` charged where the runner treats its struck note (its own passing note)."""
    base, midi = _attack_cost(profile=_CORUN, struck=None)
    assert _attack_cost(profile=_CORUN, struck=midi + 11, treated=True)[0] == base


def check_an_outline_spares_the_chords_own_dissonance() -> None:
    """A3b.3 MUST REJECT: an OUTLINE charged for a seventh between two chord tones (860's arpeggio); the outline spared
    a struck NON-chord tone; a line spared the chordal one."""
    outline = replace(_CORUN, chordal_free=True)
    base, midi = _attack_cost(profile=outline, struck=None)
    assert _attack_cost(profile=outline, struck=midi + 10, struck_chord=True)[0] == base
    assert _attack_cost(profile=outline, struck=midi + 10)[0] - base == W["attack"]
    assert _attack_cost(profile=_CORUN, struck=midi + 10, struck_chord=True)[0] - base == W["attack"]


def check_the_turn_rule_per_family() -> None:
    """A3b.3 MUST REJECT: a co-run LINE charged for a reversal by step (Bach's 821: 22 of 23 reversals by step); its
    reversal by leap left free; an OUTLINE charged for any reversal; the peer spared one."""
    from planner.spun_line_profile import TURN_FREE, TURN_LEAP
    from planner.spun_line_tiers import reversal
    line, outline = replace(_CORUN, turn=TURN_LEAP), replace(_CORUN, turn=TURN_FREE)
    assert reversal(direction=1, move=-1, steps=1, profile=line) == 0
    assert reversal(direction=1, move=-1, steps=3, profile=line) == W["persist"]
    assert reversal(direction=-2, move=1, steps=4, profile=outline) == 0
    assert reversal(direction=1, move=-1, steps=1, profile=_PEER) == W["persist"]
    assert reversal(direction=1, move=1, steps=4, profile=_PEER) == 0, "no reversal, no charge"


def check_the_class_prices_an_oblique_beat_octave_on_the_beat_grid_only() -> None:
    """C3 S17 (prelude 14 b3): E5/E3 -> E4/E3, one voice held, is W4's beat octave; the metric class alone misses it."""
    from planner.spun_line_memo import class_member
    assert class_member(a1=76, b1=52, a2=64, b2=52, on_beat=True)
    assert not class_member(a1=76, b1=52, a2=64, b2=52, on_beat=False)
    assert not class_member(a1=76, b1=52, a2=76, b2=52, on_beat=True), "a held octave is no member"


def check_a_tritone_entry_is_priced_for_the_peer() -> None:
    """M1w.1 (the hand-over join): a span's first note a tritone from its part's last note pays `tritone`; a wide entry
    pays the leap cost as a hand-over (beyond an eleventh); no part note before the span, nothing."""
    from planner.spun_line_moves import entry_charge
    assert entry_charge(lead_in=71, midi=65, profile=_PEER) == W["tritone"]
    assert entry_charge(lead_in=71, midi=65, profile=_BASS) == 0
    assert entry_charge(lead_in=60, midi=71, profile=_PEER) == 0, "a seventh at a hand-over is no leap"
    assert entry_charge(lead_in=48, midi=71, profile=_PEER) == LEAP[13]
    assert entry_charge(lead_in=None, midi=65, profile=_PEER) == 0
    assert entry_charge(lead_in=67, midi=65, profile=_PEER) == 0


def check_one_leap_cost_graded_by_bachs_sizes() -> None:
    """His answer 7: ONE leap cost. A move beyond its family's cap (the peer a sixth, a wide family an octave; a hand-over an
    eleventh) pays Bach's graded price for its size, rising with it; nothing at or under the cap."""
    from planner.spun_line_tiers import leap_cost
    assert leap_cost(steps=5, profile=_PEER, hand_over=False) == 0
    assert [leap_cost(steps=s, profile=_PEER, hand_over=False) for s in (6, 7, 8, 9)] == list(LEAP[6:10])
    assert LEAP[6] < LEAP[7] < LEAP[8] < LEAP[9] <= UNIT, "a wider leap is rarer in Bach, so dearer"
    assert leap_cost(steps=7, profile=_BASS, hand_over=False) == 0 and leap_cost(steps=8, profile=_BASS,
                                                                                  hand_over=False) == LEAP[8]
    assert leap_cost(steps=10, profile=_PEER, hand_over=True) == 0
    assert leap_cost(steps=11, profile=_PEER, hand_over=True) == LEAP[11]
    assert leap_cost(steps=40, profile=_PEER, hand_over=False) == LEAP[-1] == UNIT


def check_two_octaves_carried_cost_more_than_one_turned_back() -> None:
    """B_006 bar 28: C#3-C#2-C#3-C#4 pays three octave leaps; C#3-C#2-C#3-E3 two and a step (no separate carry term)."""
    from planner.spun_line_tiers import leap_cost
    octave = leap_cost(steps=7, profile=_PEER, hand_over=False)
    assert octave == LEAP[7] > 0
    assert 3 * octave > 2 * octave + leap_cost(steps=1, profile=_PEER, hand_over=False)


def check_the_leap_table_refuses_a_rates_file_without_sizes(tmp_path) -> None:
    import yaml
    path = tmp_path / "rates.yaml"
    path.write_text(yaml.safe_dump({"schema": "spun_cost_rates/1", "unit": {"rate": 0.004}, "terms": {}}),
                    encoding="utf-8")
    with pytest.raises(AssertionError, match="leap.survival"):
        leap_weights(path=path)


def check_the_lead_in_is_the_parts_last_note_before_the_span() -> None:
    from fractions import Fraction
    from planner.spun_line_ahead import lead_in
    sounded = {1: {(3, 0): ((Fraction(2), Fraction(1, 4), 60, 1), (Fraction(9, 4), Fraction(1, 4), 62, 2)), (5, 0): ((Fraction(4), Fraction(1), 70, 1),)}}
    assert lead_in(sounded=sounded, part=1, bar=5) == 62
    assert lead_in(sounded=sounded, part=1, bar=3) is None
    assert lead_in(sounded=sounded, part=0, bar=5) is None




def _sounded(notes: dict[int, tuple[int, ...]]) -> dict:
    """Part 1's planned notes by bar: each bar's MIDI pitches as quarter notes."""
    return {1: {(bar, 0): tuple((Fraction(bar - 1) + Fraction(k, 4), Fraction(1, 4), m, 1) for k, m in enumerate(ms))
                for bar, ms in notes.items()}}


def check_the_rock_seed_prices_a_see_saw_straddling_the_span_seam() -> None:
    """Must-reject: D3-A3-D3 before the seam and A3 as the span's first note is one see-saw; a fresh rock misses it."""
    seed = rock_seed(sounded=_sounded({3: (50, 57, 50)}), part=1, bar=4)
    assert rock_step(rock=seed, midi=57, model_saw=False, model_pivot=False)[0] == W["seesaw"]
    assert rock_step(rock=ROCK_START, midi=57, model_saw=False, model_pivot=False)[0] == 0


def check_the_rock_seed_reads_the_last_four_notes_across_sparse_bars() -> None:
    """Two notes in bar 1, one in bar 3: the seed reads all three, whatever bar they fall in; another part never."""
    sounded = _sounded({1: (50, 57), 3: (50,)})
    seed = rock_seed(sounded=sounded, part=1, bar=5)
    assert rock_step(rock=seed, midi=57, model_saw=False, model_pivot=False)[0] == W["seesaw"]
    assert rock_seed(sounded=sounded, part=0, bar=5) == ROCK_START
    assert rock_seed(sounded=sounded, part=1, bar=1) == ROCK_START
