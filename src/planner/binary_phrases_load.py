"""Load the PHRASE PLAN table (`data/mined/<slice>/binary_phrases.yaml`, `tools/research/mine_binary_phrases.py`).

Where a binary movement closes inside each half (scarlatti_phrase_design.md S2.1, P1): the sample of bars between
successive cadences, per third of the half the interior closes by type -- HC, PAC, IAC, DC
(`analysis.phrase_cadences.phrase_table`) -- and the MATERIAL: per third of the piece the phrases new / returning the
previous / an earlier phrase, and the rhyme (`analysis.phrase_returns.material_table`, P2) -- and each hand's TEXTURE
over the new phrases: how many chord, where the first chord falls, the persistence sample
(`analysis.phrase_texture.texture_table`, P3) -- and the HEADS: how many new phrases open on an earlier phrase's head
(`analysis.phrase_heads.head_table`, H1). Absolutely defensive: external data, every level checked by exact key set,
the gaps non-negative integers in ascending order, every third holding at least one close.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from axis_draw.axis_artefact import parse_corpus_stamp
from common.artefact_gates import count, exact_keys, number, unique_yaml
from common.constants import MINED_DIR
from planner.binary_phrases_heads import HeadBounds, parse_heads

BINARY_PHRASES_FILE: str = "binary_phrases.yaml"
THIRDS: tuple[str, ...] = ("first", "middle", "last")
# The interior close types, in the table's order (analysis.phrase_cadences.INTERIOR_TYPES, the miner's).
INTERIOR_TYPES: tuple[str, ...] = ("HC", "PAC", "IAC", "DC")
# A phrase's material, in the table's order (analysis.phrase_returns.MATERIAL_KINDS).
MATERIAL_KINDS: tuple[str, ...] = ("new", "previous", "earlier")
# Where a new phrase's first chord falls, in the table's order (analysis.phrase_texture.STARTS).
TEXTURE_STARTS: tuple[str, ...] = ("opening", "middle", "approach")
HANDS: tuple[str, ...] = ("upper", "lower")
# A phrase's length bands for its measured range (tools/research/scarlatti_line_shape.py's): first bar of each band.
RANGE_BANDS: tuple[str, ...] = ("1-4", "5-8", "9-16", "17+")
_BAND_FLOORS: tuple[int, ...] = (1, 5, 9, 17)


def range_band(*, bars: int) -> str:
    """The length band of a phrase of *bars* bars."""
    assert bars >= 1, f"a phrase has at least one bar, got {bars}"
    return RANGE_BANDS[max(i for i, lo in enumerate(_BAND_FLOORS) if bars >= lo)]


@dataclass(frozen=True)
class HandTexture:
    """One hand over the corpus's NEW phrases: how many there were, how many chord, where the first chord falls
    (counts in TEXTURE_STARTS order), and the persistence sample (ascending shares in [0, 1])."""
    phrases: int
    chorded: int
    start: tuple[tuple[str, int], ...]
    persist: tuple[float, ...]


@dataclass(frozen=True)
class PhraseTable:
    gaps: tuple[int, ...]
    # third -> (type, count) in INTERIOR_TYPES order
    interior: Mapping[str, tuple[tuple[str, int], ...]]
    # third of the PIECE -> (material, count) in MATERIAL_KINDS order
    material: Mapping[str, tuple[tuple[str, int], ...]]
    rhyme_n: int
    rhyme_returns: int
    texture: Mapping[str, HandTexture]
    contour_peak: tuple[float, ...]
    contour_range: Mapping[str, tuple[int, ...]]
    leap_after_leap: float
    leap_after_step: float
    heads: HeadBounds     # H1 (`planner.binary_phrases_heads`)


def _share(*, raw: object, source: str, kinds: tuple[str, ...] = INTERIOR_TYPES) -> tuple[tuple[str, int], ...]:
    fields: dict = exact_keys(raw=raw, keys=frozenset(kinds), source=source)
    share = tuple((k, count(raw=fields[k], source=f"{source}.{k}")) for k in kinds)
    assert sum(n for _k, n in share) >= 1, f"{source}: nothing measured in this third; re-mine the table"
    return share


def _hand(*, raw: object, source: str) -> HandTexture:
    fields: dict = exact_keys(raw=raw, keys=frozenset({"phrases", "chorded", "start", "persist"}), source=source)
    phrases: int = count(raw=fields["phrases"], source=f"{source}.phrases")
    chorded: int = count(raw=fields["chorded"], source=f"{source}.chorded")
    start = _share(raw=fields["start"], source=f"{source}.start", kinds=TEXTURE_STARTS)
    raw_persist: object = fields["persist"]
    assert isinstance(raw_persist, list) and len(raw_persist) == chorded, (
        f"{source}.persist: one persistence per chorded phrase ({chorded}), got {raw_persist!r:.80}")
    persist: tuple[float, ...] = tuple(number(raw=v, source=f"{source}.persist[{i}]") for i, v in enumerate(raw_persist))
    assert 1 <= chorded <= phrases and sum(n for _s, n in start) == chorded, (
        f"{source}: needs 1 <= chorded <= phrases and the starts to count the chorded phrases; re-mine the table")
    assert all(0.0 < v <= 1.0 for v in persist) and list(persist) == sorted(persist), (
        f"{source}.persist: shares in (0, 1], ascending; re-mine the table")
    return HandTexture(phrases=phrases, chorded=chorded, start=start, persist=persist)


def _line(*, raw_contour: object, raw_leaps: object, source: str) -> dict:
    contour: dict = exact_keys(raw=raw_contour, keys=frozenset({"peak", "range"}), source=f"{source}.contour")
    peak = tuple(number(raw=v, source=f"{source}.contour.peak") for v in contour["peak"])
    assert peak and all(0.0 <= v <= 1.0 for v in peak) and list(peak) == sorted(peak), (
        f"{source}.contour.peak: a non-empty ascending sample of positions in [0, 1]; re-mine the table")
    bands: dict = exact_keys(raw=contour["range"], keys=frozenset(RANGE_BANDS), source=f"{source}.contour.range")
    ranges = {b: tuple(count(raw=v, source=f"{source}.contour.range.{b}") for v in bands[b]) for b in RANGE_BANDS}
    assert all(ranges[b] and list(ranges[b]) == sorted(ranges[b]) for b in RANGE_BANDS), (
        f"{source}.contour.range: a non-empty ascending sample per band; re-mine the table")
    leaps: dict = exact_keys(raw=raw_leaps, keys=frozenset({"after_leap", "after_step"}), source=f"{source}.leaps")
    rates: dict[str, float] = {}
    for k in ("after_leap", "after_step"):
        cell: dict = exact_keys(raw=leaps[k], keys=frozenset({"leaps", "onsets"}), source=f"{source}.leaps.{k}")
        hits, n = count(raw=cell["leaps"], source=f"{source}.leaps.{k}"), count(raw=cell["onsets"], source=source)
        assert 1 <= n and hits <= n, f"{source}.leaps.{k}: needs 1 <= onsets and leaps <= onsets"
        rates[k] = hits / n
    return {"contour_peak": peak, "contour_range": ranges, "leap_after_leap": rates["after_leap"],
            "leap_after_step": rates["after_step"]}


def parse_binary_phrases(*, raw: object, source: str) -> PhraseTable:
    """The table validated; refuses anything off-schema with a message naming the field."""
    fields: dict = exact_keys(raw=raw, keys=frozenset({"corpus_stamp", "population", "gaps", "interior",
                                                       "material", "rhyme", "texture", "contour", "leaps",
                                                       "heads"}),
                              source=source)
    parse_corpus_stamp(raw=fields["corpus_stamp"], source=f"{source}.corpus_stamp")
    count(raw=fields["population"], source=f"{source}.population")
    raw_gaps: object = fields["gaps"]
    assert isinstance(raw_gaps, list) and raw_gaps, f"{source}.gaps: expected a non-empty list of bar counts"
    gaps: tuple[int, ...] = tuple(count(raw=g, source=f"{source}.gaps[{i}]") for i, g in enumerate(raw_gaps))
    assert list(gaps) == sorted(gaps), f"{source}.gaps: must ascend; re-run tools/research/mine_binary_phrases.py"
    interior: dict = exact_keys(raw=fields["interior"], keys=frozenset(THIRDS), source=f"{source}.interior")
    material: dict = exact_keys(raw=fields["material"], keys=frozenset(THIRDS), source=f"{source}.material")
    rhyme: dict = exact_keys(raw=fields["rhyme"], keys=frozenset({"n", "returns"}), source=f"{source}.rhyme")
    rhyme_n: int = count(raw=rhyme["n"], source=f"{source}.rhyme.n")
    rhyme_returns: int = count(raw=rhyme["returns"], source=f"{source}.rhyme.returns")
    assert rhyme_n >= 1 and rhyme_returns <= rhyme_n, (
        f"{source}.rhyme: needs 1 <= n and returns <= n, got n={rhyme_n} returns={rhyme_returns}")
    return PhraseTable(gaps=gaps, heads=parse_heads(raw=fields["heads"], source=f"{source}.heads"),
                       interior={t: _share(raw=interior[t], source=f"{source}.interior.{t}") for t in THIRDS},
                       material={t: _share(raw=material[t], source=f"{source}.material.{t}", kinds=MATERIAL_KINDS)
                                 for t in THIRDS},
                       rhyme_n=rhyme_n, rhyme_returns=rhyme_returns,
                       texture={h: _hand(raw=raw_hand, source=f"{source}.texture.{h}") for h, raw_hand in exact_keys(
                           raw=fields["texture"], keys=frozenset(HANDS), source=f"{source}.texture").items()},
                       **_line(raw_contour=fields["contour"], raw_leaps=fields["leaps"], source=source))


def load_binary_phrases(*, slice_name: str) -> PhraseTable:
    """Load and validate data/mined/<slice_name>/binary_phrases.yaml."""
    assert slice_name and not any(c in slice_name for c in "/\\") and slice_name not in (".", ".."), (
        f"the binary phrases table must name one slice folder under data/mined, got {slice_name!r}; fix the genre file")
    path = MINED_DIR / slice_name / BINARY_PHRASES_FILE
    assert path.exists(), (
        f"no binary phrases table at {path}; mine it: .venv\\Scripts\\python.exe tools\\research\\mine_binary_phrases.py "
        f"--db <main checkout>\\corpus\\scarlatti.db")
    return parse_binary_phrases(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)), source=str(path))
