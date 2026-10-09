"""The capriccio subject composer and its variation operator (src/paired_ideas; docs/Tier3_Design/toccata/
toccata_subject.md). Every fixture that must be REFUSED is here beside the ones that must pass (E007)."""
from __future__ import annotations

import random
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from paired_ideas.paired_compose import compose_paired_subject
from paired_ideas.paired_cs import cell_templates
from paired_ideas.paired_head import binary, head_templates, join_of, joins_of
from paired_ideas import paired_rules, paired_slices
from paired_ideas.paired_idea import Idea, degree_at, legal, size_class
from paired_ideas.paired_rules import RULES_PATH, load_rules
from paired_ideas.paired_slices import slice_folders, slice_path
from paired_ideas.paired_vary import vary

_RULES = load_rules()
_CM: str = "Cm"
_COMMON: tuple[int, int] = (4, 4)
_E, _S = Fraction(1, 8), Fraction(1, 16)
# A test line, not a Bach one: eighths and a 16th pair, steps and thirds, eight notes (the legality's six-note floor).
_IDEA = Idea(levels=(0, -2, -1, 0, 1, -1, 0, -2), values=(_E, _E, _S, _S, _E, _E, _E, _E))


# --- the rules ----------------------------------------------------------------------------------------------------

def check_the_mined_rules_load() -> None:
    assert _RULES.heads and _RULES.cells and _RULES.variation.steps_kept[1] > 0


def _broken(tmp_path: Path, edit) -> Path:
    doc: dict = yaml.safe_load(RULES_PATH.read_text(encoding="utf-8"))
    edit(doc)
    path: Path = tmp_path / "fugue_ideas.yaml"
    path.write_text(yaml.safe_dump(doc), encoding="utf-8")
    return path


def check_rules_refuse_a_head_whose_values_and_intervals_disagree(tmp_path: Path) -> None:
    path = _broken(tmp_path, lambda d: next(iter(d["heads"].values()))["intervals"].pop())
    with pytest.raises(AssertionError, match="values and intervals disagree"):
        load_rules(path)


def check_rules_refuse_a_negative_variation_count(tmp_path: Path) -> None:
    path = _broken(tmp_path, lambda d: d["variation"].__setitem__("steps_kept", [-1, 10]))
    with pytest.raises(AssertionError, match="steps_kept"):
        load_rules(path)


def check_rules_refuse_another_schema(tmp_path: Path) -> None:
    path = _broken(tmp_path, lambda d: d.__setitem__("schema", "witnesses"))
    with pytest.raises(AssertionError, match="not a toccata_fugue_ideas file"):
        load_rules(path)


# --- the slices a brief may name (`restatement_variation`) --------------------------------------------------------

def check_a_slice_is_found_by_the_name_its_mined_file_gives() -> None:
    """The committed ideas file is found by its own `slice:`; a name no mined file gives is REFUSED, naming those
    there are."""
    name: str = yaml.safe_load(RULES_PATH.read_text(encoding="utf-8"))["slice"]
    assert slice_path(name) == RULES_PATH
    with pytest.raises(AssertionError, match="names no mined slice; one of"):
        slice_path(name + "_unmined")


@pytest.fixture(name="uncached")
def _uncached():
    """The slice roster read afresh, and read afresh again after: a check that points it elsewhere leaves no trace."""
    slice_folders.cache_clear()
    yield
    slice_folders.cache_clear()


def check_two_folders_naming_one_slice_are_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                                  uncached: None) -> None:
    """REJECT: two mined folders whose ideas files give one slice name -- a brief's name would read either."""
    for folder in ("a", "b"):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / paired_rules.RULES_FILE).write_text("slice: twice\n", encoding="utf-8")
    monkeypatch.setattr(paired_slices, "_MINED", tmp_path)
    with pytest.raises(AssertionError, match="both name the slice 'twice'"):
        slice_folders()


# --- the shared pieces --------------------------------------------------------------------------------------------

def check_size_classes() -> None:
    assert [size_class(s) for s in range(8)] == ["R", "S", "3", "5", "5", "W", "W", "W"]
    with pytest.raises(AssertionError):
        size_class(-1)


def check_degree_wraps_both_ways() -> None:
    assert degree_at(5, 0) == 5 and degree_at(5, 3) == 1 and degree_at(1, -1) == 7 and degree_at(1, 7) == 1


