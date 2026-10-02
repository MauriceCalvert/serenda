"""The solve's tiers (stage M1w, design C3 S2, S2.2, S17; `planner.spun_line_tiers`).

Must-rejects: an upper second-voice candidate above the planned apex; an apex filter that empties an onset answered by
the unfiltered set instead of a refusal; a summed ordinal where one dissonant attack equals two perfect ones; a tier
that carries into the next digit; a melodic tritone into a change onset left unpriced (today's peer rule, S17);
one pitch class carried a second octave by two same-way octave moves left unpriced (B_006 bar 28); a bass see-saw
or pivot left unpriced, an octave alternation priced, a model's own rocking priced, the peer rocking (design C S3).
"""
from fractions import Fraction
from dataclasses import replace
from types import SimpleNamespace

import pytest

from planner.spun_line_ahead import rock_seed
from planner.spun_line_bass import BASS_PROFILE as _BASS
from planner.spun_line_peer import peer_profile
from planner.spun_line_facts import LEVEL_BEAT, LEVEL_SKELETON, ROW_CHANGE, ROW_STRONG
from planner.spun_line_gates import capped_candidates, role_rank
from planner.spun_line_rock import ROCK_START, drawn_rocks, rock_step
from planner.spun_line_tiers import (
    OCTAVE_MOVE, TIER_BASE, TIERS, W, assert_encodable, free_cost, move_cost, octave_move,
)
from tests.spun_window_fixture import a_spun_window, an_onset

# The solved peer's profile (its frame is read only by its pin and binder, which these tests never call).
_PEER = peer_profile(frame=None)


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


def check_the_peer_carries_no_rock() -> None:
    assert rock_step(rock=(), midi=57, model_saw=False, model_pivot=False) == (0, ())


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


def check_the_apex_cap_removes_every_candidate_above_the_planned_apex() -> None:
    onset = _upper_onset()
    kept = capped_candidates(onset, frame=_Frame(apex=76))
    assert kept and all(onset.window.seat.pos_midi(p) <= 76 for p in kept)


def check_the_apex_cap_leaves_a_lower_second_voice_alone() -> None:
    window = a_spun_window(runner_above=True)
    onset = an_onset(window=window, fig_midi=72)
    from realizer.spun_peer_rank import peer_candidates
    assert capped_candidates(onset, frame=_Frame(apex=0)) == list(peer_candidates(onset))


def check_an_emptied_onset_refuses_never_the_unfiltered_set() -> None:
    with pytest.raises(AssertionError, match="L030"):
        capped_candidates(_upper_onset(), frame=_Frame(apex=10))


def check_a_voice_with_no_planned_apex_refuses() -> None:
    with pytest.raises(AssertionError, match="no planned apex"):
        capped_candidates(_upper_onset(), frame=_Frame(apex=76, voices=(0,)))


def check_one_dissonant_attack_outranks_any_count_of_perfect_ones() -> None:
    assert W["diss"] > 1000 * W["perf"]
    assert TIERS.index("diss") < TIERS.index("perf")


def check_the_encoding_refuses_a_span_that_could_carry_a_digit() -> None:
    assert_encodable(onsets=200)
    with pytest.raises(AssertionError, match="carry"):
        assert_encodable(onsets=TIER_BASE)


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
    assert TIERS.index("sits") < TIERS.index("attack") < TIERS.index("contour")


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
    pays `tier` (M1w.3: past the octave, `compound` too); no part note before the span, nothing."""
    from planner.spun_line_moves import entry_charge
    assert entry_charge(lead_in=71, midi=65, profile=_PEER) == W["tritone"]
    assert entry_charge(lead_in=71, midi=65, profile=_BASS) == 0
    assert entry_charge(lead_in=60, midi=71, profile=_PEER) == W["tier"]
    assert entry_charge(lead_in=None, midi=65, profile=_PEER) == 0
    assert entry_charge(lead_in=67, midi=65, profile=_PEER) == 0


def check_a_compound_leap_is_priced_for_the_peer_above_sits() -> None:
    """M1w.3: the peer's line move beyond an octave pays `compound` (ranked under `class`, over `sits` and `repeat`)
    as well as `tier`; an octave is no compound leap; a hand-over (a span's entry, a carrier-swap close) pays
    `compound` only beyond an eleventh; the bass pays `tier` only, past its octave cap."""
    from planner.spun_line_moves import entry_charge
    from planner.spun_line_tiers import leap_cost
    assert TIERS.index("class") < TIERS.index("compound") < TIERS.index("sits") < TIERS.index("repeat")
    assert leap_cost(steps=8, profile=_PEER, hand_over=False) == W["tier"] + W["compound"]
    assert leap_cost(steps=10, profile=_PEER, hand_over=True) == W["tier"]
    assert leap_cost(steps=11, profile=_PEER, hand_over=True) == W["tier"] + W["compound"]
    assert leap_cost(steps=7, profile=_PEER, hand_over=False) == W["tier"]
    assert leap_cost(steps=5, profile=_PEER, hand_over=False) == 0
    assert leap_cost(steps=8, profile=_BASS, hand_over=False) == W["tier"]
    assert leap_cost(steps=7, profile=_BASS, hand_over=False) == 0
    assert entry_charge(lead_in=60, midi=77, profile=_PEER) == W["tier"]
    assert entry_charge(lead_in=60, midi=84, profile=_PEER) == W["tier"] + W["compound"]


def check_the_lead_in_is_the_parts_last_note_before_the_span() -> None:
    from fractions import Fraction
    from planner.spun_line_ahead import lead_in
    sounded = {1: {(3, 0): ((Fraction(2), Fraction(1, 4), 60, 1), (Fraction(9, 4), Fraction(1, 4), 62, 2)), (5, 0): ((Fraction(4), Fraction(1), 70, 1),)}}
    assert lead_in(sounded=sounded, part=1, bar=5) == 62
    assert lead_in(sounded=sounded, part=1, bar=3) is None
    assert lead_in(sounded=sounded, part=0, bar=5) is None


def check_one_pitch_class_carried_a_second_octave_pays_compound_for_the_peer_only() -> None:
    """B_006 bar 28: C#3-C#2-C#3-C#4. Bach's one-pitch-class octave bars turn back (12 of 12), so the third move -- a
    second octave the same way -- pays `compound`; the turn back, a plain move and the bass family never do."""
    _, down = octave_move(direction=0, prev_midi=49, midi=37, carry=True)
    assert down == -OCTAVE_MOVE
    back, up = octave_move(direction=down, prev_midi=37, midi=49, carry=True)
    assert (back, up) == (0, OCTAVE_MOVE)
    carried, _ = octave_move(direction=up, prev_midi=49, midi=61, carry=True)
    assert carried == W["compound"]
    assert octave_move(direction=up, prev_midi=49, midi=61, carry=False)[0] == 0, "the bass family keeps its octave leaps"
    assert octave_move(direction=1, prev_midi=49, midi=61, carry=True) == (0, OCTAVE_MOVE), "after a plain rise"
    assert octave_move(direction=OCTAVE_MOVE, prev_midi=49, midi=52, carry=True) == (0, 1), "a plain move"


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
