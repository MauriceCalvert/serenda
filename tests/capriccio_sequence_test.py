"""The sequence body (docs/Tier3_Design/toccata.md S6q.2): its witness rows (planner.sequence_witnesses), the path and
the layouts (planner.sequence_path), a link's key and slots (planner.sequence_keys), a note's pitch, the chain and the
folds (planner.sequence_pitch), a link's lines and join (planner.sequence_lines), and the plan on the real formation
(planner.sequence_plan). Each rule ships the input it must refuse."""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.constants import VALID_DURATIONS
from common.domain_sequence import SequenceModel, SequenceRow
from common.section_parts import section_parts
from common.testing.scoring_builders import a_consort_scoring
from planner.opening_witnesses import opening_witnesses_path
from planner.sequence_draw import draw_sequence
from planner.sequence_keys import author_links, link_key, link_keys, link_slots
from planner.sequence_lines import joined, link_line
from planner.sequence_path import layout_groups, link_degrees, link_layouts
from planner.sequence_pitch import fold, link_offsets, octave_shift, pitch
from planner.sequence_plan import figure_part, model_parts, plan_sequence_body
from planner.sequence_witnesses import load_sequence_witnesses
from common.testing.dto_builders import a_slot
from common.domain import HarmonicGrid, ResolvedBrief
from common.domain_woven_idioms import WovenIdioms

_REAL: str = "toccata/seq.yaml"
_BAR: Fraction = Fraction(1)
_CONSORT: str = "harpsichord4_hands"


def _row() -> SequenceRow:
    w = load_sequence_witnesses(opening_witnesses_path(named=_REAL, source="test"))
    return next(r for r in w.sequence if r.metre == (4, 4))


def _write(tmp_path: Path, mutate) -> Path:
    doc = yaml.safe_load(opening_witnesses_path(named=_REAL, source="test").read_text(encoding="utf-8"))
    mutate(doc)
    path = tmp_path / "seq.yaml"
    path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    return path


def check_the_mined_row_is_910_2_in_4_4_with_both_layouts() -> None:
    row = _row()
    assert row.work == "BWV 910/2" and row.key == "F#m" and row.bars == (61, 81)
    assert [g for g, _n in row.groups] == ["plain", "exchanged", "plain"] and len(row.steps) == 20
    assert len(row.models["plain"].lines) == 4 and len(row.models["exchanged"].lines) == 3
    assert row.models["plain"].figure == 0 and row.models["exchanged"].figure == 2    # the top, then the bass
    assert row.models["plain"].join == 2 and row.models["exchanged"].join == 2


def check_a_raise_off_the_melodic_minor_degrees_is_refused(tmp_path: Path) -> None:
    def mutate(doc) -> None:
        doc["sequence"][0]["models"]["plain"]["lines"][0]["notes"][0] = [[31, 1]]   # degree 4 raised: no such raise
    with pytest.raises(AssertionError, match="sixth or seventh"):
        load_sequence_witnesses(_write(tmp_path, mutate))


def check_a_group_without_a_model_is_refused(tmp_path: Path) -> None:
    def mutate(doc) -> None:
        del doc["sequence"][0]["models"]["exchanged"]
    with pytest.raises(AssertionError, match="every group's layout has a model"):
        load_sequence_witnesses(_write(tmp_path, mutate))


def check_a_value_running_into_the_next_attack_is_refused(tmp_path: Path) -> None:
    def mutate(doc) -> None:
        doc["sequence"][0]["models"]["plain"]["lines"][0]["values"][0] = "1/2"   # the head held into the figure
    with pytest.raises(AssertionError, match="runs into the next attack"):
        load_sequence_witnesses(_write(tmp_path, mutate))


def check_an_onset_off_the_grid_is_refused(tmp_path: Path) -> None:
    def mutate(doc) -> None:
        doc["sequence"][0]["models"]["plain"]["lines"][1]["onsets"][1] = "1/3"
    with pytest.raises(AssertionError, match="grid"):
        load_sequence_witnesses(_write(tmp_path, mutate))


def check_the_draw_takes_only_the_piece_metre() -> None:
    assert draw_sequence(named=_REAL, genre="g", metre=(4, 4), seed=7).work == "BWV 910/2"
    with pytest.raises(AssertionError, match="no sequence row in 6/8"):
        draw_sequence(named=_REAL, genre="g", metre=(6, 8), seed=7)


def check_the_path_starts_and_ends_home_and_takes_the_steps_whole() -> None:
    """Home first (the opening's half close resolves into it), the row's steps in order, the tonic last."""
    row = _row()
    degrees = link_degrees(row, links=6, home="Dm")
    assert degrees[0] == 1 and degrees[-1] == 1 and len(degrees) == 6
    assert degrees[1:5] == (7, 5, 6, 7)                 # -1 -2 +1 +1 from the tonic
    with pytest.raises(AssertionError, match="cannot carry"):
        link_degrees(row, links=len(row.steps) + 3, home="Dm")


def check_a_major_home_skips_its_diminished_degree() -> None:
    """C major's seventh degree is no key: a step landing there goes one degree further the same way."""
    row = _row()
    major = link_degrees(row, links=4, home="C")
    assert major[1] == 6, major                          # -1 from the tonic lands on vii, skipped to vi
    minor = link_degrees(row, links=4, home="Am")
    assert minor[1] == 7                                 # A minor's VII (G major) is a key


def check_the_layouts_keep_the_first_and_last_groups() -> None:
    row = _row()
    assert layout_groups(link_layouts(row, links=16)) == (("plain", 6), ("exchanged", 8), ("plain", 2))
    assert set(link_layouts(row, links=8)) == {"plain"}


