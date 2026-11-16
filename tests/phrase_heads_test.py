"""Several heads per piece, H1 (scarlatti_phrase_design.md S11): the head reading (analysis.phrase_heads), the owners'
draw (planner.phrase_head_owners), each span's head (composition_model.periodic_heads) and a head stated in the compass
(surface.melody_fill._head_in_compass)."""
from dataclasses import replace
from fractions import Fraction

import pytest

from analysis.pattern.pattern_points import LOWER, UPPER, Onset
from analysis.phrase_heads import Head, head_of, head_table, relation, strongest
from analysis.phrase_returns import Phrase as ExpertPhrase
from common.testing.dto_builders import a_figuration_spec, a_pair, a_variant, a_zones
from composition_model.periodic_heads import headed_arches, kopfmotiv, owner_heads
from planner.binary_phrases import Phrase, PhraseClose, PhrasePlan
from planner.binary_phrases_load import load_binary_phrases
from planner.phrase_head_owners import draw_heads
from register.melody_skeleton import MelodyFrame
from theory.head_shape import unison_share
from register.skeleton import key_pos_midi
from surface.melody_fill import _head_in_compass
from theory.gestures_seed_build import GestureSeed


def _onset(*, staff: int, tick: int, level: int) -> Onset:
    return Onset(staff=staff, tick=tick, bar=1 + tick // 360, beat=Fraction(1), pitches=(60 + level,),
                 releases=(tick + 60,), line=60 + level, level=level, chromatic=False)


def _head(intervals: tuple[int, ...], rhythm: tuple[int, ...] = (1, 1, 1)) -> Head:
    return Head(intervals=intervals, rhythm=tuple(Fraction(r) for r in rhythm))


# --- the reading -----------------------------------------------------------------------------------------------------

def check_a_head_is_its_first_upper_notes_intervals_and_rhythm() -> None:
    """The lower staff is ignored; the rhythm is scaled by the shortest IOI; k notes need k + 1 onsets."""
    found = tuple(sorted([_onset(staff=UPPER, tick=t, level=lv) for t, lv in ((0, 0), (60, 2), (90, 1), (120, 3),
                                                                             (240, 0))]
                         + [_onset(staff=LOWER, tick=30, level=-7)], key=lambda o: o.tick))
    phrase = ExpertPhrase(start=0, end=240, bar0=1, bar1=1)
    assert head_of(phrase=phrase, found=found, k=3) == Head(intervals=(2, -1), rhythm=(Fraction(2), Fraction(1),
                                                                                       Fraction(1)))
    assert head_of(phrase=phrase, found=found, k=5) is None


@pytest.mark.parametrize("head, earlier, expected", [
    (_head((1, 1, -1)), _head((1, 1, -1)), "same"),
    (_head((1, 1, -1), (2, 1, 1)), _head((1, 1, -1)), "intervals"),
    (_head((-1, -1, 1)), _head((1, 1, -1), (2, 1, 1)), "inverted"),
    (_head((2, -1, 3)), _head((1, 1, -1)), "rhythm"),
    (_head((2, 1, -3), (2, 1, 1)), _head((1, 1, -1)), "contour"),
    (_head((-2, 0, 3), (2, 1, 1)), _head((1, 1, -1)), "new"),
])
def check_each_relation_is_read(head: Head, earlier: Head, expected: str) -> None:
    assert relation(head=head, earlier=earlier) == expected


def check_the_strongest_relation_wins_and_nothing_earlier_is_new() -> None:
    assert strongest(head=_head((1, 1, -1)), earlier=[_head((2, -1, 3)), _head((1, 1, -1))]) == "same"
    assert strongest(head=_head((1, 1, -1)), earlier=[]) == "new"


def check_the_table_counts_new_phrases_reusing_a_head() -> None:
    """Only NEW phrases count; a reuse of the first phrase's head is counted twice over (reuse and reuse_first);
    the reach and repetition bounds read every head."""
    a, b = _head((1, 1, -1)), _head((7, -1, -1))
    table = head_table([(["first", "new", "new", "return"], [a, a, b, b])])["heads"]
    assert (table["new"], table["reuse"], table["reuse_first"]) == (2, 1, 1)
    assert table["reach_up"] == 7 and table["reach_down"] == 0


def check_unison_share() -> None:
    assert unison_share((0, 2, 0, 2)) == 0.5 and unison_share((1, -1)) == 0.0
    with pytest.raises(AssertionError, match="two notes or more"):
        unison_share(())


# --- the owners ------------------------------------------------------------------------------------------------------

def _plan(*sources: int | None) -> PhrasePlan:
    return PhrasePlan(phrases=tuple(Phrase(first=1 + 5 * i, last=3 + 5 * i, close=PhraseClose(bar=4 + 5 * i, kind="PAC"),
                                           source=s) for i, s in enumerate(sources)))


def _with_heads(**counts: int):
    table = load_binary_phrases(slice_name="scarlatti_binary")
    return replace(table, heads=replace(table.heads, **counts))