def check_binary_grid() -> None:
    assert binary((_E, _S, Fraction(3, 16))) and not binary((Fraction(1, 12), _E))


def check_join_counts_the_last_note_long() -> None:
    values = (_E, _S, _S)
    assert [join_of(values, i) for i in range(3)] == ["long-short", "short-short", "short-long"]


def check_idea_refuses_mismatched_lengths() -> None:
    with pytest.raises(AssertionError):
        Idea(levels=(0, 1, 2), values=(_E, _E))


def check_legal_counts_degrees_from_the_line_not_the_idea() -> None:
    # The same shape a third higher inside a line is a different set of degrees: legality must see the line's.
    raised = Idea(levels=tuple(lv + 2 for lv in _IDEA.levels), values=_IDEA.values)
    assert legal(_IDEA, 5, _CM, _COMMON) and legal(raised, 5, _CM, _COMMON)


# --- the head and the cells ---------------------------------------------------------------------------------------

def check_head_templates_keep_one_grid_and_fit_a_bar() -> None:
    for head in head_templates(_RULES, _COMMON):
        assert binary(head.values) and sum(head.values) < 1 and len(set(head.values)) > 1


def check_head_templates_refuse_an_unmined_metre() -> None:
    with pytest.raises(AssertionError, match="no mined toccata head"):
        head_templates(_RULES, (5, 4))


def check_joins_hold_every_join_the_heads_need() -> None:
    joins = joins_of(head_templates(_RULES, _COMMON))
    for head in head_templates(_RULES, _COMMON):
        assert all(join_of(head.values, i) in joins for i in range(len(head.values)))


def check_cell_templates_divide_the_bar() -> None:
    for cell in cell_templates(_RULES, Fraction(1)):
        assert len(cell.values) >= 4 and (Fraction(1) / sum(cell.values)).denominator == 1


# --- the variation operator ---------------------------------------------------------------------------------------

def check_vary_keeps_the_inner_rhythm_and_changes_pitch() -> None:
    for seed in range(40):
        varied = vary(_IDEA, _RULES, 5, _CM, _COMMON, random.Random(seed))
        assert varied is not None, seed
        assert varied.values[1:] == _IDEA.values[1:], seed
        assert varied.values[0] in (_IDEA.values[0], _IDEA.values[0] / 2), seed
        assert varied.lead + varied.values[0] == _IDEA.lead + _IDEA.values[0], seed
        assert varied.levels[0] == _IDEA.levels[0] and varied.levels != _IDEA.levels, seed
        assert legal(varied, 5, _CM, _COMMON), seed


def check_vary_refuses_an_idea_no_variation_can_make_legal() -> None:
    # Three notes: under the single-line legality's six-note floor, so every variation is refused.
    short = Idea(levels=(0, 1, 2), values=(_E, _E, _E))
    assert vary(short, _RULES, 1, _CM, _COMMON, random.Random(0)) is None


def check_vary_replays_per_seed() -> None:
    a = vary(_IDEA, _RULES, 5, _CM, _COMMON, random.Random(11))
    b = vary(_IDEA, _RULES, 5, _CM, _COMMON, random.Random(11))
    assert a == b


# --- the composed line --------------------------------------------------------------------------------------------

@pytest.mark.parametrize("seed", range(1, 7))
def check_compose_lays_head_head_countersubject(seed: int) -> None:
    subject = compose_paired_subject(_RULES, _CM, _COMMON, seed)
    n: int = len(subject.head.levels)
    assert subject.line.levels == subject.head.levels * 2 + subject.cs.levels
    assert subject.line.values[:n - 1] == subject.head.values[:-1] == subject.line.values[n:2 * n - 1]
    assert sum(subject.line.values[:n]) == 1 and sum(subject.line.values[:2 * n]) == subject.cs_onset
    assert legal(subject.line, subject.first_degree, _CM, _COMMON)


def check_compose_lands_the_countersubject_on_its_cell_degree() -> None:
    subject = compose_paired_subject(_RULES, _CM, _COMMON, 3)
    endings = {c.tail_last_degree for c in cell_templates(_RULES, Fraction(1))}
    assert degree_at(subject.first_degree, subject.cs.levels[-1]) in endings


def check_compose_replays_per_seed() -> None:
    assert compose_paired_subject(_RULES, _CM, _COMMON, 9) == compose_paired_subject(_RULES, _CM, _COMMON, 9)
