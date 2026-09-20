"""Read the slice's promoted FORM rules into `FormRules` (R10 stage S1, read at stage S2).

The four files `form.yaml`, `form_arc.yaml`, `form_phases.yaml` and `form_pedals.yaml` under
`data/grammars/<slice>/` -- split at M007, read as one. Every number in them is the `value` of a
sourced entry (the R7 contract, proved by `tests/analysis/cello_prelude_grammar_test.py`), so this
module reads `value` and nothing else: a promotion that lost its source fails in that test, and a
promotion that lost its SHAPE fails here, naming the path.

It is external data and it is treated as such -- every leaf is checked for type and arity at the
seam, so a malformed rule throws with the file and the key in the message rather than surfacing as a
wrong bar eight layers down.
"""
from __future__ import annotations

from typing import Any

from common.domain_form_rules import FormMode, FormRules
from composition_model.solo_line_slice import read_grammar

_LAWS, _ARC, _PHASES, _PEDALS = "form.yaml", "form_arc.yaml", "form_phases.yaml", "form_pedals.yaml"
_VALUE = "value"


def _leaf(doc: dict, name: str, *path: str) -> Any:
    """The `value` of the sourced entry at `path`, the file named in every failure."""
    node: Any = doc
    walked: list[str] = []
    for key in path:
        assert isinstance(node, dict) and key in node, (
            f"{name}: no entry at {walked + [key]}; the file has {sorted(node)[:10] if isinstance(node, dict) else type(node).__name__}")
        node = node[key]
        walked.append(key)
    assert isinstance(node, dict) and _VALUE in node, (
        f"{name}: {walked} is not a sourced entry (no `{_VALUE}`)")
    return node[_VALUE]


def _pair(doc: dict, name: str, *path: str) -> tuple:
    """A band: exactly two values, low then high."""
    found = _leaf(doc, name, *path)
    assert isinstance(found, list) and len(found) == 2 and found[0] <= found[1], (
        f"{name}: {list(path)} must be an inclusive band [lo, hi], got {found!r}")
    return (found[0], found[1])


def _metres(doc: dict, name: str) -> tuple[tuple[int, int], ...]:
    """The attested metres, each `n/d` parsed into a pair."""
    found = _leaf(doc, name, "frame", "metre", "attested")
    assert isinstance(found, list) and found, f"{name}: no metre is attested"
    out = []
    for text in found:
        parts = str(text).split("/")
        assert len(parts) == 2 and all(p.isdigit() and int(p) > 0 for p in parts), (
            f"{name}: metre {text!r} is not `n/d`")
        out.append((int(parts[0]), int(parts[1])))
    return tuple(out)


def _block(doc: dict, name: str, *path: str) -> dict:
    """A container mapping (not an entry) at `path` -- the file named in every failure."""
    node: Any = doc
    for key in path:
        assert isinstance(node, dict) and key in node, f"{name}: no block at {list(path)}"
        node = node[key]
    assert isinstance(node, dict) and node, f"{name}: {list(path)} holds no mapping"
    return node


def _mode(arc: dict, mode: str) -> FormMode:
    """One mode's itinerary rules, the counts turned into pairs so the record stays frozen."""
    counts = _leaf(arc, _ARC, "region_degrees", "by_mode", mode, "away_counts")
    assert isinstance(counts, dict) and counts, f"{_ARC}: {mode} attests no away degree"
    itineraries = _leaf(arc, _ARC, "region_degrees", "by_mode", mode, "itineraries")
    assert isinstance(itineraries, list) and itineraries, f"{_ARC}: {mode} attests no itinerary"
    return FormMode(
        mode=mode,
        itineraries=tuple(tuple(str(d) for d in row) for row in itineraries),
        away_counts=tuple(sorted((str(k), int(v)) for k, v in counts.items())),
        first_away=tuple(str(d) for d in _leaf(arc, _ARC, "region_degrees", "by_mode", mode,
                                               "first_away")),
        pieces=int(_leaf(arc, _ARC, "region_degrees", "by_mode", mode, "n")))


def load_form_rules(*, slice_name: str) -> FormRules:
    """The slice's FORM rules, read from its four promoted files."""
    laws = read_grammar(slice_name=slice_name, name=_LAWS)
    arc = read_grammar(slice_name=slice_name, name=_ARC)
    phases = read_grammar(slice_name=slice_name, name=_PHASES)
    pedals = read_grammar(slice_name=slice_name, name=_PEDALS)
    by_mode = tuple(_mode(arc, mode)
                    for mode in sorted(_block(arc, _ARC, "region_degrees", "by_mode")))
    return FormRules(
        population=int(_leaf(laws, _LAWS, "population", "n")),
        pedal_blocks=int(_leaf(laws, _LAWS, "laws", "pedal_blocks_per_piece", "count")),
        apex_midi=int(_leaf(laws, _LAWS, "laws", "apex_ceiling", "midi")),
        final_span=int(_leaf(laws, _LAWS, "laws", "final_sonority", "span_semitones")),
        metre=_metres(laws, _LAWS),
        figure_windows=tuple(str(w) for w in _leaf(laws, _LAWS, "frame", "figure_window",
                                                   "attested")),
        windowed_pieces=int(_leaf(laws, _LAWS, "frame", "figure_window", "pieces_with_one")),
        by_mode=by_mode,
        first_departure=_pair(arc, _ARC, "first_departure", "bars"),
        final_return_at=_pair(arc, _ARC, "final_return", "at"),
        home_share=_pair(arc, _ARC, "home_share", "of_bars"),
        away_length=_pair(arc, _ARC, "key_regions", "away_length_fraction"),
        phase_count=_pair(phases, _PHASES, "count", "phases"),
        bars_per_phase=_pair(phases, _PHASES, "count", "bars_per_phase"),
        phase_weights=tuple(int(c) for c in _leaf(phases, _PHASES, "length",
                                                  "histogram_counts")),
        phase_centres=tuple(float(c) for c in _leaf(phases, _PHASES, "length",
                                                    "histogram_centres")),
        phase_bin=float(_leaf(phases, _PHASES, "length", "histogram_bin_width")),
        shortest_phase=_pair(phases, _PHASES, "length", "shortest_bars"),
        longest_phase=_pair(phases, _PHASES, "length", "longest_fraction"),
        close_bars=_pair(phases, _PHASES, "close", "length_bars"),
        block_at=tuple(_pair(pedals, _PEDALS, "placement", f"block_{n + 1}_at")
                       for n in range(int(_leaf(laws, _LAWS, "laws",
                                                "pedal_blocks_per_piece", "count")))),
        block_bars=_pair(pedals, _PEDALS, "length", "ordinary_bars"),
        long_fractions=tuple(float(f) for f in _leaf(pedals, _PEDALS, "length", "long_fractions")),
        long_in_pieces=int(_leaf(pedals, _PEDALS, "length", "long_in_pieces")),
        dominant_count=_pair(pedals, _PEDALS, "home_dominant", "count_attested"),
        dominant_at=_pair(pedals, _PEDALS, "home_dominant", "opens_at"),
        dominant_bars=_pair(pedals, _PEDALS, "home_dominant", "length_bars"),
        dominant_ordinary=_pair(pedals, _PEDALS, "home_dominant", "ordinary_bars"))