def check_a_return_sings_its_source_s_head_and_the_first_its_own() -> None:
    table = _with_heads(reuse=0, reuse_first=0)
    assert draw_heads(plan=_plan(None, None, 0, 1, None, 3), table=table, seed=5) == (0, 1, 0, 1, 4, 1)


def check_with_no_measured_reuse_every_new_phrase_owns_its_head() -> None:
    """MUST REJECT one head per piece (the caged line): a table measuring no reuse gives each new phrase its own."""
    table = _with_heads(reuse=0, reuse_first=0)
    for seed in range(1, 30):
        assert draw_heads(plan=_plan(None, None, None, None), table=table, seed=seed) == (0, 1, 2, 3)


def check_with_every_new_phrase_reusing_no_phrase_owns_a_fresh_head() -> None:
    table = _with_heads(new=10, reuse=10, reuse_first=10)
    assert draw_heads(plan=_plan(None, None, None, None), table=table, seed=3) == (0, 0, 0, 0)


def check_the_mined_reuse_rate_is_drawn() -> None:
    """Over many seeds the share of new phrases reusing an earlier head is near the table's (552 new, 75 reuse)."""
    table = load_binary_phrases(slice_name="scarlatti_binary")
    plan = _plan(*([None] * 12))
    reused = sum(o != i for seed in range(400) for i, o in enumerate(draw_heads(plan=plan, table=table, seed=seed))
                 if i > 0)
    assert 0.09 < reused / (400 * 11) < 0.19, reused / (400 * 11)


# --- each span's head ------------------------------------------------------------------------------------------------

def check_the_kopfmotiv_is_the_subject_s_opening_intervals() -> None:
    pair = a_pair(subject_pitch_levels=[0, 4, 3, 0], zones=a_zones(kopfmotiv_end=3))
    assert kopfmotiv(pair)[0] == (4, -1)


def check_each_span_takes_its_phrase_owner_s_head() -> None:
    plan = _plan(None, None, 0)
    figs = [a_figuration_spec(start_bar=p.first, bars=p.last - p.first + 1) for p in plan.phrases]
    arches = {f.start_bar: a_variant(head_name="kopfmotiv", head_intervals=(9,)) for f in figs}
    heads = {0: ((1, 1), (Fraction(1, 16),) * 3), 1: ((-2, 1), (Fraction(1, 16),) * 3)}
    out = headed_arches(figurations=figs, arches=arches, plan=plan, owners=(0, 1, 0), heads=heads)
    assert [out[f.start_bar].head_intervals for f in figs] == [(1, 1), (-2, 1), (1, 1)]


def check_a_span_across_two_phrases_is_refused() -> None:
    plan = _plan(None, None)
    figs = [a_figuration_spec(start_bar=2, bars=6)]
    with pytest.raises(AssertionError, match="lies in 0 phrases"):
        headed_arches(figurations=figs, arches={2: a_variant()}, plan=plan, owners=(0, 1), heads={})


def check_the_piece_s_own_head_is_kept_when_it_lies_within_the_bounds() -> None:
    pair = a_pair(subject_pitch_levels=[0, 1, 2, 0], zones=a_zones(kopfmotiv_end=3))
    heads = owner_heads(brief=None, pair=pair, owners=(0, 0), reach_up=7, reach_down=7, unison=0.667)  # type: ignore[arg-type]
    assert heads == {0: ((1, 1), tuple(pair.subject_durations[:3]))}


# --- a head stated in the compass ------------------------------------------------------------------------------------

def _frame(*, base: int, high: int) -> MelodyFrame:
    return MelodyFrame(start_bar=1, bar_length=Fraction(3, 8), metre=(3, 8), local_keys=("C",), mel_base=(base,),
                       bass_base=(base - 14,), mel_low=48, mel_high=high, mel_highs=(high,))


_PM = key_pos_midi(key="C")
_C4: int = next(p for p in range(0, 80) if _PM(p) == 60)
_ONSETS: list[Fraction] = [Fraction(0), Fraction(1, 16)]
_THIRD = GestureSeed(name="third", intervals=(2,), durations=(Fraction(1, 16),) * 2)


def check_a_head_that_fits_is_stated_from_its_goal() -> None:
    frame = _frame(base=_C4, high=89)
    assert _head_in_compass(head=_THIRD, anchor_pos=_C4 + 7, onsets=_ONSETS, walk_to=72, base_pos=_C4,
                            pos_midi=_PM, frame=frame) == [_C4 + 7, _C4 + 9]


def check_a_head_climbing_out_is_stated_from_the_nearest_chord_tone_that_keeps_it_in() -> None:
    """MUST REJECT the head sung over the compass (#528: MIDI 91-93): from C5 the third reaches E5 76 over a ceiling of
    D5 74; E5 (nearer) would reach G5, so it is stated from G4 to B4."""
    frame = _frame(base=_C4, high=74)
    positions = _head_in_compass(head=_THIRD, anchor_pos=_C4 + 7, onsets=_ONSETS, walk_to=72, base_pos=_C4,
                                 pos_midi=_PM, frame=frame)
    assert positions == [_C4 + 4, _C4 + 6]
    assert all(_PM(p) <= 74 for p in positions)