def check_a_link_key_follows_the_degree_mode_and_the_home_side() -> None:
    assert [link_key(home="F#m", degree=d) for d in (1, 2, 3, 5, 6, 7)] == ["F#m", "G#m", "A", "C#m", "D", "E"]
    assert link_key(home="Bbm", degree=2) == "Cm" and link_key(home="Eb", degree=2) == "Fm"
    assert link_key(home="C", degree=5) == "G"


def check_a_link_bar_is_v7_then_the_tonic_with_the_leading_tone_raised() -> None:
    v7, tonic = link_slots(start=Fraction(0), bar=_BAR, key="Dm")
    assert (v7.root_pc, v7.chord_pcs, v7.raised_natural_pcs, v7.function) == (9, frozenset({9, 1, 4, 7}),
                                                                             frozenset({0}), "D")
    assert (tonic.root_pc, tonic.chord_pcs, tonic.numeral, tonic.start) == (2, frozenset({2, 5, 9}), "i", _BAR / 2)
    major, _t = link_slots(start=Fraction(0), bar=_BAR, key="C")
    assert major.raised_natural_pcs == frozenset()


def check_authoring_replaces_only_the_link_bars() -> None:
    grid = HarmonicGrid(slots=(a_slot(start=Fraction(0), end=_BAR), a_slot(start=_BAR, end=2 * _BAR),
                               a_slot(start=2 * _BAR, end=3 * _BAR)))
    out = author_links(grid=grid, start_bar=2, keys=("Dm",), bar=_BAR)
    assert [s.local_key for s in out.slots] == ["C", "Dm", "Dm", "C"] and len(out.slots) == 4


def check_a_raise_sounds_in_minor_only_and_the_chain_moves_by_the_signed_step() -> None:
    assert pitch((20, 1), key="Am") - pitch((20, 0), key="Am") == 1 and pitch((20, 1), key="C") == pitch((20, 0), key="C")
    # C to A minor: a step DOWN a third moves the chain down three semitones, never up a sixth.
    assert link_offsets(keys=("C", "Am"), signs=(-1,)) == (0, -12)
    assert link_offsets(keys=("C", "Am"), signs=(1,)) == (0, 0)
    assert link_offsets(keys=("C", "G"), signs=(0,)) == (0, -12)        # the nearer way, down on a tie


def check_the_register_shift_and_the_fold_keep_a_line_inside_its_hand() -> None:
    assert octave_shift(pitches={0: [90, 92, 95]}, ranges={0: (53, 89)}) == -12
    assert fold([50, 52], rng=(53, 89)) == [62, 64] and fold([50, 90], rng=(53, 89)) is None


def check_a_link_line_sounds_the_witness_values_and_the_join_lands_on_the_next_figure() -> None:
    """The head a quarter then the 16ths (Bach's written values); the join two 32nds into the next figure's first."""
    row = _row()
    model: SequenceModel = row.models["plain"]
    top = link_line(model=model, index=model.figure, key="Dm", shift=0, start=Fraction(0))
    assert all(d in VALID_DURATIONS for _o, d, _m in top) and top[0][1] == Fraction(1, 4)
    assert all(d == Fraction(1, 16) for _o, d, _m in top[1:])
    alto = link_line(model=model, index=1, key="Dm", shift=0, start=Fraction(0))
    assert alto[-1][1] == Fraction(1, 4)                                # the inner part ends on a quarter, not a half
    out = joined(top, next_first=60, end=_BAR)
    assert [(o, d, m) for o, d, m in out[-2:]] == [(Fraction(15, 16), Fraction(1, 32), 60),
                                                   (Fraction(31, 32), Fraction(1, 32), 59)]
    assert out[-3][0] + out[-3][1] <= Fraction(15, 16)


def check_the_plan_on_the_four_hand_harpsichord_chains_every_link() -> None:
    scoring = a_consort_scoring(consort=_CONSORT)
    roles = section_parts(scoring=scoring)
    brief = ResolvedBrief.__new__(ResolvedBrief)
    object.__setattr__(brief, "metre", (4, 4))
    object.__setattr__(brief, "home_key", "Dm")
    object.__setattr__(brief, "seed", 1)
    object.__setattr__(brief, "woven_idioms", WovenIdioms())   # no restatement slice: S6q's links, unvaried
    row = _row()
    plan = plan_sequence_body(row=row, links=12, start_bar=9, roles=roles, brief=brief, scoring=scoring)
    assert plan.keys == link_keys(row=row, links=12, home="Dm") and plan.keys[0] == plan.keys[-1] == "Dm"
    # A three-line model fills from the top: the foundation rests, the exchanged figure rides the last inner part.
    assert model_parts(row.models["exchanged"], roles=roles) == (roles.lead,) + roles.inner
    assert figure_part(row.models["exchanged"], roles=roles) == roles.inner[-1]
    assert figure_part(row.models["plain"], roles=roles) == roles.lead
    for part, line in plan.lines.items():
        lo, hi = scoring.assignments[part].sounding_low, scoring.assignments[part].sounding_high
        assert all(lo <= m <= hi for _o, _d, m in line), f"part {part} leaves its hand"
    bars = {int(o // _BAR) + 1 for line in plan.lines.values() for o, _d, _m in line}
    assert bars == set(range(9, 21))
    exchanged = [i for i, lay in enumerate(plan.layouts) if lay == "exchanged"]
    lo, hi = (9 + exchanged[0] - 1) * _BAR, (9 + exchanged[-1]) * _BAR
    assert not [n for n in plan.lines[roles.foundation] if lo <= n[0] < hi], "the bass rests through the exchange"
