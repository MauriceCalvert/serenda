# Duration convention: whole-note units; beat patterns are 16th slots of the beat, mined over every crotchet beat in the
# corpus (4/4, 3/4, 2/4) and, for the compound metres (6/8, 9/8, 12/8), over every dotted-crotchet beat -- #0493.

"""The READER for the countersubject figure mine (`data/mined/_corpus/countersubject_figures.yaml`,
sg_engaging_subjects_solution.md 4.7).

A line frame's countersubject is CONSTRUCTED from Bach's countersubject figures: how many attacks a beat carries
against the subject's own, which 16th slots they strike, which figure they make, what vertical a strong-beat
attack forms, how a note moves and turns, how far a leap goes. Only these COUNTS come from the corpus; the verbs
that realise them are authored (cs_build_figure, cs_build_walk). The mine's beat-line tables (`skeleton_moves`,
`skeleton_turns`) are not read here: the beat line is what the notes make, and those tables are what a sweep's
constructed lines are checked against (4.7).

Defensive throughout, because this is external data: a missing file or block, a block holding other keys than the
composer reads, a negative or non-integer count, a distribution with nothing in it, or a beat pattern that is not
four slots of 0/1 striking as many slots as its bucket all REFUSE with the fix named. There is no fallback table.
"""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import yaml

from common.constants import MINED_DIR

TABLE_PATH: Path = MINED_DIR / "_corpus" / "countersubject_figures.yaml"
# Attacks starting in one beat, bucketed: the last bucket is "that many or more".
ATTACK_BUCKETS: tuple[int, ...] = (0, 1, 2, 3, 4)
BEAT_SLOTS: int = 4
# The compound beat, a dotted crotchet, is six 16th slots; its mine is the `compound_*` blocks of the same file.
COMPOUND_BEAT_SLOTS: int = 6
_COMPOUND_PREFIX: str = "compound_"
FIGURES: tuple[str, ...] = ("rest", "hold", "single", "two-step", "two-leap", "two-octave", "repeat",
                            "run", "turn", "arpeggio", "mixed")
VERTICALS: tuple[str, ...] = ("unison-octave", "third", "sixth", "fifth", "fourth", "second-seventh", "tritone")
TURNS: tuple[str, ...] = ("continue", "turn")
NOTE_MOVES: tuple[str, ...] = ("repeat", "step", "leap")
# A leap's size in diatonic steps: a third (2) to an octave (7).
LEAP_STEPS: tuple[int, ...] = (2, 3, 4, 5, 6, 7)
_REGENERATE: str = ("regenerate it with `python tools/research/mine_countersubject_figures.py --db <main checkout>/corpus/"
                    "canonical.db` (the corpus is gitignored and lives in the main checkout only)")


@dataclass(frozen=True)
class CsFigureTable:
    """Bach's countersubject figures as drawable counts (P1: the line the first voice plays against the answer)."""

    beat_attacks: dict[int, dict[int, int]]               # subject attacks in a beat -> {CS attacks: count}
    beat_patterns: dict[int, dict[tuple[int, ...], int]]  # CS attacks -> {struck 16th slots: count}
    figures_by_attacks: dict[int, dict[str, int]]         # CS attacks -> {figure: count}
    strong_attack_verticals: dict[str, int]
    note_moves: dict[str, int]
    note_turns: dict[str, int]
    leap_sizes: dict[int, int]
    beat_slots: int = BEAT_SLOTS                          # the beat's width in 16th slots: 4 (crotchet), 6 (compound)

    def beats_in(self, metre: tuple[int, int]) -> int:
        """How many of this table's beats fill one bar of *metre*."""
        assert (metre[1] == 8 and metre[0] % 3 == 0) == (self.beat_slots == COMPOUND_BEAT_SLOTS), (  # lawcheck: L028 a metre numerator tested for divisibility by the compound beat count, not a musical quantity
            f"a {self.beat_slots}-slot beat table is not the table of a {metre} frame: `figure_table_for` picks it")
        beats: Fraction = Fraction(metre[0], metre[1]) / (Fraction(self.beat_slots, 16))
        assert beats.denominator == 1, f"a {metre} bar is not a whole number of {self.beat_slots}-slot beats"
        return int(beats)


def _counts(raw: object, *, field: str, keys: tuple, subset: bool = False) -> dict:
    """A `{key: count}` block holding exactly *keys* (or a non-empty subset of them), non-negative integers, not
    all zero."""
    assert isinstance(raw, dict) and raw and (set(raw) <= set(keys) if subset else set(raw) == set(keys)), (
        f"{TABLE_PATH} `{field}` must hold {'some of' if subset else 'exactly'} {list(keys)}, got {raw!r}; "
        f"{_REGENERATE}")
    assert all(isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in raw.values()), (
        f"{TABLE_PATH} `{field}` counts must be non-negative integers, got {raw!r}; {_REGENERATE}")
    assert sum(raw.values()) > 0, f"{TABLE_PATH} `{field}` counts nothing: {raw!r}; {_REGENERATE}"
    return dict(raw)


def _pattern(text: object, *, strikes: int, slots: int) -> tuple[int, ...]:
    """A beat pattern string ('1010') as its struck slot indices, refused unless it strikes *strikes* of *slots*."""
    # The top bucket is "that many or more": a six-slot beat can strike five or six.
    assert isinstance(text, str) and len(text) == slots and set(text) <= {"0", "1"} and (
        text.count("1") == strikes or (strikes == ATTACK_BUCKETS[-1] and text.count("1") > strikes)), (
        f"{TABLE_PATH} `beat_patterns[{strikes}]` holds {text!r}: a pattern is {slots} characters of 0/1 "
        f"striking {strikes} slots (the top bucket, that many or more), quoted so YAML keeps it a string; {_REGENERATE}")
    return tuple(i for i, c in enumerate(text) if c == "1")


def _beat_attacks(raw: object) -> dict[int, dict[int, int]]:
    assert isinstance(raw, dict) and set(raw) == set(ATTACK_BUCKETS), (
        f"{TABLE_PATH} `beat_attacks` must key every subject bucket {list(ATTACK_BUCKETS)}, got {raw!r}; "
        f"{_REGENERATE}")
    out: dict[int, dict[int, int]] = {}
    for bucket, row in raw.items():
        assert isinstance(row, list) and len(row) == len(ATTACK_BUCKETS), (
            f"{TABLE_PATH} `beat_attacks[{bucket}]` must list {len(ATTACK_BUCKETS)} counts, got {row!r}; "
            f"{_REGENERATE}")
        out[bucket] = _counts(dict(zip(ATTACK_BUCKETS, row)), field=f"beat_attacks[{bucket}]", keys=ATTACK_BUCKETS)
    return out


def _beat_patterns(raw: object, *, slots: int) -> dict[int, dict[tuple[int, ...], int]]:
    struck: tuple[int, ...] = ATTACK_BUCKETS[1:]
    assert isinstance(raw, dict) and set(raw) == set(struck), (
        f"{TABLE_PATH} `beat_patterns` must key every struck bucket {list(struck)}, got {raw!r}; {_REGENERATE}")
    return {k: {_pattern(text, strikes=k, slots=slots): n for text, n in _counts(
        raw[k], field=f"beat_patterns[{k}]", keys=tuple(raw[k] or ()), subset=True).items()} for k in struck}


def _figures(raw: object) -> dict[int, dict[str, int]]:
    assert isinstance(raw, dict) and set(raw) == set(ATTACK_BUCKETS), (
        f"{TABLE_PATH} `figures_by_attacks` must key every bucket {list(ATTACK_BUCKETS)}, got {raw!r}; "
        f"{_REGENERATE}")
    return {k: _counts(raw[k], field=f"figures_by_attacks[{k}]", keys=FIGURES, subset=True) for k in ATTACK_BUCKETS}


@lru_cache(maxsize=8)
def cs_figure_table(path: Path = TABLE_PATH, *, compound: bool = False) -> CsFigureTable:
    """The mined countersubject figures, validated once per path, or a refusal naming the mine. *compound*: the
    dotted-crotchet beat's three per-beat tables (`compound_*`), for 6/8, 9/8 and 12/8; the rest is shared."""
    assert path.is_file(), f"missing {path}; the line countersubject is CONSTRUCTED from it -- {_REGENERATE}"
    doc: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict), f"{path} is not a mapping; {_REGENERATE}"
    prefix: str = _COMPOUND_PREFIX if compound else ""
    return CsFigureTable(
        beat_attacks=_beat_attacks(doc.get(prefix + "beat_attacks")),
        beat_patterns=_beat_patterns(doc.get(prefix + "beat_patterns"),
                                     slots=COMPOUND_BEAT_SLOTS if compound else BEAT_SLOTS),
        figures_by_attacks=_figures(doc.get(prefix + "figures_by_attacks")),
        strong_attack_verticals=_counts(doc.get("strong_attack_verticals"), field="strong_attack_verticals",
                                        keys=VERTICALS),
        note_moves=_counts(doc.get("note_moves"), field="note_moves", keys=NOTE_MOVES),
        note_turns=_counts(doc.get("note_turns"), field="note_turns", keys=TURNS),
        leap_sizes=_counts(doc.get("leap_sizes"), field="leap_sizes", keys=LEAP_STEPS),
        beat_slots=COMPOUND_BEAT_SLOTS if compound else BEAT_SLOTS)


def has_mined_beat(metre: tuple[int, int]) -> bool:
    """Whether the mine records *metre*'s beat: a crotchet (x/4) or a dotted crotchet (6/8, 9/8, 12/8)."""
    return metre[1] == 4 or (metre[1] == 8 and metre[0] % 3 == 0)  # lawcheck: L028 a metre numerator tested for divisibility by the compound beat count, not a musical quantity


def figure_table_for(metre: tuple[int, int]) -> CsFigureTable:
    """The figure table whose beat is *metre*'s: the crotchet table for x/4, the dotted-crotchet table for a compound
    metre (an x/8 whose numerator is a multiple of three); any other metre has no mined beat and refuses."""
    assert has_mined_beat(metre), (
        f"the countersubject figure mine records the crotchet beat (x/4) and the dotted-crotchet beat (6/8, 9/8, "
        f"12/8); a {metre} frame's beat is neither -- compose that metre in x/4 or x/8 compound, or mine its beat")
    return cs_figure_table(compound=metre[1] == 8)
